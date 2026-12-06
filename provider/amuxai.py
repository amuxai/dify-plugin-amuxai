from collections.abc import Mapping

from dify_plugin import ModelProvider

from models.common import validate_amux_key


class AmuxProvider(ModelProvider):
    def validate_provider_credentials(self, credentials: Mapping) -> None:
        validate_amux_key(credentials)
