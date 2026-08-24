from abc import ABC, abstractmethod

from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class BaseProvider(ABC):
    """
    Base interface for all AI providers.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    def priority(self) -> int:
        return 100

    @property
    def is_local(self) -> bool:
        return False

    @property
    def is_free(self) -> bool:
        return False

    @property
    def supports_images(self) -> bool:
        return False

    @property
    def supports_tools(self) -> bool:
        return False

    @abstractmethod
    def chat(
        self,
        request: ProviderRequest,
    ) -> ProviderResponse:
        """
        Execute request and return ProviderResponse.
        """
        pass

    @abstractmethod
    def embedding(
        self,
        text: str,
    ) -> list[float]:
        pass

    @abstractmethod
    def available_models(
        self,
    ) -> list[str]:
        pass