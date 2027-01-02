#!/usr/bin/env bash
set -euo pipefail

DETAILED=false
profile=host
while (( $# )); do
  arg=$1
  shift
  case "$arg" in
    --profile)
      profile=${1:-}
      [[ $profile == vm-clean || $profile == host ]] || exit 2
      shift ;;
    --detailed|-v) DETAILED=true ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../config/service-endpoints.sh
source "${SCRIPT_DIR}/../../config/service-endpoints.sh"

fail=0
if [[ $profile == vm-clean ]]; then
  if ! failed=$(systemctl --failed --plain --no-legend --no-pager) || [[ -n $failed ]]; then
    printf 'FAIL failed units: %s\n' "$failed"
    fail=1
  fi
fi
declare -A skipped=()
check_unit() {
  local unit="$1"
  if systemctl is-active --quiet "$unit"; then
    printf 'OK   %s\n' "$unit"
    return 0
  fi
  if [[ $profile == vm-clean ]]; then
    case "$unit" in
      ai-stack.target|ai-aidb.service|ai-hybrid-coordinator.service|ai-ralph-wiggum.service|ai-switchboard.service|llama-cpp.service|llama-cpp-embed.service|command-center-dashboard-api.service)
        local state load unit_substate unit_restarts
        if load=$(systemctl show -p LoadState --value "$unit") && [[ $load == loaded ]] &&
           state=$(systemctl show -p ActiveState --value "$unit") && {
             [[ $state == inactive ]] || {
               [[ $state == activating ]] &&
               unit_substate=$(systemctl show -p SubState --value "$unit") && [[ -n $unit_substate && $unit_substate != auto-restart ]] &&
               unit_restarts=$(systemctl show -p NRestarts --value "$unit") && [[ $unit_restarts == 0 ]]
             }
           }; then
          printf 'SKIP %s (vm-clean: no local GGUF/host DB)\n' "$unit"
          skipped[$unit]=1
          return
        fi ;;
    esac
    printf 'FAIL %s inactive\n' "$unit"
    fail=1
    return
  fi
  local status_rc=0
  systemctl status "$unit" >/dev/null 2>&1 || status_rc=$?
  if [[ "$status_rc" -eq 4 ]]; then
    return 0
  fi
  printf 'FAIL %s inactive\n' "$unit"
  fail=1
}

# Core declarative stack units
check_unit ai-stack.target
check_unit ai-aidb.service
check_unit ai-hybrid-coordinator.service
check_unit ai-ralph-wiggum.service
check_unit ai-aider-wrapper.service
check_unit ai-otel-collector.service
check_unit ai-switchboard.service
check_unit qdrant.service
check_unit llama-cpp.service
check_unit llama-cpp-embed.service
check_unit postgresql.service
check_unit redis-mcp.service
check_unit command-center-dashboard-api.service
check_unit prometheus.service
check_unit prometheus-node-exporter.service

check_http() {
  local label="$1"
  local url="$2"
  if curl -fsS --max-time 5 --connect-timeout 3 "$url" >/dev/null 2>&1; then
    printf 'OK   %s\n' "$label"
  else
    printf 'FAIL %s unreachable (%s)\n' "$label" "$url"
    fail=1
  fi
}

check_http_json_field() {
  local label="$1"
  local url="$2"
  local jq_expr="$3"
  local expected="$4"
  local value=""
  if ! command -v jq >/dev/null 2>&1; then
    printf 'FAIL %s requires jq for JSON assertion\n' "$label"
    fail=1
    return
  fi
  if command -v jq >/dev/null 2>&1; then
    value="$(curl -fsS --max-time 5 --connect-timeout 3 "$url" 2>/dev/null | jq -r "$jq_expr" 2>/dev/null || true)"
  fi
  if [[ -n "$value" && "$value" == "$expected" ]]; then
    printf 'OK   %s\n' "$label"
  else
    printf 'FAIL %s expected=%s got=%s (%s)\n' "$label" "$expected" "${value:-unknown}" "$url"
    fail=1
  fi
}

check_http "Prometheus ready endpoint" "${PROMETHEUS_URL%/}/-/ready"
if [[ ! ${skipped[command-center-dashboard-api.service]:-} ]]; then
check_http "Dashboard API health endpoint" "${DASHBOARD_API_URL%/}/api/health"
check_http "Dashboard SPA root" "${DASHBOARD_URL%/}/index.html"
# Accept healthy or degraded — both mean the API is running; degraded just
# means some optional service probe is off. Reject only "unhealthy"/"down".
check_http "Dashboard aggregate endpoint" "${DASHBOARD_API_URL%/}/api/health/aggregate"
fi
if [[ ! ${skipped[ai-switchboard.service]:-} ]] && grep -qx "ai-switchboard.service" < <(systemctl list-unit-files --type=service --type=target 2>/dev/null | awk '{print $1}'); then
  check_http_json_field "AI switchboard health" "${SWITCHBOARD_URL%/}/health" '.status' 'ok'
fi

if [[ "$DETAILED" == "true" ]]; then
  echo "-- Declarative runtime summary --"
  systemctl --no-pager --type=service --type=target | awk '/ai-stack|ai-aidb|ai-hybrid|ai-ralph|qdrant|llama-cpp|postgresql|redis-mcp|command-center-dashboard/ {print}' || true
fi

if [[ $fail -ne 0 ]]; then
  echo "Declarative health check failed." >&2
  exit 1
fi

echo "Declarative health check passed."
