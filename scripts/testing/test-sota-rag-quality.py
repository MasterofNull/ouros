#!/usr/bin/env python3
"""Exercise RAG context selection and completeness scoring."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ai-stack/mcp-servers/hybrid-coordinator"))
from eval_runner import score_context_precision
from rag_augmentor import rank_hits


class RagQuality(unittest.TestCase):
    def test_selection(self):
        relevant = {"payload": {"fact": "Cache expiration policy"}, "score": 0.81}
        unrelated = {"text": "Database maintenance", "score": 0.84}
        hits = [{"text": "  "}, {"text": "short"}, unrelated,
                {"body": "CACHE   expiration policy"}, relevant]
        self.assertEqual(rank_hits("cache expiration", hits, 2), [relevant, unrelated])

    def test_precision(self):
        keys = ("content text snippet solution context summary description fact body "
                "error_message problem resolution").split()
        docs = [{"text": " ", "payload": {key: "Valid document"}} for key in keys]
        stubs = [{}, {"text": "  "}, {"payload": {"body": "short"}}]
        self.assertEqual(score_context_precision(stubs), 0.3333)
        self.assertEqual(score_context_precision(docs + stubs), 0.8667)
        self.assertEqual(score_context_precision(docs), 1.0)


if __name__ == "__main__":
    unittest.main()
