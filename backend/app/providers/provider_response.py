from dataclasses import dataclass


@dataclass(slots=True)
class ProviderResponse:
    """
    Universal response returned by every provider.
    """

    provider: str

    model: str

    text: str

    success: bool

    latency: float

    input_tokens: int = 0

    output_tokens: int = 0

    finish_reason: str = ""

    confidence: float = 0.0

    error: str | None = None