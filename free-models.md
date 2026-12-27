# Free Models Cheatsheet (opencode)

> Updated: 2026-12-28 02:40  |  Repo: skipped
> 「利用率(推定)」は **ローカルのopencode DBから集計した使用量 / 公開制限** の概算です（他クライアント分・共有制限・キャッシュ等は含まれません）。

## ステータス（今）

| Provider | Key | Live | 1h req/tok | 24h req/tok | 7d req/tok | 推定利用率 | 公開制限 |
|---|---|---|---:|---:|---:|---:|---|
| `blockrun-free` | NOT NEEDED | not checked | 0/0 | 0/0 | 0/0 | - | Not published (busy free models are answered by another free model) |
| `groq-free` | MISSING | not checked | 0/0 | 0/0 | 0/0 | 0% (requests/day) | 30 RPM; 8K TPM on most chat models (varies by model) |
| `openrouter-free` | MISSING | not checked | 0/0 | 0/0 | 0/0 | 0% (requests/min) | 20 requests/minute |
| `nvidia-nim-free` | MISSING | not checked | 0/0 | 0/0 | 0/0 | 0% (requests/min) | ~40 RPM (varies per model, not published) |
| `ovh-free` | MISSING | not checked | 0/0 | 0/0 | 0/0 | 0% (requests/min) | 2 RPM per IP per model (anonymous, free); 400 RPM with a key (pay-as-you-go) |
| `kilo-free` | NOT NEEDED | not checked | 0/0 | 0/0 | 0/0 | 0% (requests/hour) | 200 requests/hour per IP on free models (anonymous use allowed) |

## 推奨（迷ったらこの順）

| Rank | Model (opencode) | Why | Limit |
|---|---|---|---|
| S | `blockrun-free/nvidia/nemotron-3.5-lightning` | キー不要・1M ctx・即利用 | 公開上限なし(混雑時フォールバック) |
| S | `groq-free/openai/gpt-oss-120b` | 高速・高品質 | Groq無料枠(モデル別, ~30RPM/1K req-day) |
| A | `groq-free/qwen/qwen3.8-27b` | 高速・コーディング向き | Groq無料枠(モデル別) |
| A | `openrouter-free/qwen/qwen3.8-27b:free` | 品質良・切替先に便利 | 20 RPM / 50 req-day |
| A | `nvidia-nim-free/deepseek-ai/deepseek-v4.1-flash` | 長文・高性能 | ~40 RPM (非公開) |
| B | `ovh-free/gpt-oss-120b` | EUホスト・安定 | 2 RPM/IP/model (匿名) |
| B | `kilo-free/nvidia/nemotron-3.5-lightning:free` | 1M ctx・ゲートウェイ | 200 req/hour/IP |

## 設定中のモデル（プロバイダ別）

### blockrun-free (BLOCKRUN_API_KEY)

- Live: not checked / Key: NOT NEEDED
- Rate: Not published (busy free models are answered by another free model)
- Daily/Monthly: No published cap
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
  - `blockrun-free/nvidia/nemotron-3.5-lightning`
  - `blockrun-free/nvidia/nemotron-3-super-120b`
  - `blockrun-free/nvidia/nemotron-3-ultra-550b`
  - `blockrun-free/nvidia/minimax-m3.1-flash`
  - `blockrun-free/stepfun/step-5-preview`
  - `blockrun-free/thinkingmachines/inkling-2-small`
- Repo latest models (sample): `nvidia/nemotron-3-super-120b`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`, `nvidia/nemotron-3.5-lightning`, `nvidia/nemotron-3-ultra-550b`, `poolside/laguna-xs-2.1`, `nvidia/nemotron-3.5-bolt`, `nvidia/minimax-m3.1-flash`, `stepfun/step-5-preview`

### groq-free (GROQ_API_KEY)

- Live: not checked / Key: MISSING
- Rate: 30 RPM; 8K TPM on most chat models (varies by model)
- Daily/Monthly: 1,000 requests/day and 200K tokens/day on gpt-oss / Qwen (varies by model)
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
- Estimated utilization: **0%** (requests/day, rough)
  - requests/day: 0/1.0K (0%)
  - requests/min: 0/1.8K (0%)
  - tokens/day: 0/200.0K (0%)
  - tokens/min: 0/480.0K (0%)
  - `groq-free/openai/gpt-oss-120b`
  - `groq-free/openai/gpt-oss-20b`
  - `groq-free/qwen/qwen3.8-27b`
  - `groq-free/meta-llama/llama-4-scout-17b-16e-instruct`
  - `groq-free/llama-3.3-70b-versatile`
- Repo latest models (sample): `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `whisper-large-v3`, `whisper-large-v3-turbo`, `openai/gpt-oss-20b`, `openai/gpt-oss-safeguard-20b`

### openrouter-free (OPENROUTER_API_KEY)

- Live: not checked / Key: MISSING
- Rate: 20 requests/minute
- Daily/Monthly: 50 requests/day (up to 1000 with $10 topup)
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
- Estimated utilization: **0%** (requests/min, rough)
  - requests/min: 0/1.2K (0%)
  - requests/day: 0/50 (0%)
  - `openrouter-free/google/gemma-4-31b-it:free`
  - `openrouter-free/google/gemma-4-26b-a4b-it:free`
  - `openrouter-free/nvidia/nemotron-3-super-120b-a12b:free`
  - `openrouter-free/deepseek/deepseek-v4-flash:free`
  - `openrouter-free/qwen/qwen3.8-27b:free`
- Repo latest models (sample): `google/gemma-4-31b-it:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`, `recursive/flint-v1.0:free`, `nvidia/nemotron-3.5-super-vl:free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `google/gemma-4-26b-a4b-it:free`, `cohere/north-mini-code:free`, `dots-studio/dots-3-note-preview:free`

### nvidia-nim-free (NVIDIA_NIM_API_KEY)

- Live: not checked / Key: MISSING
- Rate: ~40 RPM (varies per model, not published)
- Daily/Monthly: —
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
- Estimated utilization: **0%** (requests/min, rough)
  - requests/min: 0/2.4K (0%)
  - `nvidia-nim-free/nvidia/nemotron-3.5-lightning`
  - `nvidia-nim-free/nvidia/nemotron-3-super-120b-a12b`
  - `nvidia-nim-free/z-ai/glm-5.3-flash`
  - `nvidia-nim-free/deepseek-ai/deepseek-v4.1-flash`
  - `nvidia-nim-free/meta/llama-3.3-70b-instruct`
- Repo latest models (sample): `z-ai/glm-5.3-flash`, `nvidia/riva-translate-4b-instruct-v2`, `nvidia/cosmos-reason2-8b`, `meta/muse-glimmer-30b`, `google/gemma-3-12b-it`, `nvidia/nemotron-3.5-bolt-e4b`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`, `google/gemma-4-31b-it`

### ovh-free (OVH_AI_ENDPOINTS_API_KEY)

- Live: not checked / Key: MISSING
- Rate: 2 RPM per IP per model (anonymous, free); 400 RPM with a key (pay-as-you-go)
- Daily/Monthly: Unspecified
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
- Estimated utilization: **0%** (requests/min, rough)
  - requests/min: 0/120 (0%)
  - requests/min: 0/24.0K (0%)
  - `ovh-free/gpt-oss-120b`
  - `ovh-free/gpt-oss-20b`
  - `ovh-free/Qwen3.8-27B`
  - `ovh-free/DeepSeek-V4.1-Flash-1017`
  - `ovh-free/gemma-4-26b-a4b`
  - `ovh-free/Meta-Llama-3_3-70B-Instruct`
  - `ovh-free/Mistral-Small-3.2-24B-Instruct-2506`
- Repo latest models (sample): `gpt-oss-120b`, `bge-m3`, `whisper-large-v3-turbo`, `Qwen2.5-VL-72B-Instruct`, `Mistral-Small-3.2-24B-Instruct-2506`, `Meta-Llama-3_3-70B-Instruct`, `gpt-oss-20b`, `Qwen3.5-9B`

### kilo-free (KILO_API_KEY)

- Live: not checked / Key: NOT NEEDED
- Rate: 200 requests/hour per IP on free models (anonymous use allowed)
- Daily/Monthly: Default free models only
- Local usage (this machine, opencode DB): 1h=0req/0tok, 24h=0req/0tok, 7d=0req/0tok
- Estimated utilization: **0%** (requests/hour, rough)
  - requests/hour: 0/200 (0%)
  - `kilo-free/nvidia/nemotron-3.5-lightning:free`
  - `kilo-free/nvidia/nemotron-3.5-super-vl:free`
  - `kilo-free/nvidia/nemotron-3-ultra-550b-a55b:free`
  - `kilo-free/baidu/ernie-5.5-flash-preview:free`
  - `kilo-free/kilo-auto/free`
- Repo latest models (sample): `nvidia/nemotron-3.5-lightning:free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `reflection/beam-free`, `nvidia/nemotron-3.5-super-vl:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`, `kilo-auto/free`, `stealth/glyph-cluster`, `baidu/ernie-5.5-flash-preview:free`

## 更新方法

- 手動更新: `~/.config/opencode/refresh-free-models.sh`
- ネットワーク確認なし: `~/.config/opencode/refresh-free-models.sh --no-probe`
- repo更新なし: `~/.config/opencode/refresh-free-models.sh --no-pull`
- GUI: `free-models-gui` / opencode起動時に自動オープン

## 注意

- 利用率はローカルDBの集計ベースの概算。API側の実残量とは一致しません（他端末/他アプリ/共有IP/モデル別制限/トークン課金単位の違い）。
- 429 が出たら実際には上限。別プロバイダへ切替。
- 公開制限やモデルIDは頻繁に変わるため、repo更新+Live確認を併用。
