#!/usr/bin/env python3
"""Exercise the dashboard grade endpoint with the repository CLI."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dashboard/backend"))
from api.routes import grade


def check():
    app = FastAPI()
    app.include_router(grade.router, prefix="/api")
    with patch.dict(os.environ, OUROS_REPO_ROOT=str(ROOT),
                    OUROS_GRADE_BIN=str(ROOT / "scripts/system/ouros-grade")), patch.object(grade, "_check_auth") as auth:
        with TestClient(app) as client:
            response = client.get("/api/grade")
        auth.assert_called_once()
    response.raise_for_status()
    payload = response.json()
    names = {"security", "verification", "zero_debt", "performance", "ux"}
    assert payload["repo_root"] == str(ROOT)
    assert payload["subsystems"].keys() == payload["floors"].keys() == names
    grades = {"F", "D", "C", "B", "A", "A+"}
    for name, row in payload["subsystems"].items():
        assert row["grade"] in grades
        assert payload["floors"][name] in grades
        assert type(row["score"]) is int and 0 <= row["score"] <= 100


def load_tests(loader, tests, pattern):
    import unittest

    tests.addTest(unittest.FunctionTestCase(check))
    return tests


if __name__ == "__main__":
    check()
    print("PASS /api/grade")
