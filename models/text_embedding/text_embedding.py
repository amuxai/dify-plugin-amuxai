from decimal import Decimal

import requests
from dify_plugin import OAICompatEmbeddingModel
from dify_plugin.entities.model import (
    AIModelEntity,
    EmbeddingInputType,
    FetchFrom,
    I18nObject,
    ModelPropertyKey,
    ModelType,
    PriceConfig,
)
from dify_plugin.entities.model.text_embedding import TextEmbeddingResult
from dify_plugin.errors.model import (
    CredentialsValidateFailedError,
    InvokeAuthorizationError,
    InvokeBadRequestError,
    InvokeConnectionError,
    InvokeError,
    InvokeRateLimitError,
    InvokeServerUnavailableError,
)

from models.common import (
    EMBEDDING_TIMEOUT,
    extract_api_key,
    extract_error_detail,
    normalize_positive_int,
    validate_amux_key,
    validate_positive_int_field,
)

DEFAULT_CUSTOM_EMBEDDING_CONTEXT = 8192
DEFAULT_MAX_CHUNKS = 32


def _embedding_sort_key(item: object) -> int:
    if isinstance(item, dict):
        idx = item.get("index")
        if isinstance(idx, int) and not isinstance(idx, bool):
            return idx
    return 0


def _parse_embedding_batch(
    data: object,
    expected_count: int,
    expected_dim: int | None,
) -> tuple[list[list[float]], int]:
    if not isinstance(data, list) or len(data) != expected_count:
        raise InvokeServerUnavailableError(
            "Amux AI embeddings response returned an unexpected item count."
        )
    ordered = sorted(data, key=_embedding_sort_key)
    vectors: list[list[float]] = []
    dim = expected_dim
    for item in ordered:
        if not isinstance(item, dict):
            raise InvokeServerUnavailableError(
                "Amux AI embeddings response contained invalid item."
            )
        vec = item.get("embedding")
        if not isinstance(vec, list) or not vec:
            raise InvokeServerUnavailableError(
                "Amux AI embeddings response missing vector data."
            )
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in vec):
            raise InvokeServerUnavailableError(
                "Amux AI embeddings response contained non-numeric vector values."
            )
        if dim is None:
            dim = len(vec)
        elif len(vec) != dim:
            raise InvokeServerUnavailableError(
                "Amux AI embeddings response returned inconsistent vector dimensions."
            )
        vectors.append([float(v) for v in vec])
    assert dim is not None
    return vectors, dim


class AmuxTextEmbeddingModel(OAICompatEmbeddingModel):
    def _count_tokens_safe(self, text: str) -> int:
        try:
            return self._get_num_tokens_by_gpt2(text)
        except (OSError, RuntimeError, ValueError, KeyError, requests.RequestException):
            # Conservative fallback when the tokenizer cannot run (e.g. air-gapped container).
            return len(text.encode("utf-8"))

    def _truncate_text(self, text: str, context_size: int) -> str:
        # Every BPE token encodes at least 1 UTF-8 byte, so short chunks never exceed context_size.
        if len(text.encode("utf-8")) <= context_size:
            return text
        num_tokens = self._count_tokens_safe(text)
        if num_tokens <= context_size:
            return text
        lower, upper = 0, len(text)
        for estimate in (
            min(context_size, len(text)),
            len(text) * context_size // num_tokens,
        ):
            if (
                lower < estimate < upper
                and self._count_tokens_safe(text[:estimate]) <= context_size
            ):
                lower = estimate
        while lower + 1 < upper:
            middle = (lower + upper) // 2
            if self._count_tokens_safe(text[:middle]) <= context_size:
                lower = middle
            else:
                upper = middle
        return text[:lower]

    def _invoke(
        self,
        model: str,
        credentials: dict,
        texts: list[str],
        user: str | None = None,
        input_type: EmbeddingInputType = EmbeddingInputType.DOCUMENT,
    ) -> TextEmbeddingResult:
        del user, input_type
        if not texts:
            usage = self._calc_response_usage(
                model=model, credentials=credentials, tokens=0
            )
            return TextEmbeddingResult(embeddings=[], usage=usage, model=model)

        try:
            cleaned = extract_api_key(credentials)
        except CredentialsValidateFailedError as exc:
            raise InvokeAuthorizationError(str(exc)) from exc

        model_id = model.strip()
        context_size = self._get_context_size(model_id, credentials)
        max_chunks = max(1, self._get_max_chunks(model_id, credentials))
        inputs = [self._truncate_text(text, context_size) for text in texts]

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cleaned}",
        }

        batched_embeddings: list[list[float]] = []
        dimension: int | None = None
        used_tokens = 0

        for start in range(0, len(inputs), max_chunks):
            batch = inputs[start : start + max_chunks]
            payload = {
                "model": model_id,
                "input": batch,
            }
            try:
                response = requests.post(
                    "https://gateway.amux.ai/v1/embeddings",
                    headers=headers,
                    json=payload,
                    timeout=EMBEDDING_TIMEOUT,
                )
            except requests.RequestException as exc:
                raise InvokeConnectionError(f"Could not reach Amux AI: {exc}") from exc

            try:
                if response.status_code in (401, 403):
                    raise InvokeAuthorizationError(extract_error_detail(response))
                if response.status_code == 429:
                    raise InvokeRateLimitError(extract_error_detail(response))
                if response.status_code in (400, 402, 404, 413, 422):
                    raise InvokeBadRequestError(extract_error_detail(response))
                if response.status_code != 200:
                    raise InvokeServerUnavailableError(
                        f"Amux AI embeddings failed ({response.status_code}): "
                        f"{extract_error_detail(response)}"
                    )
                body = response.json()
            except InvokeError:
                raise
            except ValueError as exc:
                raise InvokeServerUnavailableError(
                    f"Invalid JSON response from Amux AI: {exc}"
                ) from exc
            finally:
                response.close()

            if not isinstance(body, dict):
                raise InvokeServerUnavailableError(
                    "Amux AI embeddings response must be a JSON object."
                )

            batch_vectors, dimension = _parse_embedding_batch(
                body.get("data"),
                len(batch),
                dimension,
            )
            batched_embeddings.extend(batch_vectors)

            usage_obj = body.get("usage")
            if isinstance(usage_obj, dict):
                raw_total = usage_obj.get("total_tokens")
                raw_prompt = usage_obj.get("prompt_tokens")
                if isinstance(raw_total, int) and not isinstance(raw_total, bool):
                    used_tokens += raw_total
                elif isinstance(raw_prompt, int) and not isinstance(raw_prompt, bool):
                    used_tokens += raw_prompt

        usage = self._calc_response_usage(
            model=model, credentials=credentials, tokens=used_tokens
        )
        return TextEmbeddingResult(
            embeddings=batched_embeddings, usage=usage, model=model
        )

    def validate_credentials(self, model: str, credentials: dict) -> None:
        if not model or not model.strip():
            raise CredentialsValidateFailedError("Model ID is required.")
        validate_positive_int_field(credentials, "context_size", "Context size")
        validate_amux_key(credentials)

    def get_customizable_model_schema(
        self, model: str, credentials: dict
    ) -> AIModelEntity:
        context_size = normalize_positive_int(
            credentials,
            "context_size",
            DEFAULT_CUSTOM_EMBEDDING_CONTEXT,
        )
        return AIModelEntity(
            model=model,
            label=I18nObject(en_us=model),
            model_type=ModelType.TEXT_EMBEDDING,
            fetch_from=FetchFrom.CUSTOMIZABLE_MODEL,
            model_properties={
                ModelPropertyKey.CONTEXT_SIZE: context_size,
                ModelPropertyKey.MAX_CHUNKS: DEFAULT_MAX_CHUNKS,
            },
            parameter_rules=[],
            pricing=PriceConfig(
                input=Decimal(0),
                unit=Decimal(0),
                currency="USD",
            ),
        )

    @property
    def _invoke_error_mapping(self) -> dict[type[InvokeError], list[type[Exception]]]:
        return {
            InvokeConnectionError: [InvokeConnectionError, requests.RequestException],
            InvokeServerUnavailableError: [InvokeServerUnavailableError],
            InvokeRateLimitError: [InvokeRateLimitError],
            InvokeAuthorizationError: [InvokeAuthorizationError],
            InvokeBadRequestError: [InvokeBadRequestError],
        }
