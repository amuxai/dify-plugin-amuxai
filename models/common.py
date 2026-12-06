from collections.abc import Mapping

import requests
from dify_plugin.errors.model import CredentialsValidateFailedError

BASE_URL = "https://gateway.amux.ai/v1"
VALIDATION_TIMEOUT = (10, 30)
EMBEDDING_TIMEOUT = (10, 120)
RERANK_TIMEOUT = (10, 60)


def extract_api_key(credentials: Mapping[str, object]) -> str:
    """Return a trimmed Amux AI key or raise CredentialsValidateFailedError."""
    raw_value = credentials.get("api_key")
    if not isinstance(raw_value, str):
        raise CredentialsValidateFailedError("Amux AI key is required.")
    cleaned = raw_value.strip()
    if not cleaned:
        raise CredentialsValidateFailedError("Amux AI key is required.")
    if any(ch in cleaned for ch in ("\r", "\n", "\x00")):
        raise CredentialsValidateFailedError(
            "Amux AI key contains invalid control characters."
        )
    return cleaned


def extract_error_detail(response: requests.Response) -> str:
    """Extract a concise human-readable error message from an Amux AI HTTP error."""
    try:
        payload = response.json()
    except ValueError:
        payload = None
    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict) and isinstance(error.get("message"), str):
            return error["message"]
        detail = payload.get("detail")
        if isinstance(detail, str) and detail.strip():
            return detail
        if isinstance(detail, list) and detail:
            parts: list[str] = []
            for item in detail[:3]:
                if isinstance(item, dict):
                    msg = item.get("msg")
                    loc = item.get("loc")
                    if isinstance(msg, str):
                        prefix = (
                            ".".join(str(p) for p in loc)
                            if isinstance(loc, list)
                            else ""
                        )
                        parts.append(f"{prefix}: {msg}" if prefix else msg)
                elif isinstance(item, str):
                    parts.append(item)
            if parts:
                return "; ".join(parts)
    return response.text[:200]


def validate_positive_int_field(
    credentials: Mapping[str, object],
    field_name: str,
    label: str,
) -> None:
    """Validate an optional positive-integer string field when present and non-empty."""
    raw_value = credentials.get(field_name)
    if raw_value is None:
        return
    if isinstance(raw_value, bool):
        raise CredentialsValidateFailedError(f"{label} must be a positive integer.")
    text = str(raw_value).strip()
    if not text:
        return
    try:
        parsed = int(text)
    except ValueError as exc:
        raise CredentialsValidateFailedError(
            f"{label} must be a positive integer."
        ) from exc
    if parsed <= 0:
        raise CredentialsValidateFailedError(f"{label} must be a positive integer.")


def normalize_positive_int(
    credentials: Mapping[str, object],
    field_name: str,
    default: int,
) -> int:
    """Parse a positive integer field with a safe fallback when blank or invalid."""
    raw_value = credentials.get(field_name)
    if raw_value is None or isinstance(raw_value, bool):
        return default
    text = str(raw_value).strip()
    if not text:
        return default
    try:
        parsed = int(text)
    except ValueError:
        return default
    return parsed if parsed > 0 else default


def validate_amux_key(credentials: Mapping[str, object]) -> None:
    """Verify an Amux AI key against GET /v1/me without incurring token usage."""
    cleaned = extract_api_key(credentials)

    try:
        response = requests.get(
            "https://gateway.amux.ai/v1/me",
            headers={"Authorization": f"Bearer {cleaned}"},
            timeout=VALIDATION_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise CredentialsValidateFailedError(f"Could not reach Amux AI: {exc}") from exc

    try:
        if response.status_code != 200:
            detail = extract_error_detail(response)
            raise CredentialsValidateFailedError(
                f"Amux AI authentication failed ({response.status_code}): {detail}"
            )
    finally:
        response.close()


def build_openai_compat_config(credentials: Mapping[str, object], **extra: str) -> dict:
    """Return a shallow copy of credentials wired to the fixed Amux AI endpoint."""
    merged = dict(credentials)
    raw_value = merged.get("api_key")
    if isinstance(raw_value, str):
        merged["api_key"] = raw_value.strip()
    merged["endpoint_url"] = BASE_URL
    merged.update(extra)
    return merged
