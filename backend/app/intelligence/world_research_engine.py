from dataclasses import dataclass, field
from typing import Any
import subprocess

from backend.app.intelligence.self_model import self_model
from backend.app.tools.web_tool import web_tool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.memory.world_research_memory import world_research_memory


@dataclass
class ResearchSubject:
    name: str
    description: str = ""
    source: str = ""
    test_command: str = ""
    cost_profile: "ResearchCostProfile | None" = None
    risk_profile: "ResearchRiskProfile | None" = None


@dataclass
class ResearchEvidence:
    source: str
    claim: str
    evidence: list[str] = field(default_factory=list)
    confidence: float = 0.0
    metrics: dict[str, float] = field(default_factory=dict)


@dataclass
class ResearchComparison:
    subject: str
    qip_value: Any = None
    external_value: Any = None
    difference: str = ""


@dataclass
class ResearchCostProfile:
    latency: float = 0.0
    compute: float = 0.0
    memory: float = 0.0
    integration: float = 0.0
    risk: float = 0.0


@dataclass
class ResearchRiskProfile:
    reliability: float = 0.0
    security: float = 0.0
    dependency: float = 0.0
    failure_impact: float = 0.0


@dataclass
class ResearchMeasurement:
    metric: str
    value: float
    baseline: float | None = None


@dataclass
class ResearchDecision:
    action: str
    reason: str
    confidence: float = 0.0


@dataclass
class ResearchChange:
    changed: bool
    reason: str
    previous_decision: str | None = None
    current_decision: str | None = None
    confidence_delta: float = 0.0
    cost_delta: dict[str, float] = field(default_factory=dict)
    risk_delta: dict[str, float] = field(default_factory=dict)
    measurement_delta: dict[str, float] = field(default_factory=dict)
    significant: bool = False
    requires_re_evaluation: bool = False
    source_changed: bool = False
    test_command_changed: bool = False


@dataclass
class ResearchResult:
    subject: ResearchSubject
    evidence: list[ResearchEvidence] = field(default_factory=list)
    comparisons: list[ResearchComparison] = field(default_factory=list)
    measurements: list[ResearchMeasurement] = field(default_factory=list)
    decision: ResearchDecision | None = None
    cost_profile: ResearchCostProfile | None = None
    risk_profile: ResearchRiskProfile | None = None
    previous: Any = None
    previous_decision: str | None = None
    decision_changed: bool = False


class WorldResearchEngine:

    def build_cost_profile(
        self,
        latency: float = 0.0,
        compute: float = 0.0,
        memory: float = 0.0,
        integration: float = 0.0,
        risk: float = 0.0,
    ) -> ResearchCostProfile:

        return ResearchCostProfile(
            latency=float(latency),
            compute=float(compute),
            memory=float(memory),
            integration=float(integration),
            risk=float(risk),
        )

    def build_risk_profile(
        self,
        reliability: float = 0.0,
        security: float = 0.0,
        dependency: float = 0.0,
        failure_impact: float = 0.0,
    ) -> ResearchRiskProfile:

        return ResearchRiskProfile(
            reliability=float(reliability),
            security=float(security),
            dependency=float(dependency),
            failure_impact=float(failure_impact),
        )

    def calculate_risk_score(
        self,
        risk_profile: ResearchRiskProfile,
    ) -> float:

        return float(
            0.20 * risk_profile.reliability
            + 0.20 * risk_profile.security
            + 0.20 * risk_profile.dependency
            + 0.40 * risk_profile.failure_impact
        )

    def calculate_adoption_score(
        self,
        quality_advantage: float,
        cost_profile: ResearchCostProfile,
    ) -> float:

        cost_penalty = (
            0.20 * cost_profile.latency
            + 0.20 * cost_profile.compute
            + 0.10 * cost_profile.memory
            + 0.25 * cost_profile.integration
            + 0.25 * cost_profile.risk
        )

        return float(
            quality_advantage - cost_penalty
        )

    def detect_research_change(
        self,
        previous: ResearchResult,
        current: ResearchResult,
    ) -> ResearchChange:

        previous_decision = (
            previous.decision.action
            if previous.decision is not None
            else None
        )

        current_decision = (
            current.decision.action
            if current.decision is not None
            else None
        )

        previous_confidence = (
            previous.decision.confidence
            if previous.decision is not None
            else 0.0
        )

        current_confidence = (
            current.decision.confidence
            if current.decision is not None
            else 0.0
        )

        confidence_delta = round(
            current_confidence - previous_confidence,
            10,
        )

        previous_measurements = {
            item.metric: float(item.value)
            for item in previous.measurements
        }

        current_measurements = {
            item.metric: float(item.value)
            for item in current.measurements
        }

        measurement_delta = {}

        for metric in (
            set(previous_measurements)
            | set(current_measurements)
        ):
            previous_value = previous_measurements.get(
                metric,
                0.0,
            )

            current_value = current_measurements.get(
                metric,
                0.0,
            )

            delta = round(
                current_value - previous_value,
                10,
            )

            if delta != 0.0:
                measurement_delta[metric] = delta

        cost_delta = {}

        if (
            previous.cost_profile is not None
            or current.cost_profile is not None
        ):
            previous_cost = previous.cost_profile
            current_cost = current.cost_profile

            for metric in (
                "latency",
                "compute",
                "memory",
                "integration",
                "risk",
            ):
                previous_value = (
                    float(getattr(previous_cost, metric))
                    if previous_cost is not None
                    else 0.0
                )

                current_value = (
                    float(getattr(current_cost, metric))
                    if current_cost is not None
                    else 0.0
                )

                delta = round(
                    current_value - previous_value,
                    10,
                )

                if delta != 0.0:
                    cost_delta[metric] = delta

        risk_delta = {}

        if (
            previous.risk_profile is not None
            or current.risk_profile is not None
        ):
            previous_risk = previous.risk_profile
            current_risk = current.risk_profile

            for metric in (
                "reliability",
                "security",
                "dependency",
                "failure_impact",
            ):
                previous_value = (
                    float(getattr(previous_risk, metric))
                    if previous_risk is not None
                    else 0.0
                )

                current_value = (
                    float(getattr(current_risk, metric))
                    if current_risk is not None
                    else 0.0
                )

                delta = round(
                    current_value - previous_value,
                    10,
                )

                if delta != 0.0:
                    risk_delta[metric] = delta

        source_changed = (
            previous.subject.source
            != current.subject.source
        )

        test_command_changed = (
            previous.subject.test_command
            != current.subject.test_command
        )

        significant = (
            any(
                abs(delta) >= 0.20
                for delta in measurement_delta.values()
            )
            or any(
                abs(delta) >= 0.20
                for delta in cost_delta.values()
            )
            or any(
                abs(delta) >= 0.20
                for delta in risk_delta.values()
            )
            or abs(confidence_delta) >= 0.20
        )
        requires_re_evaluation = significant or source_changed or test_command_changed

        changed = (
            previous_decision != current_decision
            or confidence_delta != 0.0
            or bool(measurement_delta)
            or bool(cost_delta)
            or bool(risk_delta)
            or source_changed
            or test_command_changed
        )

        if source_changed:
            reason = "Research source changed."
        elif test_command_changed:
            reason = "Research test command changed."
        elif significant:
            if previous_decision != current_decision:
                reason = "Research decision changed."
            elif confidence_delta != 0.0:
                reason = "Research confidence changed."
            elif measurement_delta:
                if (
                    measurement_delta.get("comparison_difference", 0.0) <= -0.20
                ):
                    reason = "Research measurements changed; re-evaluation required."
                else:
                    reason = "Research measurements changed."
            elif cost_delta:
                reason = "Research cost changed."
            elif risk_delta:
                reason = "Research risk changed."
            else:
                reason = "Significant research change detected; re-evaluation required."
        elif previous_decision != current_decision:
            reason = "Research decision changed."
        elif confidence_delta != 0.0:
            reason = "Research confidence changed."
        elif measurement_delta:
            reason = "Research measurements changed."
        elif cost_delta:
            reason = "Research cost changed."
        elif risk_delta:
            reason = "Research risk changed."
        else:
            reason = "No meaningful research change detected."



        return ResearchChange(
            changed=changed,
            reason=reason,
            previous_decision=previous_decision,
            current_decision=current_decision,
            confidence_delta=confidence_delta,
            measurement_delta=measurement_delta,
            cost_delta=cost_delta,
            risk_delta=risk_delta,
            significant=significant,
            requires_re_evaluation=requires_re_evaluation,
            source_changed=source_changed,
            test_command_changed=test_command_changed,
        )
    def discover(self, subject: ResearchSubject) -> ResearchSubject:
        return subject

    def discover_web(
        self,
        subject: ResearchSubject,
        url: str,
    ) -> ResearchEvidence:

        context = ExecutionContext()

        result = web_tool.execute(
            context=context,
            url=url,
            method="GET",
        )

        if not result.success:
            return ResearchEvidence(
                source=url,
                claim=subject.name,
                evidence=[],
                confidence=0.0,
            )

        output = result.output or {}

        return ResearchEvidence(
            source=url,
            claim=subject.name,
            evidence=[
                output.get("text", "")
            ],
            confidence=1.0,
        )

    def understand(
        self,
        subject: ResearchSubject,
        evidence: list[ResearchEvidence] | None = None,
    ) -> list[ResearchEvidence]:

        if not evidence:
            return []

        understood = []

        for item in evidence:

            facts = []
            metrics = dict(item.metrics)

            for raw in item.evidence:

                if not raw:
                    continue

                text = str(raw).strip()

                if not text:
                    continue

                facts.append(text)

                for line in text.splitlines():
                    line = line.strip()

                    if not line:
                        continue

                    if ":" in line:
                        metric_name, raw_value = line.split(
                            ":",
                            1,
                        )
                    elif "=" in line:
                        metric_name, raw_value = line.split(
                            "=",
                            1,
                        )
                    else:
                        continue

                    metric_name = metric_name.strip()
                    raw_value = raw_value.strip()

                    if not metric_name:
                        continue

                    try:
                        metrics[metric_name] = float(raw_value)
                    except (TypeError, ValueError):
                        continue

            understood.append(
                ResearchEvidence(
                    source=item.source,
                    claim=item.claim or subject.name,
                    evidence=facts,
                    confidence=item.confidence,
                    metrics=metrics,
                )
            )

        return understood
    def compare_with_self(
        self,
        subject: ResearchSubject,
        external_value: float,
        self_value: float,
        metric: str,
    ) -> ResearchComparison:

        difference = (
            f"{metric}: external={external_value}, "
            f"qip={self_value}"
        )

        return ResearchComparison(
            subject=subject.name,
            qip_value=self_value,
            external_value=external_value,
            difference=difference,
        )

    def compare_with_self_model(
        self,
        subject: ResearchSubject,
        external_value: float,
        metric: str,
    ) -> ResearchComparison:

        model = self_model.build()

        return self.compare_with_self(
            subject=subject,
            external_value=external_value,
            self_value=float(model["confidence"]),
            metric=metric,
        )

    def compare(
        self,
        subject: ResearchSubject,
        evidence: list[ResearchEvidence],
    ) -> list[ResearchComparison]:

        comparisons = []

        model = self_model.build()
        qip_value = float(model["confidence"])

        for item in evidence:

            for metric, external_value in item.metrics.items():

                comparisons.append(
                    self.compare_with_self(
                        subject=subject,
                        external_value=float(external_value),
                        self_value=qip_value,
                        metric=metric,
                    )
                )

        return comparisons

    def test(
        self,
        subject: ResearchSubject,
        comparisons: list[ResearchComparison],
    ) -> list[ResearchMeasurement]:

        measurements = []

        for comparison in comparisons:

            measurements.append(
                self.measure_comparison(
                    comparison,
                )
            )

        if subject.test_command:

            result = subprocess.run(
                subject.test_command,
                shell=True,
                capture_output=True,
                text=True,
            )

            success = result.returncode == 0

            measurements.append(
                ResearchMeasurement(
                    metric="test_success",
                    value=1.0 if success else 0.0,
                )
            )

        return measurements

    def measure(
        self,
        measurements: list[ResearchMeasurement],
    ) -> float:

        if not measurements:
            return 0.0

        return sum(
            item.value
            for item in measurements
        ) / len(measurements)

    def measure_comparison(
        self,
        comparison: ResearchComparison,
    ) -> ResearchMeasurement:

        external = float(comparison.external_value)
        qip = float(comparison.qip_value)

        difference = external - qip

        return ResearchMeasurement(
            metric="comparison_difference",
            value=difference,
            baseline=qip,
        )

    def decide(
        self,
        subject: ResearchSubject,
        measurements: list[ResearchMeasurement],
    ) -> ResearchDecision:

        confidence = self.measure(measurements)

        if not measurements:
            return ResearchDecision(
                action="TEST_MORE",
                reason="Insufficient measurement evidence.",
                confidence=0.0,
            )

        if confidence >= 0.80:
            action = "ADOPT"
        elif confidence >= 0.60:
            action = "MONITOR"
        else:
            action = "REJECT"

        return ResearchDecision(
            action=action,
            reason="Decision based on measured evidence.",
            confidence=confidence,
        )

    def decide_comparison(
        self,
        subject: ResearchSubject,
        measurements: list[ResearchMeasurement],
        cost_profile: ResearchCostProfile | None = None,
        risk_profile: ResearchRiskProfile | None = None,
    ) -> ResearchDecision:

        if not measurements:
            return ResearchDecision(
                action="TEST_MORE",
                reason="Insufficient comparison evidence.",
                confidence=0.0,
            )

        risk_score = None

        if risk_profile is not None:
            risk_score = self.calculate_risk_score(
                risk_profile,
            )

            if risk_score >= 0.80:
                return ResearchDecision(
                    action="REJECT",
                    reason="Operational risk is too high for adoption.",
                    confidence=0.0,
                )

        test_results = [
            item
            for item in measurements
            if item.metric == "test_success"
        ]

        if test_results and any(
            item.value < 1.0
            for item in test_results
        ):
            return ResearchDecision(
                action="REJECT",
                reason="External candidate failed validation test.",
                confidence=0.0,
            )

        advantage = self.measure([
            item
            for item in measurements
            if item.metric != "test_success"
        ])

        if cost_profile is not None:
            advantage = self.calculate_adoption_score(
                quality_advantage=advantage,
                cost_profile=cost_profile,
            )

        if risk_score is not None and risk_score >= 0.60:
            action = "MONITOR"
            reason = (
                "Operational risk requires monitoring "
                "before adoption."
            )
        elif advantage <= 0:
            action = "REJECT"
            reason = "External candidate provides insufficient advantage."
        elif advantage >= 0.20:
            action = "ADOPT"
            reason = "External candidate provides sufficient measured advantage."
        else:
            action = "MONITOR"
            reason = "External advantage requires monitoring."


        return ResearchDecision(
            action=action,
            reason=reason,
            confidence=min(1.0, abs(advantage)),
        )

    def research(
        self,
        subject: ResearchSubject,
        evidence: list[ResearchEvidence] | None = None,
    ) -> ResearchResult:

        subject = self.discover(subject)

        previous = world_research_memory.latest(
            subject.name,
        )

        if evidence is None and subject.source:
            evidence = [
                self.discover_web(
                    subject,
                    subject.source,
                )
            ]

        evidence = self.understand(
            subject,
            evidence,
        )

        comparisons = self.compare(
            subject,
            evidence,
        )

        measurements = self.test(
            subject,
            comparisons,
        )

        if comparisons:
            decision = self.decide_comparison(
                subject,
                measurements,
                cost_profile=subject.cost_profile,
                risk_profile=subject.risk_profile,
            )
        else:
            decision = self.decide(
                subject,
                measurements,
            )

        previous_decision = (
            previous.decision
            if previous is not None
            else None
        )

        current_decision = (
            decision.action
            if decision is not None
            else None
        )

        decision_changed = (
            previous_decision is not None
            and current_decision != previous_decision
        )

        result = ResearchResult(
            subject=subject,
            evidence=evidence,
            comparisons=comparisons,
            measurements=measurements,
            decision=decision,
            cost_profile=subject.cost_profile,
            risk_profile=subject.risk_profile,
            previous=previous,
            previous_decision=previous_decision,
            decision_changed=decision_changed,
        )

        world_research_memory.create(
            subject=subject.name,
            source=subject.source or None,
            decision=(
                decision.action
                if decision is not None
                else None
            ),
            confidence=(
                decision.confidence
                if decision is not None
                else 0.0
            ),
            evidence=evidence,
            comparisons=comparisons,
            measurements=measurements,
            cost_profile=(
                {
                    "latency": subject.cost_profile.latency,
                    "compute": subject.cost_profile.compute,
                    "memory": subject.cost_profile.memory,
                    "integration": subject.cost_profile.integration,
                    "risk": subject.cost_profile.risk,
                }
                if subject.cost_profile is not None
                else None
            ),
            risk_profile=(
                {
                    "reliability": subject.risk_profile.reliability,
                    "security": subject.risk_profile.security,
                    "dependency": subject.risk_profile.dependency,
                    "failure_impact": subject.risk_profile.failure_impact,
                }
                if subject.risk_profile is not None
                else None
            ),
        )

        return result


world_research_engine = WorldResearchEngine()


































