# Privacy Policy

## What data this plugin sends

When a Dify application invokes an Amux AI model through this plugin, the plugin transmits request payloads over HTTPS to the fixed Amux AI API endpoint at `https://gateway.amux.ai/v1`:

- **Credential validation** (`GET /v1/me`): sends your Amux AI API key in the `Authorization` header to verify key identity without generating billable tokens.
- **Large language models** (`POST /v1/chat/completions`): sends chat messages, images (when using vision-capable models), tool definitions, and model parameters.
- **Text embedding models** (`POST /v1/embeddings`): sends the text chunks to be embedded.
- **Rerank models** (`POST /v1/rerank`): sends the search query and candidate documents to be ranked.

The plugin sends data only to `gateway.amux.ai` and to no other third-party service.

## What data this plugin stores or collects

This plugin does not collect, store, log, or retain user prompts, documents, images, or model responses, and it includes no analytics or telemetry. Your Amux AI API key is stored and managed solely by Dify as a secret credential.

## Amux AI service privacy policy

Requests sent to `https://gateway.amux.ai/v1` are processed by Amux AI under the Amux AI Privacy Policy: https://amux.ai/docs/legal/privacy

For privacy questions or data requests, contact support@amux.ai.
