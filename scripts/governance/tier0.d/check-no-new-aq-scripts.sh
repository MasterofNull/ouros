#!/usr/bin/env bash
# Reject new aq-prefixed scripts and systemd units.
set -euo pipefail
cd "$(dirname "$0")/../../.."
exec python3 scripts/governance/ouros-namespace-audit --check
