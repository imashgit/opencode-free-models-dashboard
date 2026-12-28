#!/usr/bin/env bash
set -euo pipefail

printf "%-18s %-8s %s\n" "PROVIDER" "KEY" "NOTE"
printf "%-18s %-8s %s\n" "------------------" "--------" "----"

check() {
  local name="${1:-}" envname="${2:-}" note="${3:-}"
  local status="MISSING"
  if [ -n "$envname" ] && [ -n "${!envname:-}" ]; then status="OK"; fi
  printf "%-18s %-8s %s\n" "$name" "$status" "$note"
}

# BlockRun: check the provider's official documentation for current authentication requirements; use only as permitted by its terms.
if [ -n "${BLOCKRUN_API_KEY:-}" ]; then bstat="OK"; else bstat="MISSING"; fi
printf "%-18s %-8s %s\n" "blockrun-free" "$bstat" "BlockRun: check the provider's official documentation for current authentication requirements; use only as permitted by its terms."

check "groq-free" "GROQ_API_KEY" "30 RPM / ~1K req-day (model-dependent)"
check "openrouter-free" "OPENROUTER_API_KEY" "20 RPM / 50 req-day (1000/day if \$10 topped up)"
check "nvidia-nim-free" "NVIDIA_NIM_API_KEY" "~40 RPM (unpublished), phone verification"
check "ovh-free" "OVH_AI_ENDPOINTS_API_KEY" "2 RPM/IP/model anonymous; key for higher limits"
check "kilo-free" "KILO_API_KEY" "200 req/hour/IP (anonymous allowed)"

echo
echo "Cheatsheet: ~/.config/opencode/free-models.md"
echo "Tip: 429 = rate-limited. Switch to another provider/model."
