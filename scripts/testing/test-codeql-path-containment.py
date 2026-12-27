#!/usr/bin/env python3
"""Exercise production path containment helpers in isolation from coordinator startup."""
import ast
import asyncio
import gzip
import json
import logging
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "ai-stack/mcp-servers/hybrid-coordinator"


def functions(file, *names, **bindings):
    tree = ast.parse(file.read_text())
    tree.body = [node for node in ast.walk(tree)
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and node.name in names]
    scope = dict(Path=Path, os=os, json=json, gzip=gzip,
                 logger=logging.getLogger(), **bindings)
    exec(compile(tree, str(file), "exec", flags=__import__("__future__").annotations.compiler_flag), scope)
    return SimpleNamespace(**scope)


class Containment(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name) / "base"
        self.base.mkdir()
        self.outside = self.base.parent / "outside"
        self.outside.write_text("{}")

    def test_jsonl(self):
        module = functions(SERVER / "extensions/model_optimization.py",
                           "_iter_jsonl_records", MODEL_OPTIMIZATION_STATE=self.base)
        (self.base / "inside").write_text('{"ok":true}')
        self.assertEqual(module._iter_jsonl_records(["../outside", "inside"]), [{"ok": True}])

    def test_session(self):
        import hashlib
        module = functions(SERVER / "memory_crystallizer.py", "_crystallize_file_session",
                           hashlib=hashlib)
        async def processed(*args):
            return True
        service = SimpleNamespace(_allowed_session_roots=lambda: [self.base],
                                  ensure_schema=processed, _already_processed=processed)
        with self.assertRaises(ValueError):
            asyncio.run(module._crystallize_file_session(service, str(self.base / "../outside")))
        inside = self.base / "inside"
        inside.write_text("{}")
        result = asyncio.run(module._crystallize_file_session(service, str(inside)))
        self.assertEqual(result["status"], "already_processed")

    def test_warm(self):
        module = functions(SERVER / "knowledge/context_lifecycle_manager.py",
                           "_warm_path_for_session", _WARM_DIR=self.base)
        with self.assertRaises(ValueError):
            module._warm_path_for_session("../outside")
        self.assertEqual(module._warm_path_for_session("inside"), self.base / "inside.jsonl.gz")

    def test_checkpoint(self):
        module = functions(ROOT / "ai-stack/orchestration/agent_hq.py",
                           "_resolve_checkpoint_path")
        service = SimpleNamespace(persistence_dir=self.base)
        with self.assertRaises(ValueError):
            module._resolve_checkpoint_path(service, "../outside")
        self.assertEqual(Path(module._resolve_checkpoint_path(service, "inside")),
                         self.base / "checkpoints/inside.json")

    def test_plan(self):
        module = functions(SERVER / "extensions/auto_tool_select_handlers.py",
                           "handle_enrich_plan", _find_repo_root=lambda: self.base,
                           _enrich_plan_content=lambda text: (text.upper(), []))
        async def run(path):
            async def body():
                return dict(plan_path=path, write_back=True)
            return await module.handle_enrich_plan(SimpleNamespace(json=body))
        self.assertEqual(asyncio.run(run("../outside")).status, 403)
        inside = self.base / "inside"
        inside.write_text("plan")
        self.assertEqual(asyncio.run(run("inside")).status, 200)
        self.assertEqual(inside.read_text(), "PLAN")


if __name__ == "__main__":
    unittest.main()
