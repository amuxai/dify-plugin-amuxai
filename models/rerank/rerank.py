import requests
from dify_plugin import RerankModel
from dify_plugin.entities.model import AIModelEntity, FetchFrom, I18nObject, ModelType
from dify_plugin.entities.model.rerank import RerankDocument, RerankResult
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
    RERANK_TIMEOUT,
    extract_api_key,
    extract_error_detail,
    validate_amux_key,
)


class AmuxRerankModel(RerankModel):
    def _invoke(
        self,
        model: str,
        credentials: dict,
        query: str,
        docs: list[str],
        score_threshold: float | None = None,
        top_n: int | None = None,
        user: str | None = None,
    ) -> RerankResult:
        del user
        if not docs:
            return RerankResult(model=model, docs=[])
        if not query or not query.strip():
            raise InvokeBadRequestError("Rerank query must not be empty.")

        try:
            cleaned = extract_api_key(credentials)
        except CredentialsValidateFailedError as exc:
            raise InvokeAuthorizationError(str(exc)) from exc

        model_id = model.strip()
        payload: dict[str, object] = {
            "model": model_id,
            "query": query,
            "documents": docs,
            "return_documents": True,
        }
        if top_n is not None and top_n > 0:
            payload["top_n"] = top_n

        try:
            response = requests.post(
                "https://gateway.amux.ai/v1/rerank",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {cleaned}",
                },
                json=payload,
                timeout=RERANK_TIMEOUT,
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
                    f"Amux AI rerank failed ({response.status_code}): "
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

        raw_results = body.get("results") if isinstance(body, dict) else None
        if not isinstance(raw_results, list):
            raise InvokeServerUnavailableError(
                "Amux AI rerank response missing results."
            )

        rerank_docs: list[RerankDocument] = []
        seen_indices: set[int] = set()
        for item in raw_results:
            if not isinstance(item, dict):
                continue
            index = item.get("index")
            score = item.get("relevance_score")
            if (
                isinstance(index, bool)
                or not isinstance(index, int)
                or not (0 <= index < len(docs))
            ):
                continue
            if index in seen_indices:
                continue
            if isinstance(score, bool) or not isinstance(score, (int, float)):
                continue
            seen_indices.add(index)

            doc_field = item.get("document")
            if isinstance(doc_field, dict) and isinstance(doc_field.get("text"), str):
                text = doc_field["text"]
            elif isinstance(doc_field, str):
                text = doc_field
            else:
                text = docs[index]

            score_val = float(score)
            if score_threshold is None or score_val >= score_threshold:
                rerank_docs.append(
                    RerankDocument(index=index, text=text, score=score_val)
                )

        rerank_docs.sort(key=lambda doc: doc.score, reverse=True)
        return RerankResult(model=model, docs=rerank_docs)

    def validate_credentials(self, model: str, credentials: dict) -> None:
        if not model or not model.strip():
            raise CredentialsValidateFailedError("Model ID is required.")
        validate_amux_key(credentials)

    def get_customizable_model_schema(
        self, model: str, credentials: dict
    ) -> AIModelEntity:
        del credentials
        return AIModelEntity(
            model=model,
            label=I18nObject(en_us=model),
            model_type=ModelType.RERANK,
            fetch_from=FetchFrom.CUSTOMIZABLE_MODEL,
            model_properties={},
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
