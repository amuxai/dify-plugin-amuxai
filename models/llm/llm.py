from collections.abc import Generator, Mapping

from dify_plugin import OAICompatLargeLanguageModel
from dify_plugin.entities.model import AIModelEntity, ModelFeature
from dify_plugin.entities.model.llm import LLMResult
from dify_plugin.entities.model.message import PromptMessage, PromptMessageTool
from dify_plugin.errors.model import CredentialsValidateFailedError

from models.common import (
    build_openai_compat_config,
    normalize_positive_int,
    validate_amux_key,
    validate_positive_int_field,
)

DEFAULT_CUSTOM_CONTEXT_SIZE = 128000
DEFAULT_CUSTOM_MAX_TOKENS = 16384


class AmuxLargeLanguageModel(OAICompatLargeLanguageModel):
    def _chat_config(self, model: str, credentials: Mapping[str, object]) -> dict:
        extra: dict[str, str] = {"mode": "chat"}
        if not credentials.get("function_calling_type"):
            schema = self.get_model_schema(model, dict(credentials))
            features = set(schema.features or []) if schema else set()
            if (
                ModelFeature.TOOL_CALL in features
                or ModelFeature.MULTI_TOOL_CALL in features
            ):
                extra["function_calling_type"] = "tool_call"
        config = build_openai_compat_config(credentials, **extra)
        return config

    def _invoke(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        model_parameters: dict,
        tools: list[PromptMessageTool] | None = None,
        stop: list[str] | None = None,
        stream: bool = True,
        user: str | None = None,
    ) -> LLMResult | Generator:
        model_id = model.strip()
        config = self._chat_config(model_id, credentials)
        params = dict(model_parameters)
        if stream:
            params["stream_options"] = {"include_usage": True}
        else:
            params.pop("stream_options", None)
        return super()._invoke(
            model_id,
            config,
            prompt_messages,
            params,
            tools,
            stop,
            stream,
            user,
        )

    def validate_credentials(self, model: str, credentials: dict) -> None:
        if not model or not model.strip():
            raise CredentialsValidateFailedError("Model ID is required.")
        validate_positive_int_field(credentials, "context_size", "Context size")
        validate_positive_int_field(
            credentials,
            "max_tokens_to_sample",
            "Upper bound for max tokens",
        )
        validate_amux_key(credentials)

    def get_num_tokens(
        self,
        model: str,
        credentials: dict,
        prompt_messages: list[PromptMessage],
        tools: list[PromptMessageTool] | None = None,
    ) -> int:
        config = self._chat_config(model, credentials)
        return super().get_num_tokens(model, config, prompt_messages, tools)

    def get_customizable_model_schema(
        self, model: str, credentials: dict
    ) -> AIModelEntity:
        context_size = normalize_positive_int(
            credentials,
            "context_size",
            DEFAULT_CUSTOM_CONTEXT_SIZE,
        )
        max_tokens = normalize_positive_int(
            credentials,
            "max_tokens_to_sample",
            DEFAULT_CUSTOM_MAX_TOKENS,
        )
        config = build_openai_compat_config(
            credentials,
            mode="chat",
            context_size=str(context_size),
            max_tokens_to_sample=str(max_tokens),
        )
        return super().get_customizable_model_schema(model, config)
