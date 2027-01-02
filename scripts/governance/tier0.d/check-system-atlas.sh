#!/usr/bin/env bash
# Verify docs/architecture/SYSTEM-ATLAS.md matches deterministic generator output.
set -euo pipefail
cd "$(dirname "$0")/../../.."
exec python3 scripts/governance/ouros-atlas-gen --check
