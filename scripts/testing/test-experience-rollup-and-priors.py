#!/usr/bin/env python3
"""Purpose: Verify experience rollup and prior calibration telemetry."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai-stack/mcp-servers/hybrid-coordinator"))
from telemetry.otel_genai import (
    compute_daily_experience_rollup, compute_version_priors, detect_experience_divergence,
    detect_model_version_change,
)


def event(day, version, outcome, tokens=1):
    facet = dict(model="m", role="author", model_version=version, outcome=outcome,
                 learning_eligible=True, input_tokens=tokens, output_tokens=1)
    return dict(eventTime=f"2026-12-{day:02d}T00:00:00Z",
                run=dict(facets=dict(genai_attribution=facet)))


class RollupTest(unittest.TestCase):
    def test_window(self):
        events = [event(1, "old", "failure"), event(2, "v", "success"),
                  event(2, "v", "failure", 9), event(3, "v", "partial")]
        rows = compute_daily_experience_rollup(events, 2)
        self.assertEqual(len(rows), 2)
        row = rows[0]
        self.assertEqual((row["mean_tokens"], row["p50_tokens"], row["p95_tokens"]), (6, 2, 10))
        self.assertEqual(compute_version_priors(rows)[0]["success_rate"], 2/3)

    def test_small_sample(self):
        events = [event(2, "a", "success"), event(3, "b", "failure")]
        priors = compute_version_priors(compute_daily_experience_rollup(events))
        self.assertEqual(len(detect_model_version_change(priors)), 1)
        self.assertEqual(detect_experience_divergence(priors), [])

    def test_late_old_run_preserves_divergence(self):
        events = [event(1, "old", "success")] * 100
        events += [event(2, "new", "failure")] * 100
        events.append(event(3, "old", "success"))
        priors = compute_version_priors(compute_daily_experience_rollup(events))
        alert, = detect_experience_divergence(priors)
        self.assertEqual((alert["baseline"]["model_version"], alert["current"]["model_version"]),
                         ("old", "new"))

    def test_cli(self):
        events = [event(2, "a", "success"), event(3, "b", "failure")] * 10
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events"
            command = [ROOT / "scripts/ai/ouros-experience-rollup", "--input", path,
                       "--json", "--fail-on-divergence"]
            for sample, expected in [(events[:1], 0), (events, 1)]:
                path.write_text("\n".join(map(json.dumps, sample)))
                result = subprocess.run(command, capture_output=True)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertEqual(len(json.loads(result.stdout)["divergence_alerts"]), expected)
            path.write_text("{")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
