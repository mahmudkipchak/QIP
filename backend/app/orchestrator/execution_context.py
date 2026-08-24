from dataclasses import dataclass, field
from typing import Any

from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.consensus_result import ConsensusResult


@dataclass(slots=True)
class ExecutionContext:
    """
    Runtime execution context shared across
    the entire QIP orchestration pipeline.
    """

    # Planning

    plan: Any

    # Universal Request

    request: ProviderRequest | None = None

    # Providers

    provider_responses: list[ProviderResponse] = field(
        default_factory=list,
    )

    consensus: ConsensusResult | None = None

    # Prompt

    messages: list[dict[str, str]] = field(
        default_factory=list,
    )

    # Memory

    history: list[dict] = field(
        default_factory=list,
    )

    # Knowledge

    knowledge: str = ""

    # Tools

    tool_results: dict = field(
        default_factory=dict,
    )

    # Runtime

    response: str | None = None

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )