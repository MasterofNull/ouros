#!/usr/bin/env bash
# Enforce the systemd topology budget without modifying the checkout.
set -euo pipefail
cd "$(dirname "$0")/../../.."
exec python3 scripts/governance/ouros-service-audit --check
