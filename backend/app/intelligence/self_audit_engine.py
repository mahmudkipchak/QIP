from backend.app.intelligence.capability_snapshot import capability_snapshot
from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.health.provider_health import provider_health_checker
from backend.app.memory.database import SessionLocal
from backend.app.models.repair_experience_model import RepairExperience


class SelfAuditEngine:

    def _failure_events(self):
        db = SessionLocal()

        try:
            records = (
                db.query(RepairExperience)
                .filter(
                    RepairExperience.successful_patch.is_(None),
                    ~RepairExperience.target_path.in_(
                        [
                            "broken.py",
                            "calculator.py",
                        ]
                    ),
                )
                .order_by(
                    RepairExperience.id.desc()
                )
                .all()
            )

            return [
                {
                    "id": record.id,
                    "error_type": record.error_type,
                    "error_message": record.error_message,
                    "target_path": record.target_path,
                    "attempts": record.attempts,
                }
                for record in records
            ]

        finally:
            db.close()

    def run(self):
        capabilities = capability_snapshot.build()

        states = provider_manager.refresh_operational_states()
        health = provider_health_checker.check_all()

        failures = self._failure_events()

        limitations = []

        if capabilities["unknown_functional"] > 0:
            limitations.append(
                f"Functional status is unknown for "
                f"{capabilities['unknown_functional']} of "
                f"{capabilities['total']} capabilities."
            )

        if any(
            item.operational == "NOT_CONFIGURED"
            for item in states
        ):
            limitations.append(
                "Some providers are not configured."
            )

        weaknesses = []

        if capabilities["unknown_functional"] > 0:
            weaknesses.append(
                f"{capabilities['unknown_functional']} of "
                f"{capabilities['total']} capabilities have "
                f"unknown functional status."
            )

        if len(provider_manager.usable_providers()) < len(states):
            weaknesses.append(
                "Not all registered providers are currently usable."
            )

        failure_types = {}

        for failure in failures:
            error_type = failure["error_type"]

            failure_types[error_type] = (
                failure_types.get(error_type, 0) + 1
            )

        return {
            "limitations": limitations,
            "weaknesses": weaknesses,
            "failures": {
                "total": len(failures),
                "types": failure_types,
            },
            "capabilities": {
                "total": capabilities["total"],
                "verified": capabilities["verified"],
                "functional": capabilities["functional"],
                "unknown_functional": capabilities["unknown_functional"],
                "unavailable": capabilities["unavailable"],
            },
            "providers": {
                "total": len(states),
                "usable": len(
                    provider_manager.usable_providers()
                ),
                "online": sum(
                    1 for item in health
                    if item.status == "ONLINE"
                ),
                "no_key": sum(
                    1 for item in health
                    if item.status == "NO_KEY"
                ),
                "ready": sum(
                    1 for item in states
                    if item.operational == "READY"
                ),
                "not_configured": sum(
                    1 for item in states
                    if item.operational == "NOT_CONFIGURED"
                ),
            },
        }


self_audit_engine = SelfAuditEngine()

