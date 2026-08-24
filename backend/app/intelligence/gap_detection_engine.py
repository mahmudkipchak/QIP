from backend.app.intelligence.capability_gap import CapabilityGap
from backend.app.memory.capability_memory import capability_memory


class GapDetectionEngine:

    def _gap(
        self,
        capability: str,
        gap_type: str,
        severity: float,
        confidence: float,
        impact: float,
        evidence: list,
    ) -> CapabilityGap:

        return CapabilityGap(
            capability=capability,
            type=gap_type,
            severity=severity,
            confidence=confidence,
            impact=impact,
            evidence=evidence,
        )

    def detect_capability(
        self,
        capability,
        research=None,
    ) -> list[CapabilityGap]:

        gaps = []

        research = research or []

        if not capability.available:
            gaps.append(
                self._gap(
                    capability=capability.name,
                    gap_type="missing",
                    severity=1.0,
                    confidence=1.0,
                    impact=0.8,
                    evidence=[
                        {
                            "source": "capability",
                            "capability": capability.name,
                            "status": "unavailable",
                        }
                    ],
                )
            )

            return gaps

        if capability.functional_status == "non_functional":
            gaps.append(
                self._gap(
                    capability=capability.name,
                    gap_type="broken",
                    severity=0.9,
                    confidence=1.0,
                    impact=0.9,
                    evidence=[
                        {
                            "source": "capability",
                            "capability": capability.name,
                            "status": "non_functional",
                        }
                    ],
                )
            )

            return gaps

        if (
            capability.functional_status == "functional"
            and capability.confidence < 0.5
        ):
            gaps.append(
                self._gap(
                    capability=capability.name,
                    gap_type="weak",
                    severity=0.6,
                    confidence=float(
                        max(
                            0.0,
                            min(
                                1.0,
                                capability.confidence,
                            ),
                        )
                    ),
                    impact=0.6,
                    evidence=[
                        {
                            "source": "capability",
                            "capability": capability.name,
                            "status": "functional",
                            "confidence": capability.confidence,
                        }
                    ],
                )
            )

        for item in research:

            gap_type = item.get("type")
            research_capability = item.get(
                "capability",
                capability.name,
            )

            if gap_type not in {
                "outdated",
                "improvable",
                "opportunity",
            }:
                continue

            if (
                gap_type != "opportunity"
                and research_capability != capability.name
            ):
                continue

            evidence = item.get(
                "evidence",
                {},
            )

            gaps.append(
                self._gap(
                    capability=research_capability,
                    gap_type=gap_type,
                    severity=float(
                        item.get(
                            "severity",
                            0.0,
                        )
                    ),
                    confidence=float(
                        item.get(
                            "confidence",
                            0.0,
                        )
                    ),
                    impact=float(
                        item.get(
                            "impact",
                            0.0,
                        )
                    ),
                    evidence=[
                        evidence,
                    ],
                )
            )

        return gaps
    def detect_from_research(
        self,
        capability,
        research_result,
    ) -> list[CapabilityGap]:

        gaps = []

        # Detect outdated capabilities from explicit research version evidence.
        for evidence in (
            research_result.evidence or []
        ):

            metrics = evidence.metrics or {}

            if (
                "current_version" not in metrics
                or "latest_version" not in metrics
            ):
                continue

            current_version = float(
                metrics["current_version"]
            )

            latest_version = float(
                metrics["latest_version"]
            )

            if current_version >= latest_version:
                continue

            severity = min(
                1.0,
                max(
                    0.0,
                    (
                        latest_version - current_version
                    ) / max(
                        abs(latest_version),
                        1.0,
                    ),
                ),
            )

            confidence = min(
                1.0,
                max(
                    0.0,
                    float(evidence.confidence),
                ),
            )

            impact = severity

            gaps.append(
                self._gap(
                    capability=capability.name,
                    gap_type="outdated",
                    severity=severity,
                    confidence=confidence,
                    impact=impact,
                    evidence=[
                        {
                            "source": evidence.source,
                            "type": "version",
                            "current_version": current_version,
                            "latest_version": latest_version,
                        }
                    ],
                )
            )

        # Detect new external capabilities that QIP does not have.
        for evidence in (
            research_result.evidence or []
        ):

            metrics = evidence.metrics or {}

            if (
                "external_capability" not in metrics
                or "qip_capability" not in metrics
            ):
                continue

            external_capability = float(
                metrics["external_capability"]
            )

            qip_capability = float(
                metrics["qip_capability"]
            )

            if (
                external_capability <= 0.0
                or qip_capability > 0.0
            ):
                continue

            severity = min(
                1.0,
                max(
                    0.0,
                    external_capability - qip_capability,
                ),
            )

            confidence = min(
                1.0,
                max(
                    0.0,
                    float(evidence.confidence),
                ),
            )

            impact = severity

            gaps.append(
                self._gap(
                    capability=research_result.subject.name,
                    gap_type="opportunity",
                    severity=severity,
                    confidence=confidence,
                    impact=impact,
                    evidence=[
                        {
                            "source": evidence.source,
                            "type": "external_capability",
                            "external_capability": external_capability,
                            "qip_capability": qip_capability,
                        }
                    ],
                )
            )

        comparisons = (
            research_result.comparisons
            or []
        )

        measurements = (
            research_result.measurements
            or []
        )

        measurement_by_metric = {
            item.metric: item
            for item in measurements
        }

        for comparison in comparisons:

            external_value = float(
                comparison.external_value
            )

            qip_value = float(
                comparison.qip_value
            )

            difference = (
                external_value - qip_value
            )

            if difference <= 0:
                continue

            measurement = (
                measurement_by_metric.get(
                    "comparison_difference"
                )
            )

            measured_difference = difference

            if measurement is not None:
                measured_difference = float(
                    measurement.value
                )

            if measured_difference <= 0:
                continue

            severity = min(
                1.0,
                max(
                    0.0,
                    measured_difference,
                ),
            )

            confidence = min(
                1.0,
                max(
                    0.0,
                    float(
                        research_result.evidence[0].confidence
                        if research_result.evidence
                        else 0.0
                    ),
                ),
            )

            impact = min(
                1.0,
                max(
                    0.0,
                    severity,
                ),
            )

            gaps.append(
                self._gap(
                    capability=capability.name,
                    gap_type="improvable",
                    severity=severity,
                    confidence=confidence,
                    impact=impact,
                    evidence=[
                        {
                            "source": (
                                research_result.evidence[0].source
                                if research_result.evidence
                                else "world_research"
                            ),
                            "metric": (
                                comparison.difference
                                .split(":")[0]
                            ),
                            "qip_value": qip_value,
                            "external_value": external_value,
                            "difference": measured_difference,
                        }
                    ],
                )
            )

        return gaps
    def _deduplicate_gaps(
        self,
        gaps: list[CapabilityGap],
    ) -> list[CapabilityGap]:

        unique = []
        seen = set()

        for gap in gaps:

            research_identity = []

            for evidence in gap.evidence:

                if not isinstance(evidence, dict):
                    research_identity.append(
                        ("raw", repr(evidence))
                    )
                    continue

                research_identity.append(
                    (
                        evidence.get("source"),
                        evidence.get("metric"),
                    )
                )

            key = (
                gap.capability,
                gap.type,
                tuple(research_identity),
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(gap)

        return unique

    def detect(
        self,
        capabilities=None,
        research=None,
        research_results=None,
        limit: int = 1000,
    ) -> list[CapabilityGap]:

        if capabilities is None:
            capabilities = capability_memory.list(
                limit=limit,
            )

        gaps = []

        # Backward-compatible dictionary research input.
        research = research or []

        for capability in capabilities:
            gaps.extend(
                self.detect_capability(
                    capability,
                    research=research,
                )
            )

        # Real Chapter 5 ResearchResult input.
        research_results = research_results or []

        for research_result in research_results:

            capability_name = (
                research_result.subject.name
            )

            matching_capability = next(
                (
                    capability
                    for capability in capabilities
                    if capability.name == capability_name
                ),
                None,
            )

            if matching_capability is None:
                continue

            gaps.extend(
                self.detect_from_research(
                    capability=matching_capability,
                    research_result=research_result,
                )
            )

        return self._deduplicate_gaps(gaps)

gap_detection_engine = GapDetectionEngine()









