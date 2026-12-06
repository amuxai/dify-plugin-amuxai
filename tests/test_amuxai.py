"""Offline unit tests for the Amux AI Dify plugin (all HTTP calls mocked)."""

import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest
import requests
import yaml
from dify_plugin.core.model_factory import ModelFactory
from dify_plugin.entities.model import ModelFeature, ModelPropertyKey, ModelType
from dify_plugin.entities.model.message import PromptMessageTool, UserPromptMessage
from dify_plugin.entities.model.provider import ModelProviderConfiguration
from dify_plugin.errors.model import (
    CredentialsValidateFailedError,
    InvokeAuthorizationError,
    InvokeBadRequestError,
    InvokeConnectionError,
    InvokeRateLimitError,
    InvokeServerUnavailableError,
)

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://gateway.amux.ai/v1"
COMMON_GET = "models.common.requests.get"
LLM_POST = "dify_plugin.interfaces.model.openai_compatible.llm.requests.post"
EMBED_POST = "models.text_embedding.text_embedding.requests.post"
RERANK_POST = "models.rerank.rerank.requests.post"
CREDS = {"api_key": "amux-test-key"}


class FakeResponse:
    def __init__(self, status_code=200, body=None, sse_events=None, text=None):
        self.status_code = status_code
        self._body = body
        self._sse = sse_events
        self.headers = {
            "Content-Type": "text/event-stream" if sse_events else "application/json"
        }
        self.encoding = "utf-8"
        if text is not None:
            self.text = text
        elif body is not None:
            self.text = json.dumps(body)
        else:
            self.text = ""

    def json(self):
        if self._body is None:
            raise ValueError("No JSON body")
        return self._body

    def iter_content(self, chunk_size=512):
        del chunk_size
        for event in self._sse:
            yield f"data: {json.dumps(event)}\n\n".encode()
        yield b"data: [DONE]\n\n"

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture
def provider(monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.syspath_prepend(str(ROOT))
    from models.llm.llm import AmuxLargeLanguageModel
    from models.rerank.rerank import AmuxRerankModel
    from models.text_embedding.text_embedding import AmuxTextEmbeddingModel
    from provider.amuxai import AmuxProvider

    config = ModelProviderConfiguration(
        **yaml.safe_load((ROOT / "provider/amuxai.yaml").read_text(encoding="utf-8"))
    )
    factory = ModelFactory(
        config,
        {
            ModelType.LLM: AmuxLargeLanguageModel,
            ModelType.TEXT_EMBEDDING: AmuxTextEmbeddingModel,
            ModelType.RERANK: AmuxRerankModel,
        },
    )
    return AmuxProvider(config, factory)


def chat_completion(content="hello", model="anthropic/claude-sonnet-5-5"):
    return {
        "id": "chatcmpl-1",
        "object": "chat.completion",
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 12, "completion_tokens": 4, "total_tokens": 16},
    }


def extract_sent_request(mock_post):
    kwargs = mock_post.call_args.kwargs
    body = kwargs.get("json")
    if body is None:
        body = json.loads(kwargs["data"])
    return mock_post.call_args.args[0], kwargs["headers"], body


def test_predefined_models_loaded_with_expected_metadata(provider):
    llms = provider.models(ModelType.LLM)
    embeddings = provider.models(ModelType.TEXT_EMBEDDING)
    reranks = provider.models(ModelType.RERANK)

    assert len(llms) == 66
    assert len(embeddings) == 6
    assert len(reranks) == 3

    for model_schema in llms:
        assert model_schema.model_properties[ModelPropertyKey.CONTEXT_SIZE] > 0
        max_tokens_rule = next(
            r for r in model_schema.parameter_rules if r.name == "max_tokens"
        )
        assert max_tokens_rule.max >= 1
        assert model_schema.pricing.unit == Decimal("0.000001")
        assert model_schema.pricing.currency == "USD"

    llm_map = {m.model: m for m in llms}
    sonnet = llm_map["anthropic/claude-sonnet-5-5"]
    assert sonnet.model_properties[ModelPropertyKey.CONTEXT_SIZE] == 1000000
    assert sonnet.pricing.input == Decimal("0.1")
    assert sonnet.pricing.output == Decimal("0.5")
    assert sonnet.pricing.unit == Decimal("0.000001")
    assert sonnet.pricing.currency == "USD"
    assert ModelFeature.VISION in sonnet.features
    assert ModelFeature.TOOL_CALL in sonnet.features
    assert ModelFeature.MULTI_TOOL_CALL in sonnet.features
    assert ModelFeature.STRUCTURED_OUTPUT in sonnet.features
    assert ModelFeature.AGENT_THOUGHT in sonnet.features

    # Capability accuracy edge cases from live catalog
    assert ModelFeature.VISION not in llm_map["deepseek/deepseek-v4-pro"].features
    assert ModelFeature.AGENT_THOUGHT not in llm_map["qwen/qwen3.8-flash"].features
    assert ModelFeature.STRUCTURED_OUTPUT not in llm_map["minimax/minimax-m4"].features
    minimax_rules = {r.name for r in llm_map["minimax/minimax-m4"].parameter_rules}
    assert "response_format" not in minimax_rules

    emb_map = {m.model: m for m in embeddings}
    assert (
        emb_map["jina/jina-embeddings-v4"].model_properties[
            ModelPropertyKey.CONTEXT_SIZE
        ]
        == 32768
    )
    assert emb_map["jina/jina-embeddings-v5-text-nano"].pricing.input == Decimal("0.02")

    rerank_map = {m.model: m for m in reranks}
    assert (
        rerank_map["jina/jina-reranker-v3.5"].model_properties[
            ModelPropertyKey.CONTEXT_SIZE
        ]
        == 131072
    )
    assert rerank_map["jina/jina-reranker-v3.5"].pricing.input == Decimal("0.05")


def test_validate_provider_credentials_uses_unbilled_me_endpoint(provider):
    ok_resp = FakeResponse(
        status_code=200, body={"apiKeyId": "k_1", "workspaceId": "ws_1"}
    )
    with patch(COMMON_GET, return_value=ok_resp) as mock_get:
        provider.validate_provider_credentials({"api_key": "  amux-valid-key  "})

    assert mock_get.call_args.args[0] == f"{BASE}/me"
    assert (
        mock_get.call_args.kwargs["headers"]["Authorization"] == "Bearer amux-valid-key"
    )
    assert mock_get.call_args.kwargs["timeout"] == (10, 30)


def test_validate_provider_credentials_rejects_bad_keys_and_errors(provider):
    with pytest.raises(CredentialsValidateFailedError):
        provider.validate_provider_credentials({"api_key": "   "})

    with pytest.raises(CredentialsValidateFailedError, match="control characters"):
        provider.validate_provider_credentials({"api_key": "amux-line1\namux-line2"})

    bad_resp = FakeResponse(
        status_code=401,
        body={"error": {"message": "Invalid API key", "type": "authentication"}},
    )
    with (
        patch(COMMON_GET, return_value=bad_resp),
        pytest.raises(CredentialsValidateFailedError, match="Invalid API key"),
    ):
        provider.validate_provider_credentials(dict(CREDS))

    fastapi_422 = FakeResponse(
        status_code=422,
        body={"detail": [{"loc": ["body", "input"], "msg": "Field required"}]},
    )
    with (
        patch(COMMON_GET, return_value=fastapi_422),
        pytest.raises(
            CredentialsValidateFailedError, match="body.input: Field required"
        ),
    ):
        provider.validate_provider_credentials(dict(CREDS))

    with (
        patch(COMMON_GET, side_effect=requests.ConnectionError("dns failure")),
        pytest.raises(CredentialsValidateFailedError, match="Could not reach Amux AI"),
    ):
        provider.validate_provider_credentials(dict(CREDS))


def test_llm_invoke_with_tools_structured_output_and_non_stream_strips_stream_options(
    provider,
):
    llm = provider.get_model_instance(ModelType.LLM)
    tool = PromptMessageTool(
        name="lookup_price",
        description="Look up model pricing",
        parameters={"type": "object", "properties": {"model": {"type": "string"}}},
    )
    schema_json = json.dumps(
        {
            "name": "answer",
            "schema": {"type": "object", "properties": {"ok": {"type": "boolean"}}},
        }
    )
    with patch(
        LLM_POST, return_value=FakeResponse(body=chat_completion())
    ) as mock_post:
        result = llm._invoke(
            "anthropic/claude-sonnet-5-5",
            {"api_key": "amux-test-key", "function_calling_type": ""},
            [UserPromptMessage(content="hi")],
            {
                "max_tokens": 128,
                "response_format": "json_schema",
                "json_schema": schema_json,
                "stream_options": {"include_usage": True},
            },
            tools=[tool],
            stream=False,
        )

    url, headers, body = extract_sent_request(mock_post)
    assert url == f"{BASE}/chat/completions"
    assert headers["Authorization"] == "Bearer amux-test-key"
    assert body["model"] == "anthropic/claude-sonnet-5-5"
    assert body["tools"][0]["function"]["name"] == "lookup_price"
    assert body["response_format"]["type"] == "json_schema"
    assert "stream_options" not in body
    assert result.message.content == "hello"


def test_llm_stream_wraps_reasoning_and_requests_usage(provider):
    llm = provider.get_model_instance(ModelType.LLM)
    events = [
        {"choices": [{"index": 0, "delta": {"reasoning_content": "step 1"}}]},
        {
            "choices": [
                {
                    "index": 0,
                    "delta": {"content": "final answer"},
                    "finish_reason": "stop",
                }
            ]
        },
        {
            "choices": [],
            "usage": {"prompt_tokens": 10, "completion_tokens": 6, "total_tokens": 16},
        },
    ]
    with patch(LLM_POST, return_value=FakeResponse(sse_events=events)) as mock_post:
        chunks = list(
            llm._invoke(
                "deepseek/deepseek-v4.1-flash",
                dict(CREDS),
                [UserPromptMessage(content="solve")],
                {},
                stream=True,
            )
        )

    _, _, body = extract_sent_request(mock_post)
    assert body["stream"] is True
    assert body["stream_options"] == {"include_usage": True}

    content = "".join(c.delta.message.content or "" for c in chunks)
    assert "<think>" in content and "step 1" in content and "final answer" in content
    assert chunks[-1].delta.usage.prompt_tokens == 10
    assert chunks[-1].delta.usage.completion_tokens == 6


def test_llm_customizable_model_schema_handles_blank_optional_fields(provider):
    llm = provider.get_model_instance(ModelType.LLM)
    schema = llm.get_customizable_model_schema(
        "anthropic/claude-fable-5-2",
        {
            "api_key": "amux-test-key",
            "context_size": "",
            "max_tokens_to_sample": "   ",
            "function_calling_type": "tool_call",
            "vision_support": "support",
        },
    )
    assert schema.model == "anthropic/claude-fable-5-2"
    assert schema.model_properties[ModelPropertyKey.CONTEXT_SIZE] == 128000
    max_tokens_rule = next(r for r in schema.parameter_rules if r.name == "max_tokens")
    assert max_tokens_rule.max == 16384
    assert ModelFeature.VISION in schema.features
    assert ModelFeature.MULTI_TOOL_CALL in schema.features
    assert ModelFeature.STREAM_TOOL_CALL in schema.features


def test_embedding_invoke_sends_minimal_compatible_payload_and_batches(provider):
    emb = provider.get_model_instance(ModelType.TEXT_EMBEDDING)

    empty = emb.invoke("jina/jina-embeddings-v4", dict(CREDS), texts=[])
    assert empty.embeddings == []
    assert empty.usage.total_tokens == 0

    resp_body = {
        "object": "list",
        "model": "jina/jina-embeddings-v4",
        "data": [
            {"object": "embedding", "index": 1, "embedding": [0.4, 0.5]},
            {"object": "embedding", "index": 0, "embedding": [0.1, 0.2]},
        ],
        "usage": {"prompt_tokens": 9},
    }
    with patch(EMBED_POST, return_value=FakeResponse(body=resp_body)) as mock_post:
        result = emb.invoke(
            "jina/jina-embeddings-v4",
            dict(CREDS),
            texts=["first", "second"],
            user="end-user-123",
        )

    url, headers, body = extract_sent_request(mock_post)
    assert url == f"{BASE}/embeddings"
    assert headers["Authorization"] == "Bearer amux-test-key"
    assert body == {"model": "jina/jina-embeddings-v4", "input": ["first", "second"]}
    assert "encoding_format" not in body
    assert "user" not in body
    assert result.embeddings == [[0.1, 0.2], [0.4, 0.5]]
    assert result.usage.total_tokens == 9


def test_embedding_customizable_schema_and_public_invoke_error_mapping(provider):
    emb = provider.get_model_instance(ModelType.TEXT_EMBEDDING)
    schema = emb.get_customizable_model_schema(
        "jina/jina-embeddings-v5-omni-small",
        {"api_key": "amux-test-key", "context_size": ""},
    )
    assert schema.model_properties[ModelPropertyKey.CONTEXT_SIZE] == 8192
    assert schema.model_properties[ModelPropertyKey.MAX_CHUNKS] == 32

    for status_code, expected_exc in (
        (401, InvokeAuthorizationError),
        (402, InvokeBadRequestError),
        (429, InvokeRateLimitError),
        (502, InvokeServerUnavailableError),
    ):
        err_resp = FakeResponse(
            status_code=status_code, body={"error": {"message": "err"}}
        )
        with patch(EMBED_POST, return_value=err_resp), pytest.raises(expected_exc):
            emb.invoke("jina/jina-embeddings-v4", dict(CREDS), texts=["x"])

    with (
        patch(EMBED_POST, side_effect=requests.Timeout("timed out")),
        pytest.raises(InvokeConnectionError),
    ):
        emb.invoke("jina/jina-embeddings-v4", dict(CREDS), texts=["x"])

    # Fast path skips tokenizer for short chunks; air-gapped fallback truncates cleanly.
    with patch.object(
        emb, "_get_num_tokens_by_gpt2", side_effect=RuntimeError("offline")
    ):
        assert emb._truncate_text("short chunk", 100) == "short chunk"
        assert emb._truncate_text("a" * 50, 10) == "a" * 10


def test_rerank_invoke_omits_null_top_n_deduplicates_and_preserves_scores(provider):
    rerank = provider.get_model_instance(ModelType.RERANK)
    resp_body = {
        "model": "jina/jina-reranker-v3.5",
        "results": [
            {"index": 1, "relevance_score": 0.91, "document": {"text": "doc B"}},
            {"index": 1, "relevance_score": 0.85, "document": {"text": "doc B dup"}},
            {"index": True, "relevance_score": 0.99},
            {"index": 0, "relevance_score": True},
            {"index": 0, "relevance_score": 0.25, "document": {"text": "doc A"}},
        ],
    }
    with patch(RERANK_POST, return_value=FakeResponse(body=resp_body)) as mock_post:
        result = rerank.invoke(
            "jina/jina-reranker-v3.5",
            dict(CREDS),
            query="best match",
            docs=["doc A", "doc B"],
            score_threshold=0.5,
            top_n=None,
        )

    url, headers, body = extract_sent_request(mock_post)
    assert url == f"{BASE}/rerank"
    assert headers["Authorization"] == "Bearer amux-test-key"
    assert body["model"] == "jina/jina-reranker-v3.5"
    assert "top_n" not in body
    assert len(result.docs) == 1
    assert result.docs[0].index == 1
    assert result.docs[0].text == "doc B"
    assert result.docs[0].score == pytest.approx(0.91)


def test_rerank_passes_positive_top_n_and_handles_empty_inputs(provider):
    rerank = provider.get_model_instance(ModelType.RERANK)

    empty = rerank.invoke("jina/jina-reranker-v3.5", dict(CREDS), query="q", docs=[])
    assert empty.docs == []

    with pytest.raises(InvokeBadRequestError):
        rerank.invoke("jina/jina-reranker-v3.5", dict(CREDS), query="   ", docs=["doc"])

    resp_body = {"results": [{"index": 0, "relevance_score": 0.88}]}
    with patch(RERANK_POST, return_value=FakeResponse(body=resp_body)) as mock_post:
        result = rerank.invoke(
            "jina/jina-reranker-v3.5",
            dict(CREDS),
            query="q",
            docs=["only doc"],
            top_n=1,
        )

    _, _, body = extract_sent_request(mock_post)
    assert body["top_n"] == 1
    assert len(result.docs) == 1
    assert result.docs[0].text == "only doc"
    assert result.docs[0].score == pytest.approx(0.88)


@pytest.mark.parametrize(
    ("status_code", "expected_exc"),
    [
        (401, InvokeAuthorizationError),
        (403, InvokeAuthorizationError),
        (402, InvokeBadRequestError),
        (429, InvokeRateLimitError),
        (400, InvokeBadRequestError),
        (422, InvokeBadRequestError),
        (502, InvokeServerUnavailableError),
    ],
)
def test_rerank_public_invoke_preserves_http_error_types(
    provider, status_code, expected_exc
):
    rerank = provider.get_model_instance(ModelType.RERANK)
    err_resp = FakeResponse(
        status_code=status_code, body={"error": {"message": "boom"}}
    )
    with patch(RERANK_POST, return_value=err_resp), pytest.raises(expected_exc):
        rerank.invoke("jina/jina-reranker-v3.5", dict(CREDS), query="q", docs=["d"])


def test_rerank_connection_error_and_model_credential_validation(provider):
    rerank = provider.get_model_instance(ModelType.RERANK)
    with (
        patch(RERANK_POST, side_effect=requests.Timeout("timed out")),
        pytest.raises(InvokeConnectionError),
    ):
        rerank.invoke("jina/jina-reranker-v3.5", dict(CREDS), query="q", docs=["d"])

    llm = provider.get_model_instance(ModelType.LLM)
    with pytest.raises(CredentialsValidateFailedError, match="Context size"):
        llm.validate_credentials(
            "anthropic/claude-sonnet-5-5",
            {"api_key": "amux-test-key", "context_size": "128k"},
        )
    with pytest.raises(CredentialsValidateFailedError, match="Upper bound"):
        llm.validate_credentials(
            "anthropic/claude-sonnet-5-5",
            {"api_key": "amux-test-key", "max_tokens_to_sample": "0"},
        )

    ok_resp = FakeResponse(status_code=200, body={"apiKeyId": "k_1"})
    for model_type in (ModelType.LLM, ModelType.TEXT_EMBEDDING, ModelType.RERANK):
        inst = provider.get_model_instance(model_type)
        with pytest.raises(CredentialsValidateFailedError):
            inst.validate_credentials("  ", dict(CREDS))
        with patch(COMMON_GET, return_value=ok_resp):
            inst.validate_credentials("anthropic/claude-sonnet-5-5", dict(CREDS))
