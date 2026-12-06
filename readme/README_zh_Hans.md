# Amux AI Dify 模型供应商插件

**一个 API 接入所有主流模型 —— 低至官方价 0.5 折，多家报价一目了然，支持智能路由与自动容灾。**

[Amux AI](https://amux.ai) 官方维护的 Dify 模型供应商插件。只需配置一把 Amux AI API Key，即可在 Dify 中一站式使用 **75 个预设模型**（66 个前沿大模型 + 6 个文本嵌入模型 + 3 个文档重排模型），并支持自定义添加 Amux AI 目录中的任意新模型。

- **官网与实时比价**：https://amux.ai
- **完整模型目录**：https://amux.ai/models（接口：https://gateway.amux.ai/v1/models）
- **API 密钥控制台**：https://amux.ai/keys
- **开发文档**：https://amux.ai/docs
- **开源仓库**：https://github.com/amuxai/dify-plugin-amuxai
- **技术支持**：https://amux.ai/support · support@amux.ai · [X (@amuxai)](https://x.com/amuxai)

## 为什么在 Dify 中选择 Amux AI

- **一把 Key 覆盖 Agent + RAG 全链路**：同时内置 Anthropic Claude、OpenAI GPT、Google Gemini、DeepSeek、Kimi、GLM、Qwen、MiniMax、Grok、Seed 等 11 大厂商对话模型，以及 Jina Embeddings 与 Jina Reranker，无需同时维护多家账号与账单。
- **低至官方价 0.5 折，充值零手续费**：同一模型多家上游实时比价、按采购价让利，按量计费、即充即用，无月费门槛。
- **官方质量层与低价层独立分池**：在 Amux AI 控制台按 API Key 自由选择——**低价层**追求极致成本，**官方质量层**追求最高稳定性，两套候选池严格隔离、互不混排。
- **毫秒级智能路由与自动容灾**：支持按价格、延迟、吞吐或成功率自动路由；上游供应商报错或超时时自动无缝切换至下一家健康渠道，Dify 工作流无需手写重试逻辑。
- **零消耗验权与细粒度成本护栏**：保存 Key 时调用 `GET /v1/me` 不消耗任何 token；可在 Amux 控制台为每把 Key 单独配置消费限额、质量层与模型白名单，保护生产环境成本。

## 安装与配置

1. 在 Dify 插件市场安装 **Amux AI** 插件（或在 Dify 后台直接上传 `.difypkg` 本地安装包）。
2. 前往 https://amux.ai/keys 创建一把 Amux AI API 密钥（以 `amux-` 开头）。
3. 打开 Dify **设置 > 模型供应商 > Amux AI**，粘贴 API 密钥并点击 **保存**。

保存凭证时会向 `GET https://gateway.amux.ai/v1/me` 发起一次免计费的身份自检（零余额账号也能正常验过，无效 Key 会立即提示错误）。

## 使用方式

保存 API 密钥后，全部 **75 个预设模型** 立即在 Dify 各场景开箱即用：

- **Chatflow / Workflow / Agent**：直接选用 66 个预置 LLM，已自动配齐上下文窗口、最大输出上限、工具调用、视觉理解、结构化输出、流式思考过程（`<think>`）与美元单价。
- **知识库（RAG）**：索引阶段选用 6 个 Jina 文本嵌入模型，检索重排阶段选用 3 个 Jina Rerank 重排模型（直接保留 Jina 校准相关性分数，无失真重映射）。
- **自定义模型与按次路由后缀**：如果 Amux AI 后续上线了新模型，点击 Amux AI 下的 **添加模型**，输入 https://amux.ai/models 中的模型 ID（规范 ID 或裸名均可）即可使用。在 API Key 开启「请求覆盖」后，还可直接把带路由后缀的模型名（例如 `anthropic/claude-sonnet-5-5:@price` 或 `openai/gpt-6.2-sol:@latency`）作为自定义模型 ID 接入。

> 提示：如果你在 Amux AI 控制台为 API 密钥配置了模型白名单，调用白名单以外的模型时，`gateway.amux.ai` 会返回明确的鉴权错误提示。

## 网络与接口要求

本插件仅通过 HTTPS（443 端口）访问固定的 Amux AI 网关域名 `gateway.amux.ai`：

- `GET https://gateway.amux.ai/v1/me` — 免费 API Key 身份校验
- `POST https://gateway.amux.ai/v1/chat/completions` — 大模型对话、流式输出、工具调用、视觉理解、结构化输出与推理过程
- `POST https://gateway.amux.ai/v1/embeddings` — 文本向量嵌入（适配 Dify 知识库）
- `POST https://gateway.amux.ai/v1/rerank` — 文档检索重排（适配 Dify RAG）

## 预设模型清单

以下单价为 https://gateway.amux.ai/v1/models 的美元起步价（每百万 tokens），各供应商实时报价可在 https://amux.ai/models 查看。

### 大语言模型（66 个 LLM）

| 模型 ID | 显示名称 | 上下文长度 | 最大输出 | 输入 / 输出（美元 / 百万 tokens） | 核心能力 |
|---|---|---:|---:|---|---|
| `anthropic/claude-opus-5-5` | Anthropic: Claude Opus 5.5 | 1,000,000 | 128,000 | $0.20 / $1.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-sonnet-5-5` | Anthropic: Claude Sonnet 5.5 | 1,000,000 | 128,000 | $0.10 / $0.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-haiku-5-5` | Anthropic: Claude Haiku 5.5 | 1,000,000 | 128,000 | $0.015 / $0.075 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6.2-astra` | OpenAI: GPT-6.2 Astra | 1,050,000 | 128,000 | $0.40 / $2.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6.2-sol` | OpenAI: GPT-6.2 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6-luna` | OpenAI: GPT-6 Luna | 1,050,000 | 128,000 | $0.01 / $0.05 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-4-argon` | Google: Gemini 4 Argon | 1,050,000 | 65,536 | $0.40 / $2.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-4-hydrogen` | Google: Gemini 4 Hydrogen | 1,050,000 | 65,536 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `deepseek/deepseek-v4-pro` | DeepSeek: DeepSeek V4 Pro | 1,000,000 | 393,216 | $0.429 / $1.287 | 深度推理、工具调用、结构化输出 |
| `deepseek/deepseek-v4.1-flash` | DeepSeek: DeepSeek V4.1 Flash | 1,000,000 | 384,000 | $0.0975 / $0.39 | 深度推理、工具调用、结构化输出、视觉理解 |
| `moonshotai/kimi-k3.1-pro` | MoonshotAI: Kimi K3.1 Pro | 1,050,000 | 1,050,000 | $1.40 / $7.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `z-ai/glm-5.4` | Z.ai: GLM 5.4 | 1,000,000 | 128,000 | $0.98 / $3.08 | 深度推理、工具调用、结构化输出、视觉理解 |
| `z-ai/glm-5.3-flash` | Z.ai: GLM 5.3 Flash | 1,000,000 | 128,000 | $0.045 / $0.15 | 深度推理、工具调用、结构化输出、视觉理解 |
| `qwen/qwen4-max` | Qwen: Qwen4-Max | 1,000,000 | 262,144 | $1.05 / $3.15 | 深度推理、工具调用、结构化输出、视觉理解 |
| `qwen/qwen3.8-flash` | Qwen: Qwen3.8-Flash | 1,000,000 | 1,000,000 | $0.112 / $0.329 | 工具调用、结构化输出、视觉理解 |
| `minimax/minimax-m4` | MiniMax: MiniMax M4 | 1,000,000 | 512,000 | $0.52 / $2.015 | 深度推理、工具调用、视觉理解 |
| `x-ai/grok-4.7` | xAI: Grok 4.7 | 500,000 | 500,000 | $0.10 / $0.30 | 深度推理、工具调用、结构化输出、视觉理解 |
| `bytedance/seed-2.1-pro` | ByteDance: Seed 2.1 Pro | 1,000,000 | 256,000 | $0.85 / $4.25 | 深度推理、工具调用、结构化输出、视觉理解 |
| `alibaba/qwen3.7-flash` | Qwen: Qwen3.7-Flash | 1,000,000 | 64,000 | $0.0195 / $0.0845 | 深度推理、工具调用、结构化输出、视觉理解 |
| `alibaba/qwen3.7-max` | Qwen: Qwen3.7-Max | 1,000,000 | 64,000 | $1.625 / $4.875 | 深度推理、工具调用、结构化输出 |
| `alibaba/qwen3.7-plus` | Qwen: Qwen3.7-Plus | 1,000,000 | 64,000 | $0.26 / $1.04 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-fable-5` | Anthropic: Claude Fable 5 | 1,000,000 | 128,000 | $1.50 / $7.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-fable-5-1` | Anthropic: Claude Fable 5.1 | 1,000,000 | 128,000 | $1.50 / $7.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-fable-5-2` | Anthropic: Claude Fable 5.2 | 1,000,000 | 128,000 | $1.20 / $6.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-haiku-4-5` | Anthropic: Claude Haiku 4.5 | 200,000 | 64,000 | $0.05 / $0.25 | 深度推理、工具调用、结构化输出 |
| `anthropic/claude-opus-4-6` | Anthropic: Claude Opus 4.6 | 1,000,000 | 128,000 | $0.25 / $1.25 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-opus-4-7` | Anthropic: Claude Opus 4.7 | 1,000,000 | 128,000 | $0.25 / $1.25 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-opus-4-8` | Anthropic: Claude Opus 4.8 | 1,000,000 | 128,000 | $0.25 / $1.25 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-opus-5` | Anthropic: Claude Opus 5 | 1,000,000 | 128,000 | $0.25 / $1.25 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-sonnet-4-6` | Anthropic: Claude Sonnet 4.6 | 1,000,000 | 128,000 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `anthropic/claude-sonnet-5` | Anthropic: Claude Sonnet 5 | 1,000,000 | 128,000 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `bytedance/seed-2.1-turbo` | ByteDance: Seed 2.1 Turbo | 256,000 | 256,000 | $0.425 / $2.125 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.1-pro-preview` | Google: Gemini 3.1 Pro Preview | 1,048,576 | 65,536 | $0.20 / $1.20 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.5-flash` | Google: Gemini 3.5 Flash | 1,048,576 | 65,536 | $1.275 / $7.65 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.5-flash-lite` | Google: Gemini 3.5 Flash Lite | 1,048,576 | 65,536 | $0.255 / $2.125 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.6-flash` | Google: Gemini 3.6 Flash | 1,048,576 | 65,536 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.7-flash` | Google: Gemini 3.7 Flash | 1,048,576 | 65,536 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-3.8-flash` | Google: Gemini 3.8 Flash | 1,050,000 | 65,536 | $0.15 / $0.75 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-4-carbon` | Google: Gemini 4 Carbon | 1,050,000 | 65,536 | $0.40 / $2.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `google/gemini-4-neon` | Google: Gemini 4 Neon | 1,050,000 | 65,536 | $0.30 / $1.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `minimax/minimax-m3` | MiniMax: MiniMax M3 | 1,000,000 | 512,000 | $0.39 / $1.56 | 深度推理、工具调用、视觉理解 |
| `minimax/minimax-m3.1-flash` | MiniMax: MiniMax M3.1-Flash | 1,000,000 | 512,000 | $0.0975 / $0.39 | 深度推理、工具调用、视觉理解 |
| `moonshotai/kimi-k3` | MoonshotAI: Kimi K3 | 1,048,576 | 1,048,576 | $0.90 / $4.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `moonshotai/kimi-k3.1-pro-highspeed` | MoonshotAI: Kimi K3.1 Pro Highspeed | 1,050,000 | 1,050,000 | $2.80 / $14.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.4` | OpenAI: GPT-5.4 | 1,050,000 | 128,000 | $0.25 / $1.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.4-mini` | OpenAI: GPT-5.4 Mini | 400,000 | 128,000 | $0.075 / $0.45 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.4-nano` | OpenAI: GPT-5.4 Nano | 400,000 | 128,000 | $0.16 / $1.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.5` | OpenAI: GPT-5.5 | 1,050,000 | 128,000 | $0.50 / $3.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.6-luna` | OpenAI: GPT-5.6 Luna | 1,050,000 | 128,000 | $0.02 / $0.12 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.6-sol` | OpenAI: GPT-5.6 Sol | 1,050,000 | 128,000 | $0.20 / $1.00 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-5.6-terra` | OpenAI: GPT-5.6 Terra | 1,050,000 | 128,000 | $0.20 / $1.20 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6-astra` | OpenAI: GPT-6 Astra | 1,050,000 | 128,000 | $0.50 / $2.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6-sol` | OpenAI: GPT-6 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6.1-sol` | OpenAI: GPT-6.1 Sol | 1,050,000 | 128,000 | $0.10 / $0.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `openai/gpt-6.1-terra` | OpenAI: GPT-6.1 Terra | 1,050,000 | 128,000 | $0.10 / $0.50 | 深度推理、工具调用、结构化输出、视觉理解 |
| `qwen/qwen3.8-max` | Qwen: Qwen3.8-Max | 1,000,000 | 64,000 | $1.40 / $4.20 | 工具调用、结构化输出、视觉理解 |
| `qwen/qwen3.8-max-0902` | Qwen: Qwen3.8-Max-0902 | 1,000,000 | 128,000 | $2.00 / $6.00 | 工具调用、结构化输出、视觉理解 |
| `tencent/hy3` | Tencent: Hy3 | 262,140 | 131,070 | $0.099 / $0.396 | 深度推理、工具调用、结构化输出 |
| `tencent/hy4-preview` | Tencent: Hy4 Preview | 1,050,000 | 64,000 | $0.6255 / $1.8758 | 深度推理、工具调用、结构化输出 |
| `x-ai/grok-4.3` | xAI: Grok 4.3 | 1,000,000 | 1,000,000 | $0.0625 / $0.125 | 深度推理、工具调用、结构化输出、视觉理解 |
| `x-ai/grok-4.5` | xAI: Grok 4.5 | 500,000 | 500,000 | $0.10 / $0.30 | 深度推理、工具调用、结构化输出、视觉理解 |
| `x-ai/grok-4.6` | xAI: Grok 4.6 | 500,000 | 500,000 | $0.10 / $0.30 | 深度推理、工具调用、结构化输出、视觉理解 |
| `x-ai/grok-build-0.1` | xAI: Grok Build 0.1 | 256,000 | 256,000 | $0.05 / $0.10 | 工具调用、结构化输出、视觉理解 |
| `z-ai/glm-5.2` | Z.ai: GLM 5.2 | 1,000,000 | 128,000 | $0.42 / $1.32 | 深度推理、工具调用、结构化输出 |
| `z-ai/glm-5.3` | Z.ai: GLM 5.3 | 1,000,000 | 128,000 | $0.42 / $1.32 | 深度推理、工具调用、结构化输出 |
| `z-ai/glm-5.3-flashx` | Z.ai: GLM 5.3 FlashX | 1,000,000 | 128,000 | $0.1125 / $0.375 | 深度推理、工具调用、结构化输出、视觉理解 |

### 文本嵌入模型（6 个）

| 模型 ID | 显示名称 | 上下文长度 | 输入（美元 / 百万 tokens） |
|---|---|---:|---|
| `jina/jina-embeddings-v5-text-small` | Jina AI: Jina Embeddings v5 Text Small | 32,768 | $0.05 |
| `jina/jina-embeddings-v5-text-nano` | Jina AI: Jina Embeddings v5 Text Nano | 8,192 | $0.02 |
| `jina/jina-embeddings-v5-omni-small` | Jina AI: Jina Embeddings v5 Omni Small | 32,768 | $0.05 |
| `jina/jina-embeddings-v5-omni-nano` | Jina AI: Jina Embeddings v5 Omni Nano | 8,192 | $0.02 |
| `jina/jina-embeddings-v4` | Jina AI: Jina Embeddings v4 | 32,768 | $0.05 |
| `jina/jina-embeddings-v3` | Jina AI: Jina Embeddings v3 | 8,192 | $0.05 |

### 重排模型（3 个）

| 模型 ID | 显示名称 | 上下文长度 | 输入（美元 / 百万 tokens） |
|---|---|---:|---|
| `jina/jina-reranker-v3.5` | Jina AI: Jina Reranker v3.5 | 131,072 | $0.05 |
| `jina/jina-reranker-v3` | Jina AI: Jina Reranker v3 | 134,144 | $0.05 |
| `jina/jina-reranker-m0` | Jina AI: Jina Reranker M0 | 10,240 | $0.05 |

## 隐私与安全

对话内容、图片、文档与模型参数仅通过 HTTPS 直连发送至 `https://gateway.amux.ai/v1`。本插件不收集、不存储、不记录任何用户输入与模型响应，也不包含任何埋点或遥测。详情请参阅 [PRIVACY.md](../PRIVACY.md) 与 Amux AI 隐私政策：https://amux.ai/docs/legal/privacy 。

## 开源协议

MIT — 详见 [LICENSE](../LICENSE)。
