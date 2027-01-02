#!/usr/bin/env python3
"""Purpose: Verify dashboard Prism model import route and UI decoupling."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
from time import perf_counter
import unittest
from unittest.mock import patch

from fastapi import HTTPException, Request

spec = importlib.util.spec_from_file_location(
    "models", Path(__file__).resolve().parents[2] / "dashboard/backend/api/routes/models.py"
)
models = importlib.util.module_from_spec(spec)
spec.loader.exec_module(models)
DATA = b"GGUF" + b"x" * 1100000
URL = "https://huggingface.co/team/repo/resolve/main/model.gguf"


class Response(io.BytesIO):
    length = 0

    def __init__(self, location=None):
        super().__init__(DATA)
        self.status = 302 if location else 200
        self.location = location

    def getheader(self, key, default):
        return self.location


class ImportTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dest = self.root / "staging"
        self.dest.mkdir()
        (self.dest / "incoming").mkdir()
        self.source = self.dest / "incoming" / "model.gguf"
        self.source.write_bytes(DATA)
        env = patch.dict(os.environ, MODEL_DIR=str(self.root / "models"), MODEL_IMPORT_STAGING_DIR=str(self.dest))
        import model_registry
        registry = model_registry.ModelRegistry(self.root / "registry.json")
        for override in (patch.object(models, "get_registry", return_value=registry),
                         patch.object(model_registry, "MODEL_DIR", self.root / "models")):
            override.start()
            self.addCleanup(override.stop)
        env.start()
        self.addCleanup(env.stop)

    def test_gguf_filename(self):
        def validate(name):
            return models._gguf_source({"local_path": str(self.source.parent / name)})[1]

        for name in ("model-v1.2+q.gguf", "a" * 250 + ".gguf"):
            self.assertEqual(validate(name), name)
        for name in ("active.gguf", "ACTIVE.gguf", "a..b.gguf", ".gguf", "a" * 251 + ".gguf"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate(name)

        adversarial = ".gguf" * 10000 + "!"
        start = perf_counter()
        with self.assertRaises(ValueError):
            validate(adversarial)
        elapsed = (perf_counter() - start) * 1000
        print(f"Rejected {len(adversarial)} characters in {elapsed:.3f} ms")
        self.assertLess(elapsed, 50)

    async def send(self, body, token=b"", host="127.0.0.1", media=b"application/json", origin=b"http://localhost"):
        async def receive():
            return {"type": "http.request", "body": json.dumps(body).encode()}

        request = Request({
            "type": "http", "method": "POST", "path": "/api/models/import",
            "client": (host, 1), "headers": [(b"x-hf-token", token), (b"content-type", media), (b"origin", origin)],
        }, receive)
        return await models.import_model(request)

    async def reject(self, body, status=400, **options):
        with self.assertRaises(HTTPException) as error:
            await self.send(body, **options)
        self.assertEqual(error.exception.status_code, status)
        self.assertNotIn("test_secret", str(error.exception.detail))
        self.assertFalse(list(self.dest.glob("*.tmp")))

    async def test_csrf(self):
        await self.reject({}, 415, media=b"text/plain")
        await self.reject({}, 403, origin=b"https://example.org")

    def test_permissions(self):
        root = Path(__file__).resolve().parents[2] / "nix/modules"
        self.assertIn("models 0750 root llama", (root / "roles/ai-stack.nix").read_text())
        unit = (root / "services/command-center-dashboard.nix").read_text()
        self.assertIn('ReadWritePaths = [\n          "-/var/lib/nixos-ai-stack/model-imports"', unit)
        profile = (root / "services/mcp-servers.nix").read_text()
        for suffix in ("", "**"):
            self.assertIn(f"/var/lib/nixos-ai-stack/model-imports/{suffix} rwk,", profile)
        for parent in ("/var/", "/var/lib/", "/var/lib/llama-cpp/"):
            self.assertIn(f"{parent} r,", profile)
        role = (root / "roles/ai-stack.nix").read_text()
        self.assertIn("model-imports 0750", role)
        for kind in ("paths", "services"):
            self.assertIn(f"systemd.{kind}.ai-model-import-publish", role)
        for text in (role, unit):
            self.assertNotIn("models 2770", text)

    async def test_outside_import_directory(self):
        incoming = self.root / "incoming"
        incoming.mkdir()
        with patch.dict(os.environ, MODEL_IMPORT_STAGING_DIR=str(incoming)):
            await self.reject({"local_path": str(self.source)})

    async def test_published(self):
        target = self.root / "models" / self.source.name
        target.parent.mkdir()
        install = models._install_gguf

        def publish(*args):
            result = install(*args)
            (self.dest / target.name).rename(target)
            return result

        with patch.object(models, "_install_gguf", publish):
            result = await self.send({"local_path": str(self.source)})
        self.assertEqual(result["status"], "published")
        self.assertIn(str(target), [entry["local_path"] for entry in await models.get_registry().list_models()])
        entries = await models.get_registry().list_models()
        self.assertEqual(next(e["state"] for e in entries if e["file"] == target.name), "verified")

    async def test_delayed_publication(self):
        target = self.root / "models" / self.source.name
        target.parent.mkdir()
        result = await self.send({"local_path": str(self.source)})
        self.assertEqual(result["status"], "staged")
        self.assertFalse(target.exists())
        (self.dest / target.name).rename(target)
        entries = await models.get_registry().list_models()
        entry = next(e for e in entries if e["file"] == target.name)
        self.assertEqual(entry["state"], "verified")
        self.assertEqual(entry["local_path"], str(target))

    async def test_reimport_removed(self):
        await self.test_delayed_publication()
        target = self.root / "models" / self.source.name
        target.rename(self.root / "previous")
        self.source.write_bytes(DATA + b"new")
        result = await self.send({"local_path": str(self.source)})
        self.assertEqual(result["status"], "staged")
        entries = await models.get_registry().list_models()
        entry = next(e for e in entries if e["file"] == target.name)
        self.assertIsNone(entry["local_path"])
        self.assertEqual(entry["sha256"], result["sha256"])

    async def test_local(self):
        body = {"local_path": str(self.source)}
        result = await self.send(body)
        self.assertEqual(result["sha256"], hashlib.sha256(DATA).hexdigest())
        self.assertEqual(result["bytes"], len(DATA))
        entries = await models.get_registry().list_models()
        self.assertEqual(next(e["state"] for e in entries if e["file"] == self.source.name), "available")
        self.assertEqual(result["status"], "staged")
        self.assertIsNone(next(e["local_path"] for e in entries if e["file"] == self.source.name))
        await self.reject(body, 409)
        self.assertEqual((self.dest / self.source.name).read_bytes(), DATA)

    async def test_local_rejection(self):
        link = self.root / "link.gguf"
        link.symlink_to(self.source)
        parent = self.root / "alias"
        parent.symlink_to(self.root)
        for path in (link, parent / self.source.name, self.dest / ".." / self.source.name,
                     self.root / "other.txt", self.root / "missing.gguf"):
            await self.reject({"local_path": str(path)})
        for data in (b"GGU", b"HTML"):
            self.source.write_bytes(data)
            await self.reject({"local_path": str(self.source)})
        self.assertFalse(list(self.dest.glob("*.gguf")))

    async def test_invalid_remote(self):
        with patch.object(models, "HTTPSConnection") as connection:
            for url in (URL.replace("https:", "http:"), URL.replace(".co/", ".co.evil/"),
                        URL.replace(".co/", ".co@localhost/"), URL.replace("main", ".."),
                        URL.replace("main", "%2e%2e"), URL + ".html", URL + "?token=x"):
                await self.reject({"url": url})
            await self.reject({"repo": "team/repo", "filename": "../model.gguf"})
            await self.reject({"url": URL, "token": "test_secret"})
            await self.reject({"url": URL}, token=b"bad\rvalue")
            await self.reject({"url": URL}, 403, host="192.0.2.1")
            connection.assert_not_called()

    async def test_remote(self):
        with patch.object(models, "HTTPSConnection") as connection:
            client = connection.return_value
            client.getresponse.return_value = Response()
            await self.send({"repo": "team/repo", "filename": "model.gguf"})
            self.assertEqual(client.request.call_args.kwargs["headers"], {})
            client.getresponse.side_effect = [Response("https://cas-bridge.xethub.hf.co/file"), Response()]
            result = await self.send({"url": URL.replace("model", "other")}, b"test_secret")
            calls = client.request.call_args_list
            self.assertEqual(calls[-2].kwargs["headers"], {"Authorization": "Bearer test_secret"})
            self.assertEqual(calls[-1].kwargs["headers"], {})
            self.assertNotIn("test_secret", str(result))
            self.assertEqual((self.dest / "other.gguf").read_bytes(), DATA)

    async def test_aws_cdn_redirect(self):
        with patch.object(models, "HTTPSConnection") as connection:
            connection.return_value.getresponse.side_effect = [
                Response("https://us.aws.cdn.hf.co/file"), Response()
            ]
            await self.send({"url": URL})
            connection.assert_called_with("us.aws.cdn.hf.co", timeout=60)

    async def test_failed_transfer(self):
        with patch.object(models, "HTTPSConnection") as connection:
            client = connection.return_value
            client.getresponse.return_value = Response("https://127.0.0.1/file")
            await self.reject({"url": URL}, token=b"test_secret")
            self.assertEqual(connection.call_count, 1)
            response = Response()
            response.length = 10
            client.getresponse.return_value = response
            await self.reject({"url": URL})
            self.assertFalse(list(self.dest.glob("*.gguf")))


if __name__ == "__main__":
    unittest.main()
