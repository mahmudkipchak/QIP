from dataclasses import dataclass

from backend.app.providers.provider_response import ProviderResponse


@dataclass(slots=True)
class CollectedResponses:

    responses: list[ProviderResponse]