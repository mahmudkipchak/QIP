from dataclasses import dataclass, field


GAP_TYPES = {
    "missing",
    "weak",
    "outdated",
    "broken",
    "improvable",
    "opportunity",
}


@dataclass
class CapabilityGap:

    capability: str

    type: str

    severity: float = 0.0

    confidence: float = 0.0

    evidence: list = field(
        default_factory=list
    )

    impact: float = 0.0

    priority: float = 0.0

    def __post_init__(self):

        if self.type not in GAP_TYPES:
            raise ValueError(
                f"Unsupported gap type: {self.type}"
            )

        self.severity = min(
            1.0,
            max(0.0, float(self.severity)),
        )

        self.confidence = min(
            1.0,
            max(0.0, float(self.confidence)),
        )

        self.impact = min(
            1.0,
            max(0.0, float(self.impact)),
        )

        self.priority = min(
            1.0,
            max(
                0.0,
                float(
                    self.severity
                    * self.confidence
                    * self.impact
                ),
            ),
        )
