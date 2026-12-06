# Amux AI

**One API for every major model — up to 95% off official list prices, with smart routing and automatic failover.**

## Overview

[Amux AI](https://amux.ai) is a unified AI model gateway that gives Dify applications access to leading commercial and open-source models through a single API key.

This official plugin supports three Dify model types out of the box:

- **Large Language Models (LLM)** — frontier chat and reasoning models across Anthropic Claude, OpenAI GPT, Google Gemini, DeepSeek, Kimi, GLM, Qwen, MiniMax, Grok, Seed, and more, with tool calling, vision, structured output, and streamed reasoning (`<think>`).
- **Text Embedding Models** — Jina Embeddings for Dify Knowledge Base indexing.
- **Rerank Models** — Jina Rerankers for Dify RAG retrieval reranking with calibrated relevance scores.

For the complete, up-to-date list of available models, context limits, and live per-provider pricing, visit the [Amux AI Model Catalog](https://amux.ai/models).

## Key Highlights

- **Full Agent & RAG Stack Under One Key**: Run Agents, Chatflows, Workflows, and Knowledge Bases on one account without managing separate upstream provider keys.
- **Multi-Provider Price Comparison**: Compare live quotes across providers per model, with volume discounts passed directly into per-token rates and no platform surcharge.
- **Quality Tier vs. Value Tier**: Quality and value supply sit in separate candidate pools and are never mixed. Pick **Value tier** for lowest cost or **Quality tier** for maximum stability per API key in the Amux AI console.
- **Smart Routing & Automatic Failover**: Route by price, latency, throughput, or reliability with millisecond routing overhead. When an upstream provider errors or times out, Amux AI automatically fails over to the next healthy provider.
- **Key-Level Controls**: Saving credentials performs an unbilled identity check (`GET /v1/me`). Configure spend limits, model allowlists, and routing strategies per key in the Amux AI console.

## Setup and Usage

1. Install the **Amux AI** plugin from the Dify Marketplace.
2. Create an API key (starts with `amux-`) in the [Amux AI Console](https://amux.ai/keys).
3. In Dify, open **Settings > Model Providers > Amux AI**, paste your API key, and click **Save**.

Once saved, all predefined LLMs, embedding models, and rerankers are ready to use in your Dify apps and Knowledge Bases.

### Custom Models & Routing Suffixes

To use any newly released model from the [Amux AI Model Catalog](https://amux.ai/models) before a plugin update, click **Add Model** under Amux AI and enter its model ID (canonical ID such as `anthropic/claude-sonnet-5-5` or bare ID). When per-request routing overrides are enabled on your API key, you can also append routing suffixes such as `:@price` or `:@latency` (for example `anthropic/claude-sonnet-5-5:@price`).

> Note: If your API key is scoped to a model allowlist in the Amux AI console, calls to models outside that allowlist are rejected by `gateway.amux.ai` with a clear authorization error.

## Connection and Privacy

- **Endpoint**: Communicates exclusively over HTTPS (port 443) with `https://gateway.amux.ai/v1` (`/v1/me`, `/v1/chat/completions`, `/v1/embeddings`, `/v1/rerank`).
- **Privacy**: This plugin stores no user data, logs no prompts or responses, and collects no telemetry. See [PRIVACY.md](PRIVACY.md) and the [Amux AI Privacy Policy](https://amux.ai/docs/legal/privacy).

## Links & Support

[Website](https://amux.ai) · [Model Catalog](https://amux.ai/models) · [Docs](https://amux.ai/docs) · [API Keys](https://amux.ai/keys) · [Support](https://amux.ai/support) · [X (@amuxai)](https://x.com/amuxai)

- **Source repository**: https://github.com/amuxai/dify-plugin-amuxai
- **Contact**: support@amux.ai
- **License**: [MIT](LICENSE)
