# Amux AI Model Provider for Dify

**One API for every major model — up to 95% off official pricing, with smart routing and automatic failover.**

Official Dify model provider plugin for [Amux AI](https://amux.ai). Connect a single Amux AI API key to access **75 predefined models** (66 frontier LLMs, 6 text embedding models, and 3 document rerankers) plus any additional model in the live Amux AI catalog.

- **Website & Pricing**: https://amux.ai
- **Model Catalog**: https://amux.ai/models (API: https://gateway.amux.ai/v1/models)
- **API Keys Console**: https://amux.ai/keys
- **Documentation**: https://amux.ai/docs
- **Source Repository**: https://github.com/amuxai/dify-plugin-amuxai
- **Support**: https://amux.ai/support · support@amux.ai · [@amuxai on X](https://x.com/amuxai)

## Why Amux AI in Dify

- **Full Agent & RAG Stack Under One Key**: Use Anthropic Claude, OpenAI GPT, Google Gemini, DeepSeek, Kimi, GLM, Qwen, MiniMax, Grok, and Seed for Agents/Workflows alongside Jina Embeddings and Jina Rerankers for Knowledge Bases — without juggling separate provider accounts.
- **Up to 95% Off Official List Prices**: Amux AI compares quotes across multiple upstream providers per model and passes volume discounts directly into per-token rates, with transparent pay-as-you-go usage and no platform surcharge.
- **Quality Tier vs. Value Tier per Key**: Quality and value supply live in separate candidate pools and are never mixed. Choose **Value tier** for lowest cost or **Quality tier** for maximum stability directly on each API key in the Amux AI console.
- **Smart Routing & Automatic Failover**: Route requests by price, latency, throughput, or reliability with millisecond routing overhead. If an upstream provider errors or times out, Amux AI automatically fails over to the next healthy provider — no custom retry logic required in Dify.
- **Zero-Cost Key Check & Enterprise Cost Controls**: Saving credentials checks `GET /v1/me` without consuming tokens. Configure per-key spend limits, model allowlists, and routing preferences in the Amux AI console.

## Setup and Installation

1. Install **Amux AI** from the Dify Marketplace (or upload the `.difypkg` file in your Dify workspace).
2. Sign in to Amux AI and create an API key (starts with `amux-`) at https://amux.ai/keys.
3. In Dify, navigate to **Settings > Model Providers > Amux AI**, paste your API key, and click **Save**.

Saving your key sends one unbilled check to `GET https://gateway.amux.ai/v1/me` (works even on a brand-new account; invalid keys are rejected immediately).

## Usage

Once configured, all **75 predefined models** are ready to use across Dify:

- **Chatflows, Workflows & Agents**: Pick any of the 66 predefined LLMs with pre-filled context windows, output limits, tool calling, vision, structured output, streamed reasoning (`<think>`), and USD pricing.
- **Knowledge Bases (RAG)**: Pick any of the 6 Jina text embedding models for indexing and any of the 3 Jina rerank models for retrieval reranking (calibrated relevance scores are preserved directly).
- **Customizable Models & Per-Request Routing Suffixes**: Click **Add Model** under Amux AI to add any newly released model from https://amux.ai/models (canonical ID or bare ID). If per-request routing overrides are enabled on your Amux AI API key, you can also append routing suffixes such as `anthropic/claude-sonnet-5-5:@price` or `openai/gpt-6.2-sol:@latency` as a custom model ID.

> Note: If your API key is restricted to a model allowlist in the Amux AI console, requests to models outside that allowlist return a clear authorization error from `gateway.amux.ai`.

## Connection and Endpoint Requirements

This plugin communicates exclusively over HTTPS (port 443) with the fixed Amux AI host `gateway.amux.ai`:

- `GET https://gateway.amux.ai/v1/me` — unbilled API key validation
- `POST https://gateway.amux.ai/v1/chat/completions` — LLM chat, streaming, tool calling, vision, structured output, and streamed reasoning
- `POST https://gateway.amux.ai/v1/embeddings` — text embeddings for Dify Knowledge Bases
- `POST https://gateway.amux.ai/v1/rerank` — document reranking for Dify RAG pipelines

## Predefined Models

Prices below reflect starting USD rates per 1M tokens from https://gateway.amux.ai/v1/models (exact per-provider quotes are always available at https://amux.ai/models).

### Large Language Models (66 LLMs)

| Model ID | Display Name | Context | Max Output | Input / Output (USD / 1M tokens) | Features |
|---|---|---:|---:|---|---|
| `anthropic/claude-opus-5-5` | Anthropic: Claude Opus 5.5 | 1,000,000 | 128,000 | $0.20 / $1.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-sonnet-5-5` | Anthropic: Claude Sonnet 5.5 | 1,000,000 | 128,000 | $0.10 / $0.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-haiku-5-5` | Anthropic: Claude Haiku 5.5 | 1,000,000 | 128,000 | $0.015 / $0.075 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6.2-astra` | OpenAI: GPT-6.2 Astra | 1,050,000 | 128,000 | $0.40 / $2.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6.2-sol` | OpenAI: GPT-6.2 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6-luna` | OpenAI: GPT-6 Luna | 1,050,000 | 128,000 | $0.01 / $0.05 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-4-argon` | Google: Gemini 4 Argon | 1,050,000 | 65,536 | $0.40 / $2.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-4-hydrogen` | Google: Gemini 4 Hydrogen | 1,050,000 | 65,536 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `deepseek/deepseek-v4-pro` | DeepSeek: DeepSeek V4 Pro | 1,000,000 | 393,216 | $0.429 / $1.287 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `deepseek/deepseek-v4.1-flash` | DeepSeek: DeepSeek V4.1 Flash | 1,000,000 | 384,000 | $0.0975 / $0.39 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `moonshotai/kimi-k3.1-pro` | MoonshotAI: Kimi K3.1 Pro | 1,050,000 | 1,050,000 | $1.40 / $7.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `z-ai/glm-5.4` | Z.ai: GLM 5.4 | 1,000,000 | 128,000 | $0.98 / $3.08 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `z-ai/glm-5.3-flash` | Z.ai: GLM 5.3 Flash | 1,000,000 | 128,000 | $0.045 / $0.15 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `qwen/qwen4-max` | Qwen: Qwen4-Max | 1,000,000 | 262,144 | $1.05 / $3.15 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `qwen/qwen3.8-flash` | Qwen: Qwen3.8-Flash | 1,000,000 | 1,000,000 | $0.112 / $0.329 | tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `minimax/minimax-m4` | MiniMax: MiniMax M4 | 1,000,000 | 512,000 | $0.52 / $2.015 | agent-thought, tool-call, multi-tool-call, stream-tool-call, vision |
| `x-ai/grok-4.7` | xAI: Grok 4.7 | 500,000 | 500,000 | $0.10 / $0.30 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `bytedance/seed-2.1-pro` | ByteDance: Seed 2.1 Pro | 1,000,000 | 256,000 | $0.85 / $4.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `alibaba/qwen3.7-flash` | Qwen: Qwen3.7-Flash | 1,000,000 | 64,000 | $0.0195 / $0.0845 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `alibaba/qwen3.7-max` | Qwen: Qwen3.7-Max | 1,000,000 | 64,000 | $1.625 / $4.875 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `alibaba/qwen3.7-plus` | Qwen: Qwen3.7-Plus | 1,000,000 | 64,000 | $0.26 / $1.04 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-fable-5` | Anthropic: Claude Fable 5 | 1,000,000 | 128,000 | $1.50 / $7.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-fable-5-1` | Anthropic: Claude Fable 5.1 | 1,000,000 | 128,000 | $1.50 / $7.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-fable-5-2` | Anthropic: Claude Fable 5.2 | 1,000,000 | 128,000 | $1.20 / $6.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-haiku-4-5` | Anthropic: Claude Haiku 4.5 | 200,000 | 64,000 | $0.05 / $0.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `anthropic/claude-opus-4-6` | Anthropic: Claude Opus 4.6 | 1,000,000 | 128,000 | $0.25 / $1.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-opus-4-7` | Anthropic: Claude Opus 4.7 | 1,000,000 | 128,000 | $0.25 / $1.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-opus-4-8` | Anthropic: Claude Opus 4.8 | 1,000,000 | 128,000 | $0.25 / $1.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-opus-5` | Anthropic: Claude Opus 5 | 1,000,000 | 128,000 | $0.25 / $1.25 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-sonnet-4-6` | Anthropic: Claude Sonnet 4.6 | 1,000,000 | 128,000 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `anthropic/claude-sonnet-5` | Anthropic: Claude Sonnet 5 | 1,000,000 | 128,000 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `bytedance/seed-2.1-turbo` | ByteDance: Seed 2.1 Turbo | 256,000 | 256,000 | $0.425 / $2.125 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.1-pro-preview` | Google: Gemini 3.1 Pro Preview | 1,048,576 | 65,536 | $0.20 / $1.20 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.5-flash` | Google: Gemini 3.5 Flash | 1,048,576 | 65,536 | $1.275 / $7.65 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.5-flash-lite` | Google: Gemini 3.5 Flash Lite | 1,048,576 | 65,536 | $0.255 / $2.125 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.6-flash` | Google: Gemini 3.6 Flash | 1,048,576 | 65,536 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.7-flash` | Google: Gemini 3.7 Flash | 1,048,576 | 65,536 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-3.8-flash` | Google: Gemini 3.8 Flash | 1,050,000 | 65,536 | $0.15 / $0.75 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-4-carbon` | Google: Gemini 4 Carbon | 1,050,000 | 65,536 | $0.40 / $2.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `google/gemini-4-neon` | Google: Gemini 4 Neon | 1,050,000 | 65,536 | $0.30 / $1.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `minimax/minimax-m3` | MiniMax: MiniMax M3 | 1,000,000 | 512,000 | $0.39 / $1.56 | agent-thought, tool-call, multi-tool-call, stream-tool-call, vision |
| `minimax/minimax-m3.1-flash` | MiniMax: MiniMax M3.1-Flash | 1,000,000 | 512,000 | $0.0975 / $0.39 | agent-thought, tool-call, multi-tool-call, stream-tool-call, vision |
| `moonshotai/kimi-k3` | MoonshotAI: Kimi K3 | 1,048,576 | 1,048,576 | $0.90 / $4.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `moonshotai/kimi-k3.1-pro-highspeed` | MoonshotAI: Kimi K3.1 Pro Highspeed | 1,050,000 | 1,050,000 | $2.80 / $14.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.4` | OpenAI: GPT-5.4 | 1,050,000 | 128,000 | $0.25 / $1.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.4-mini` | OpenAI: GPT-5.4 Mini | 400,000 | 128,000 | $0.075 / $0.45 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.4-nano` | OpenAI: GPT-5.4 Nano | 400,000 | 128,000 | $0.16 / $1.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.5` | OpenAI: GPT-5.5 | 1,050,000 | 128,000 | $0.50 / $3.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.6-luna` | OpenAI: GPT-5.6 Luna | 1,050,000 | 128,000 | $0.02 / $0.12 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.6-sol` | OpenAI: GPT-5.6 Sol | 1,050,000 | 128,000 | $0.20 / $1.00 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-5.6-terra` | OpenAI: GPT-5.6 Terra | 1,050,000 | 128,000 | $0.20 / $1.20 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6-astra` | OpenAI: GPT-6 Astra | 1,050,000 | 128,000 | $0.50 / $2.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6-sol` | OpenAI: GPT-6 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6.1-sol` | OpenAI: GPT-6.1 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `openai/gpt-6.1-terra` | OpenAI: GPT-6.1 Terra | 1,050,000 | 128,000 | $0.10 / $0.50 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `qwen/qwen3.8-max` | Qwen: Qwen3.8-Max | 1,000,000 | 64,000 | $1.40 / $4.20 | tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `qwen/qwen3.8-max-0902` | Qwen: Qwen3.8-Max-0902 | 1,000,000 | 128,000 | $2.00 / $6.00 | tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `tencent/hy3` | Tencent: Hy3 | 262,140 | 131,070 | $0.099 / $0.396 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `tencent/hy4-preview` | Tencent: Hy4 Preview | 1,050,000 | 64,000 | $0.6255 / $1.8758 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `x-ai/grok-4.3` | xAI: Grok 4.3 | 1,000,000 | 1,000,000 | $0.0625 / $0.125 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `x-ai/grok-4.5` | xAI: Grok 4.5 | 500,000 | 500,000 | $0.10 / $0.30 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `x-ai/grok-4.6` | xAI: Grok 4.6 | 500,000 | 500,000 | $0.10 / $0.30 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `x-ai/grok-build-0.1` | xAI: Grok Build 0.1 | 256,000 | 256,000 | $0.05 / $0.10 | tool-call, multi-tool-call, stream-tool-call, structured-output, vision |
| `z-ai/glm-5.2` | Z.ai: GLM 5.2 | 1,000,000 | 128,000 | $0.42 / $1.32 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `z-ai/glm-5.3` | Z.ai: GLM 5.3 | 1,000,000 | 128,000 | $0.42 / $1.32 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output |
| `z-ai/glm-5.3-flashx` | Z.ai: GLM 5.3 FlashX | 1,000,000 | 128,000 | $0.1125 / $0.375 | agent-thought, tool-call, multi-tool-call, stream-tool-call, structured-output, vision |

### Text Embedding Models (6 Models)

| Model ID | Display Name | Context | Input (USD / 1M tokens) |
|---|---|---:|---|
| `jina/jina-embeddings-v5-text-small` | Jina AI: Jina Embeddings v5 Text Small | 32,768 | $0.05 |
| `jina/jina-embeddings-v5-text-nano` | Jina AI: Jina Embeddings v5 Text Nano | 8,192 | $0.02 |
| `jina/jina-embeddings-v5-omni-small` | Jina AI: Jina Embeddings v5 Omni Small | 32,768 | $0.05 |
| `jina/jina-embeddings-v5-omni-nano` | Jina AI: Jina Embeddings v5 Omni Nano | 8,192 | $0.02 |
| `jina/jina-embeddings-v4` | Jina AI: Jina Embeddings v4 | 32,768 | $0.05 |
| `jina/jina-embeddings-v3` | Jina AI: Jina Embeddings v3 | 8,192 | $0.05 |

### Rerank Models (3 Models)

| Model ID | Display Name | Context | Input (USD / 1M tokens) |
|---|---|---:|---|
| `jina/jina-reranker-v3.5` | Jina AI: Jina Reranker v3.5 | 131,072 | $0.05 |
| `jina/jina-reranker-v3` | Jina AI: Jina Reranker v3 | 134,144 | $0.05 |
| `jina/jina-reranker-m0` | Jina AI: Jina Reranker M0 | 10,240 | $0.05 |

## Privacy and Security

Prompts, images, documents, and model parameters are sent directly over HTTPS to `https://gateway.amux.ai/v1`. This plugin stores no user data, logs no request or response payloads, and collects no telemetry. See [PRIVACY.md](PRIVACY.md) and https://amux.ai/docs/legal/privacy for full details.

## License

MIT — see [LICENSE](LICENSE).
