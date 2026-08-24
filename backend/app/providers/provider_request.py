from dataclasses import dataclass, field


@dataclass(slots=True)
class ProviderRequest:
    """
    Universal request sent to every AI provider.
    """

    prompt: str

    messages: list[dict[str, str]]

    temperature: float = 0.7

    max_tokens: int = 4096

    tools: list[str] = field(default_factory=list)

    metadata: dict = field(default_factory=dict)

    stream: bool = False