from backend.app.intelligence.capability_snapshot import capability_snapshot
from backend.app.intelligence.self_audit_engine import self_audit_engine
from backend.app.memory.memory_manager import memory_manager
from backend.app.providers.health.provider_health import provider_health_checker


class SelfModel:

    def _confidence_signal(self, confidence: float) -> str:
        if confidence >= 0.80:
            return "HIGH"

        if confidence >= 0.60:
            return "MEDIUM"

        return "LOW"

    def _decision_policy(self, confidence: float) -> str:
        if confidence >= 0.80:
            return "normal"

        if confidence >= 0.60:
            return "verified"

        return "restricted"

    def build(self):

        audit = self_audit_engine.run()
        capabilities = capability_snapshot.build()
        health = provider_health_checker.check_all()

        confidence = float(
            memory_manager.recall(
                "self_model:confidence"
            ) or 0.0
        )

        return {
            "confidence": confidence,
            "confidence_signal": self._confidence_signal(
                confidence
            ),
            "decision_policy": self._decision_policy(
                confidence
            ),
            "confidence_updated_at": (
                memory_manager.recall(
                    "self_model:confidence_updated_at"
                )
            ),
            "capabilities": capabilities,
            "providers": audit["providers"],
            "health": [
                {
                    "provider": item.provider,
                    "status": item.status,
                    "latency": item.latency,
                    "detail": item.detail,
                    "models": item.models,
                }
                for item in health
            ],
            "failures": audit["failures"],
            "limitations": audit["limitations"],
            "weaknesses": audit["weaknesses"],
        }


self_model = SelfModel()

