from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    """
    Base runtime event.
    """

    name: str

    payload: dict[str, Any] = field(
        default_factory=dict,
    )