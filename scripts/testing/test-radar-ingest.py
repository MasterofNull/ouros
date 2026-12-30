#!/usr/bin/env python3
"""
test-radar-ingest.py — Verification suite for aq-radar-ingest (list, discover and mocked scan).

Runs against a temp copy of the registry so the tracked config is never touched.
`scan` uses mocked feeds and temporary output directories.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
CLI = ROOT / "scripts/ai/aq-radar-ingest"
REGISTRY = ROOT / "config/frontier-radar-registry.json"


def test_radar_lifecycle():
    assert CLI.is_file() and os.access(CLI, os.X_OK), "CLI missing or non-executable"

    with tempfile.TemporaryDirectory() as tmp:
        reg = Path(tmp) / "registry.json"
        shutil.copyfile(REGISTRY, reg)
        env = {**os.environ, "AQ_RADAR_REGISTRY_PATH": str(reg),
               "AQ_RADAR_STATE_PATH": str(Path(tmp) / "state.json")}

        res_list = subprocess.run([sys.executable, str(CLI), "list"], check=False, capture_output=True, text=True, env=env)
        assert res_list.returncode == 0
        assert "Frontier Radar Registry" in res_list.stdout
        assert "cisa-kev" in res_list.stdout

        res_disc = subprocess.run([
            sys.executable, str(CLI), "discover",
            "--id", "test-discovered-lab",
            "--name", "Test Frontier Lab",
            "--category", "discovered_targets",
            "--url", "https://example.org/feed.xml",
            "--type", "rss",
            "--trust-tier", "tier2_peer_reviewed",
            "--context", "Automated test discovery",
        ], check=False, capture_output=True, text=True, env=env)
        assert res_disc.returncode == 0
        assert "Dynamically registered new radar source" in res_disc.stdout

        data = json.loads(reg.read_text(encoding="utf-8"))
        assert "test-discovered-lab" in [s["id"] for s in data["sources"]]
    print("PASS: aq-radar-ingest lifecycle (list, discover, persistence) verified")


def test_community():
    import runpy
    from collections import Counter

    import jsonschema

    data = json.loads(REGISTRY.read_text())
    schema = json.loads((ROOT / "config/schemas/frontier-radar.schema.json").read_text())
    jsonschema.validate(data, schema)
    assert data["version"] == "2.3.0"
    sources = {s["id"]: s for s in data["sources"]}
    assert len(sources) == len(data["sources"]), "Duplicate radar IDs"
    expected = {
        "video_high_snr": [
            "indydevdan",
                "ibm-technology",
            "gpu-mode",
            "andrej-karpathy",
            "yannic-kilcher",
            "ai-explained",
            "jon-gjengset",
            "liveoverflow",
        ],
        "formal_verification": ["hillel-wayne"],
        "summits_proceedings": [
            "nixos-announcements",
            "rust-blog",
            "usenix",
            "fosdem-2026",
        ],
        "design_ui_ux": [
            "w3c-wai",
            "web-dev",
            "nielsen-norman-group",
            "vercel-engineering-design",
            "josh-comeau",
            "kevin-powell",
            "freya-holmer",
        ],
    }
    for category, ids in expected.items():
        for source_id in ids:
            source = sources[source_id]
            assert source["category"] == category and source["active"]
    for source_id in ("lean4", "kani", "verus", "quint", "z3", "cedar", "slsa", "nist-pqc"):
        source = sources[source_id]
        assert source["category"] == "formal_verification" and source["active"]
        assert source["type"] == "rss"

    tiers = ["tier1_authoritative", "tier2_peer_reviewed", "tier3_community_signal"]
    assert Counter(s["trust_tier"] for s in data["sources"] if s["active"]) == dict(zip(tiers, [24, 71, 21], strict=True))
    by_id = {source["id"]: source for source in data["sources"]}
    assert len(by_id) == len(data["sources"]) == 116
    for feed_id in ("dawo-core", "minbzk-dawo", "minbzk-amt", "internet-nl", "nsa-ghidra", "cisa-advisories"):
        assert by_id[feed_id]["active"] is True
        assert by_id[feed_id]["type"] == "rss"
    policy = {"corroboration_required": True, "auto_promote": False, "min_corroborating_sources": 2}
    for source in data["sources"]:
        if source["trust_tier"] == tiers[-1]:
            assert policy.items() <= source.items()
    apply = runpy.run_path(str(CLI))["apply_trust"]
    items = [{"title": "Linux kernel regression", "auto_promote": True} for _ in tiers]
    for item, tier in zip(items, tiers, strict=True):
        assert apply(item, tier, 1.0)
    assert float(items[0]["trust_weight"]) > float(items[1]["trust_weight"]) > float(items[2]["trust_weight"])
    assert policy.items() <= items[-1].items()
    for title in ["", "Help!"]:
        assert not apply({"title": title}, tiers[-1], 1.0)
    assert not apply(items[-1], tiers[-1], 0.25)
    print("PASS: v2.3.0 schema, 24/71/21 active sources, trust weights, noise and review policy")


def test_feeds():
    import argparse
    import runpy
    from io import BytesIO
    from unittest.mock import Mock, patch

    radar = runpy.run_path(str(CLI))
    url = "https://github.com/ggml-org/llama.cpp/discussions/42"
    atom = f"""<feed xmlns="http://www.w3.org/2005/Atom"><entry>
        <title>Linux kernel regression</title><id>tag:github.com,2026:42</id>
        <link rel="self" href="feed"/><link rel="alternate" href="{url}"/>
        </entry></feed>"""
    rss = f"""<rss version="2.0"><channel><item><title>Linux kernel regression</title>
        <link>{url}</link></item></channel></rss>"""
    with patch("urllib.request.urlopen") as fetch:
        for xml in (atom, atom.replace('rel="alternate" ', ""), rss):
            fetch.return_value = BytesIO(xml.encode())
            assert radar["fetch_arxiv_papers"](url)[0]["url"] == url

        description = "Linux kernel patch for sandbox isolation."
        video = f"""<feed xmlns="http://www.w3.org/2005/Atom"
            xmlns:media="http://search.yahoo.com/mrss/"><entry>
            <title>Inside the release</title><link href="https://www.youtube.com/watch?v=fixture"/>
            <summary/><media:group><media:description>{description}</media:description></media:group>
            </entry></feed>"""
        for xml in (video, video.replace("<media:group>", "").replace("</media:group>", "")):
            fetch.return_value = BytesIO(xml.encode())
            item, = radar["fetch_arxiv_papers"](url)
            assert item["summary"] == description
            score, _, _ = radar["score_text_relevance"](item["title"], item["summary"])
            assert radar["apply_trust"](item, "tier3_community_signal", score)
        print("PASS: YouTube Media RSS descriptions pass relevance and trust checks")

        with tempfile.TemporaryDirectory() as tmp:
            papers = Path(tmp) / "papers"
            source = {"id": "llama", "url": url, "trust_tier": "tier3_community_signal"}
            embed = Mock()
            scan = radar["cmd_scan"]
            scan.__globals__.update(RESEARCH_DIR=papers, load_registry=lambda: {"sources": [source]},
                                    score_text_relevance=lambda *_: (1.0, ["kernel"], ["runtime"]),
                                    auto_embed_findings=embed)
            fetch.return_value = BytesIO(atom.encode())
            assert scan(argparse.Namespace(deep=True, auto_embed=True)) == 0
            signal, = (papers.parent / "community-signals").glob("*.json")
            assert json.loads(signal.read_text())["auto_promote"] is False
            assert not list(papers.iterdir())
            source["trust_tier"] = "tier3_community"
            urls = ["https://example.com/post-a/", "https://example.com/post-b/"]
            date = "Mon, 28 Dec 2026 10:00:00 GMT"
            items = "".join(
                f"<item><title>Linux kernel regression</title><link>{link}</link><pubDate>{date}</pubDate></item>"
                for link in urls
            )
            fetch.return_value = BytesIO(f'<rss version="2.0"><channel>{items}</channel></rss>'.encode())
            assert scan(argparse.Namespace(deep=True, auto_embed=True)) == 0
            expected = {signal}
            for link in urls:
                path = signal.parent / f"{hashlib.sha256(link.encode()).hexdigest()[:16]}.json"
                expected.add(path)
                record = json.loads(path.read_text())
                assert record["url"] == link and record["published"] == date
                assert record["corroboration_required"] is True and record["auto_promote"] is False
            assert set(signal.parent.glob("*.json")) == expected
            assert not list(papers.iterdir())
            embed.assert_not_called()

            source["trust_tier"] = "tier2_peer_reviewed"
            versioned = "2610.22043v1"
            links = [url, f"https://arxiv.org/abs/{versioned}"]
            items = "".join(rss.split("<channel>")[1].split("</channel>")[0].replace(url, link) for link in links)
            fetch.return_value = BytesIO(f"<rss><channel>{items}</channel></rss>".encode())
            assert scan(argparse.Namespace(deep=True, auto_embed=False)) == 0
            for doc_id in (hashlib.sha256(url.encode()).hexdigest()[:16], versioned):
                record = json.loads((papers / f"{doc_id}.json").read_text())
                assert isinstance(record["arxiv_id"], str) and record["arxiv_id"]
                assert record.get("arxiv_id", "unknown").lower() == doc_id


def main():
    test_feeds()
    test_community()
    test_radar_lifecycle()
    print("ALL RADAR INGEST TESTS PASSED")


if __name__ == "__main__":
    main()
