#!/usr/bin/env python3
"""Exercise merge train planning and GitHub commands offline."""

import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

cli = runpy.run_path(str(Path(__file__).resolve().parents[1] / "governance/ouros-merge-train"))
plan = cli["plan_merge_train"]


def pr(n, status="CLEAN", truncated=False):
    return dict(number=n, id=f"P{n}", mergeStateStatus=status, mergeable="MERGEABLE",
                isDraft=False, files=dict(nodes=[dict(path=str(n))],
                                          pageInfo=dict(hasNextPage=truncated)))


def entry(p, state="AWAITING_CHECKS"):
    return dict(state=state, pullRequest=p)


class Train(unittest.TestCase):
    def test_incomplete(self):
        for first in (pr(1, truncated=True), pr(1)):
            if not first["files"]["pageInfo"]["hasNextPage"]:
                del first["files"]
            result = plan([entry(first), entry(pr(2))], [pr(3)], [])
            self.assertEqual(result, dict(kept=[1, 2], dequeue=[], enqueue=[], cancel=[]))

    def test_capacity(self):
        queue = [entry(pr(1, "UNSTABLE")), entry(pr(2))]
        result = plan(queue, [], [], 1)
        self.assertEqual(result["kept"], [1])
        self.assertEqual(result["dequeue"], [2])

    def test_apply(self):
        queue = [entry(pr(1)), entry(pr(2), "UNMERGEABLE"), entry(pr(3, "DIRTY"))]
        overlap = pr(4)
        overlap["files"] = pr(1)["files"]
        runs = [dict(id=n, status="queued", head_branch=f"gh-readonly-queue/main/pr-{n}-x")
                for n in (1, 2, 5)]
        result = plan(queue, [pr(2), overlap, pr(5), pr(6, truncated=True)], runs)
        self.assertEqual(result, dict(kept=[1], dequeue=[2, 3], enqueue=[5], cancel=[2]))
        with patch.dict(plan.__globals__, gh=unittest.mock.Mock(return_value='{"data":{}}')):
            cli["apply_plan"]("a/b", queue, result)
            calls = plan.__globals__["gh"].call_args_list
            for call, node in zip(calls[:2], ("P2", "P3")):
                self.assertIn("query=mutation($id:ID!){dequeuePullRequest(input:{id:$id}){clientMutationId}}", call.args)
                self.assertIn(f"id={node}", call.args)
            self.assertEqual(calls[2].args, ("pr", "merge", "5", "--repo", "a/b", "--auto", "--squash"))
            self.assertEqual(calls[3].args, ("api", "-X", "POST", "repos/a/b/actions/runs/2/cancel"))


if __name__ == "__main__":
    unittest.main()
