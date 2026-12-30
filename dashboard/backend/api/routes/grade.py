import asyncio
import json
import logging
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from .aistack import _live_repo_root
from .models import _check_auth

router = APIRouter()
ROOT = Path(__file__).resolve().parents[4]
FLOOR = Path("config/ouros-grade-floor.json")


def _resolve_cli(root: Path) -> Path:
    for candidate in (os.getenv("OUROS_GRADE_BIN"), "/run/current-system/sw/bin/ouros-grade"):
        if candidate and Path(candidate).is_file():
            return Path(candidate).resolve()
    for base in (root, ROOT):
        repo_cli = (base / "scripts/system/ouros-grade").resolve()
        if repo_cli.is_file() and repo_cli.is_relative_to(base):
            return repo_cli
    raise FileNotFoundError("ouros-grade CLI not found")


def run():
    configured = os.getenv("OUROS_REPO_ROOT") or os.getenv("REPO_ROOT")
    candidates = [Path(configured)] if configured else []
    candidates.extend((_live_repo_root(), ROOT))
    root = next((path.resolve() for path in candidates if (path / FLOOR).is_file()), ROOT)
    cli = _resolve_cli(root)
    repo_root = str(root)
    checker = "scripts/governance/check-release-sterility.sh"
    env = os.environ.copy()
    for candidate in (root, os.getenv("REPO_ROOT"), ROOT):
        if candidate and (Path(candidate) / checker).is_file():
            env["OUROS_REPO_ROOT"] = str(Path(candidate).resolve())
            break
    command = [str(cli)] if cli.is_relative_to("/nix/store") or cli.is_relative_to("/run/current-system") else [sys.executable, str(cli)]
    result = subprocess.run(  # noqa: S603 - resolved CLI and server-controlled arguments
        [*command, "--json", "--repo-root", repo_root],
        env=env, capture_output=True, timeout=120, check=False,
    )
    # Exit 1 also reports valid scores when a subsystem misses its floor.
    if result.returncode not in (0, 1):
        result.check_returncode()
    data = json.loads(result.stdout)
    floor_path = root / FLOOR
    floors = json.loads(floor_path.read_text())["floors"] if floor_path.is_file() else {}
    rubric = data.pop("rubric", {})
    live_flush_receipt = data.pop("live_flush_receipt", None)
    review_escape_metrics = data.pop("review_escape_metrics", None)
    return {
        "subsystems": data,
        "rubric": rubric,
        "live_flush_receipt": live_flush_receipt,
        "review_escape_metrics": review_escape_metrics,
        "floors": floors,
        "repo_root": repo_root,
    }


_grade_lock = threading.Lock()
_cold_lock = asyncio.Lock()
_refreshing = threading.Event()
_cache: list[tuple[float, object]] = [(0.0, None)]


@router.get("/grade")
async def grade(request: Request):
    _check_auth(request)
    try:
        return await _cached_grade()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        logging.exception("Grade calculation failed")
        raise HTTPException(502, "Quality scorecard unavailable") from None


def _refresh_grade():
    try:
        value = run()
        with _grade_lock:
            _cache[0] = (time.monotonic() + 60, value)
    except Exception:
        logging.exception("Grade refresh failed")
    finally:
        with _grade_lock:
            _refreshing.clear()


async def _cached_grade():
    async with _cold_lock:
        with _grade_lock:
            expires, cached = _cache[0]
            if cached is not None:
                if time.monotonic() >= expires and not _refreshing.is_set():
                    _refreshing.set()
                    try:
                        threading.Thread(target=_refresh_grade, daemon=True).start()
                    except RuntimeError:
                        _refreshing.clear()
                        logging.exception("Grade refresh could not start")
                return cached
        value = await asyncio.to_thread(run)
        with _grade_lock:
            _cache[0] = (time.monotonic() + 60, value)
        return value


async def prewarm_grade_cache():
    try:
        await _cached_grade()
    except Exception:
        logging.exception("Grade cache warmup failed")
