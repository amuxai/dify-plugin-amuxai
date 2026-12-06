# Amux AI

**一个 API 接入所有主流模型 —— 低至官方价 0.5 折，多家报价一目了然，支持智能路由与自动容灾。**

## 概述

[Amux AI](https://amux.ai) 是统一的大模型 API 聚合网关，只需一把 API Key，即可在 Dify 中稳定调用各大主流闭源与开源模型。

本官方插件开箱支持 Dify 三大核心模型类型：

- **大语言模型（LLM）**：覆盖 Anthropic Claude、OpenAI GPT、Google Gemini、DeepSeek、Kimi、GLM、Qwen、MiniMax、Grok、Seed 等主流对话与推理模型，完整支持工具调用、视觉理解、结构化输出与流式思考过程（`<think>`）。
- **文本嵌入模型（Text Embedding）**：支持 Jina Embeddings 系列，适配 Dify 知识库构建与索引。
- **重排模型（Rerank）**：支持 Jina Reranker 系列，适配 Dify RAG 检索重排，直接保留校准相关性分数。

完整模型列表、上下文规格与各供应商实时报价会随平台持续更新，请直接查看 [Amux AI 实时模型目录](https://amux.ai/models)。

## 核心特性

- **一把 Key 打通 Agent + RAG 全链路**：在 Dify 中同时使用前沿对话模型、向量嵌入与文档重排，无需维护多家上游账号。
- **多家供应商实时比价**：同一模型多路报价透明对比，采购折扣直接折算进每百万 token 单价，无平台附加费，按量计费即刻可用。
- **官方质量层与低价层独立分池**：在 Amux AI 控制台按 API Key 自由选择——**低价层**追求极致成本，**官方质量层**追求最高稳定，两套候选池严格隔离、互不混排。
- **毫秒级智能路由与自动容灾**：支持按价格、延迟、吞吐或成功率自动选路；上游供应商报错或超时时自动无缝切换至下一家健康渠道，Dify 工作流无需手写重试逻辑。
- **零消耗验权与细粒度管控**：保存密钥时走 `GET /v1/me` 免计费校验；支持在控制台按 Key 设置消费限额、模型白名单与路由策略。

## 配置与使用

1. 在 Dify 插件市场安装 **Amux AI** 插件。
2. 前往 [Amux AI 控制台](https://amux.ai/keys) 创建一把 API 密钥（以 `amux-` 开头）。
3. 打开 Dify **设置 > 模型供应商 > Amux AI**，粘贴 API 密钥并点击 **保存**。

保存后，所有预置 LLM、文本嵌入与重排模型即可直接在 Chatflow、Workflow、Agent 和知识库中选用。

### 自定义模型与按次路由后缀

当 Amux AI 上线新模型时，无需等待插件更新，点击 Amux AI 下的 **添加模型**，输入 [模型目录](https://amux.ai/models) 中的模型 ID（规范 ID 如 `anthropic/claude-sonnet-5-5` 或裸名均可）即可使用。在 API 密钥开启「请求覆盖」后，还可直接填写带路由后缀的模型名（例如 `anthropic/claude-sonnet-5-5:@price` 或 `openai/gpt-6.2-sol:@latency`）按次指定选路策略。

> 提示：如果你在 Amux AI 控制台为密钥配置了模型白名单，调用白名单以外的模型时，`gateway.amux.ai` 会返回清晰的鉴权错误提示。

## 网络与隐私

- **接口地址**：仅通过 HTTPS（443 端口）连接 `https://gateway.amux.ai/v1`（`/v1/me`、`/v1/chat/completions`、`/v1/embeddings`、`/v1/rerank`）。
- **隐私保护**：本插件不收集、不存储、不记录任何用户输入或模型回复，也不含任何遥测埋点。详见 [PRIVACY.md](../PRIVACY.md) 与 [Amux AI 隐私政策](https://amux.ai/docs/legal/privacy)。

## 相关链接与支持

[官网](https://amux.ai) · [实时模型目录](https://amux.ai/models) · [开发文档](https://amux.ai/docs) · [API 密钥](https://amux.ai/keys) · [帮助中心](https://amux.ai/support) · [X (@amuxai)](https://x.com/amuxai)

- **开源仓库**：https://github.com/amuxai/dify-plugin-amuxai
- **联系邮箱**：support@amux.ai
- **开源协议**：[MIT](../LICENSE)
