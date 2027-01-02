# Research Brief: KV caching test

- **Version**: `ouros-research v2.0`
- **Mode**: `frontier` (live=`False`)
- **Generated**: `2027-01-01T11:32:04Z`
- **Local Search**: `176.16 ms`
- **Coordinator**: `http://127.0.0.1:8003`

## Synthesis
Mode=frontier for 'KV caching test': found 10 paper(s), 8 research note(s), 5 registry source(s), 6 backlog item(s), 6 RAG hit(s), 6 MemoryBroker fact(s), 8 local doc(s), and 8 prior commit(s) (local search 176.16ms).

## Local Research Papers (.agent/research/papers/)
- `2610.31169v1` — **SARIA: Persistence-Aware KV Caching with Coordinated DRAM--SSD Reload for LLM Agents** (2026-10-22T12:25:27Z)
  - Implications: SARIA Persistence KV Cache: Coordinated DRAM-SSD reload for long-running LLM agent sessions to prevent cold-start latency.
- `2610.32978v1` — **SceneBloom: Agentic Indoor Environment Generation with Realistic and Diverse Layouts for Embodied Learning** (2026-10-23T17:59:21Z)
  - Implications: Synthetic Simulation Environments: Agentic indoor scene layout generation for multi-agent spatial coordination testing.
- `cicd-sota-analysis-2026-11-04` — **cicd-sota-analysis-2026-11-04** (n/a)
  - Summary: under `.github/scripts/`, composite actions and test sources are NOT in it. Anything that depends on them is under "Not verified".
- `2610.32597v1` — **Automated Multi-Line Bug Repair Using Model Checker Aided LLMs: A Case Study on RISC-V Processors** (2026-10-23T13:20:24Z)
  - Implications: Model Checker Guided Repair: Formal verification feedback loops for automated multi-line bug remediation in harness PRs.
- `2610.32752v1` — **ActionRAG: Evidence-Refining Graph Diffusion for Long-Term Memory in LLM Agents** (2026-10-23T14:59:37Z)
  - Implications: ActionRAG: Graph diffusion over action-observation traces for long-term consistency, preventing hallucinated action repetitions in multi-agent workflows.
- `2610.32871v1` — **J-Comm: Jacobian-Guided Latent Communication between LLM Agents** (2026-10-23T16:42:38Z)
  - Implications: J-Comm Latent Agent Protocol: Jacobian-guided latent state alignment across local models (Qwen-Antigravity-Codex).
- `2610.32981v1` — **SEMAC: Spherical Energy Matching Ambisonics Codec for Efficient Higher-Order Ambisonics Compression** (2026-10-23T17:59:55Z)
  - Implications: Spherical Codec Compression: High-efficiency perceptual compression methods for edge sensor streams and audio telemetry.
- `2610.indydevdan-fusion-harness` — **indydevdan-fusion-harness-multi-model-software-factory** (2026-10-26T21:18:00Z)
  - Summary: IndyDevDan released fusion-harness (disler/fusion-harness) expanding on SSSF and multi-model collaboration. Core patterns: (1) Model Fusion over Monoculture: prompt routed concurrently across 2-5 models (Claude, GPT, Gem
- `cicd-corpus-2026-11-04-manifest` — **cicd-corpus-2026-11-04-manifest** (n/a)
- `infinity-runtime-intake-2026-11-03` — **infinity-runtime-intake-2026-11-03** (n/a)
  - Summary: Bounded next slice: continue under the existing frontier-evidence-intake plan. Add one provenance-backed Infinity candidate to its existing backlog/schema, map the claim to a repos

## Research Notes (research_notes/)
- `research_notes/Autonomous system capability parity/capabilities.md` — **Repository validation.** QA0 records `0.9.14` as PASS for the graph runner and five templates ([`parity-qa0-live.json`](parity-qa0-live.json:1)). The exact ch
- `research_notes/Autonomous system capability parity/external.md` — The [always-on-memory-agent sample](https://github.com/GoogleCloudPlatform/generative-ai/blob/main/gemini/agents/always-on-memory-agent/README.md) is an applica
- `research_notes/Autonomous system capability parity/memory.md` — - **Live local extraction, bounded:** the current QA0 Phase 63.1 run executed `aq-index-knowledge-graph --skip-llm` and reported 25,575 triples. In that mode th
- `research_notes/Autonomous system capability parity/parity-qa0-live.json` — "tests": [
- `research_notes/Autonomous system capability parity/parity-qa1-live.json` — "tests": [
- `research_notes/Autonomous system capability parity/parity-qa55-live.json` — "tests": [
- `research_notes/Autonomous system capability parity/parity-qa6-live.json` — "tests": [
- `research_notes/Autonomous system capability parity/parity-qa7-live.json` — "tests": [

## Unified Source Matches
- `arxiv-cs-cl` [sources.yaml · context-memory/primary] arXiv cs.CL (recent) (https://arxiv.org/list/cs.CL/recent)
- `deepmind-research` [sources.yaml · agent-architecture/primary] Google DeepMind Research (https://deepmind.google/research/)
- `liveoverflow` [frontier-radar-registry.json · video_high_snr/tier3_community_signal] LiveOverflow (https://www.youtube.com/feeds/videos.xml?channel_id=UClcE-kVhqyiHCcjYwcpfj9w)
- `nixos-discourse` [frontier-radar-registry.json · community_discussions/tier3_community_signal] NixOS Discourse (https://discourse.nixos.org/latest.rss)
- `promptfoo` [sources.yaml · evaluation/primary] Promptfoo (LLM Eval & Red-Teaming) (https://github.com/promptfoo/promptfoo)

## Coordinator RAG Hits
- [best-practices] (score=0.5763256) 2610.41825v1: Where KV-Cache Error Lives in Looped Language Models: A Diagnostic Study of Ouro
- [best-practices] (score=0.5763256) 2610.41825v1: Where KV-Cache Error Lives in Looped Language Models: A Diagnostic Study of Ouro
- [best-practices] (score=0.5763256) 2610.41825v1: Where KV-Cache Error Lives in Looped Language Models: A Diagnostic Study of Ouro
- [best-practices] (score=0.5511216) 2610.31169v1: SARIA: Persistence-Aware KV Caching with Coordinated DRAM--SSD Reload for LLM Ag
- [best-practices] (score=0.5511216) 2610.31169v1: SARIA: Persistence-Aware KV Caching with Coordinated DRAM--SSD Reload for LLM Ag
- [best-practices] (score=0.5) Lib.mkIf lib.mkForce NixOS module override priority

## MemoryBroker Prior Facts
- (other) Research (frontier) on 'llama.cpp KV cache speculative decoding MoE': Mode=frontier for 'llama.cpp KV cache speculative decoding MoE': found 4 paper(s), 0 research note(s), 5 registry source(s), 4 backlog item(s), 0 RAG hit(s), 6 MemoryBroker fact(s), 8 local doc(s), and 8 prior commit(s) (local search 397.49ms). Live (arxiv=5, hf_daily=5, openalex=5).
- (general) In-memory `--cache-reuse` and `q8_0` KV cache quantization remain enabled in the AI stack configuration.
- (other) Research (prior-art) on 'llama.cpp Qwen3.6 MoE MTP speculative decoding KV cache q8_0 Vulkan ROCm APU performance local coding agent routing': Mode=prior-art for 'llama.cpp Qwen3.6 MoE MTP speculative decoding KV cache q8_0 Vulkan ROCm APU performance local coding agent routing': found 10 paper(s), 0 research note(s), 5 registry source(s), 5 backlog item(s), 0 RAG hit(s), 0 MemoryBroker fact(s), 8 local doc(s), and 8 prior commit(s) (local search 473.02ms). Live (github=5, hf_daily=5, openalex=0
- (other) Wave 4 Prior-Art & Frontier Research (2026-12-24): Audited 19 existing repo arXiv papers (SARIA KV-cache, ActionRAG, HarnessMM, Enterprise Multi-Agent RAG) + BACKLOG.jsonl; live frontier net identified MCP schema SHA-256 pinning + CaMeL taint separation, llama.cpp q8_0 KV cache + zero-VRAM ngram-mod speculative decoding (re-opens FE-4), OTel gen_ai.* semantic conventions + Temporal durable loops + Promptfoo/Inspect AI trace evals + GEPA/DSPy, Termination-Lag early-stop guards + skill-eval prunin
- (other) test
- (general) The test `test-small-resident-embedder-consumers.py` verifies the bypass logic using `SLOT_QUEUE=1`.

## Local Docs & Plans
- `.agent/memory/research-mcp-tool-poisoning-schema-pinning-camel-tetragon-ebpf.md` — - (other) Wave 4 Prior-Art & Frontier Research (2026-12-24): Audited 19 existing repo arXiv papers (SARIA KV-cache, ActionRAG, HarnessMM, En
- `.agent/memory/workspace-command-center-dev.md` — # Run automated workspace test suite (12 tests)
- `.agent/memory/issues-backlog.md` — [FIXED 2026-11-02] radar-ingest-frontier-scan-cve-and-youtube-blindness — RESOLVED 2026-11-02 in worktree `/tmp/wt-radar-ingest-fix-20261102
- `.agent/memory/research-opentelemetry-genai-semantic-conventions-tempo-grafana-llm-t.md` — - `2610.31169v1` — **SARIA: Persistence-Aware KV Caching with Coordinated DRAM--SSD Reload for LLM Agents** (2026-10-22T12:25:27Z)
- `.agent/memory/core-mvp-20260927.md` — - scripts/ai/aq-session-compact: repository-scoped read-only diagnostics; no unlink, archive, or RESUME replacement. New test-aq-session-com
- `.agent/memory/wave4-prior-art-frontier-research-20261224.md` — - `2610.31169v1` — **SARIA**: Persistence-Aware KV Caching with Coordinated DRAM–SSD Reload for LLM Agents.
- `docs/AGENTS.md` — - tests run
- `.agent/memory/luna-failure-analysis-20260917.md` — frozen bytes, status, tests, review, and preconditions validate.

## Frontier Backlog Matches
- `FE-1` [adopt/in_review] Test-time compute + Process Reward Models
- `FE-4` [drop/new] Speculative decoding
- `FE-9` [monitor/new] KV-cache compression (CompressKV / C2KV)
- `fe-2ab16cb00ee3` [adopt/new] json_schema/GBNF constrained decoding (llama.cpp)
- `lanes-owned-scope-gate` [adopt/new] per-lane owned-path scope check at merge
- `lanes-as-dependency` [drop/new] thebpandey/lanes skill as a dependency

## Git History Prior Art
- `cd45bfefe feat(vm): ship clean-user ouros-vm gate, retire aqos-vm/aqos-install-vm, and add CoW cache (PR A) (#1073)`
- `546461896 fix(apparmor): quiet sibling ptrace denials and allow kv-cache/maintenance reads for dashboard (#1063)`
- `a85b6c6c0 feat(moonshot): Wave 3, firmware/maintenance workbench, dashboard PG DSN/RAGAS hotfixes, and BT HID/BLE coexistence (#1039)`
- `e8f7d2750 feat(moonshot): Waves 1 + 2 + OPA Hardening — aq-race, aq-replay-run, contextual bandit, HUD/BT, Golden Patterns, mutation/property gate, LoRA/sweep & containment (#1038)`
- `683b14d2f feat(local-inference): Wave A declarative MoE+MTP offload, capability model registry & aq-model-bench/adopt (#1035)`
- `8a52a7565 feat(dashboard): add /api/security/egress and /ebom FastAPI router backed by ouros-netwatch (NETWATCH-3a) (#1110)`
- `a754eca48 perf(dashboard): add bounded TTL caching for slow heatmap, hints, and training routes (UI-WAVE-1 Slice 2) (#1109)`
- `3e412def4 feat(dashboard): add PM TTL cache, Rule 23 truthfulness, and /health single-flight cache (PR C) (#1074)`
