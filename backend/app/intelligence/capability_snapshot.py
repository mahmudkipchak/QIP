from backend.app.memory.memory_manager import memory_manager


class CapabilitySnapshot:

    def build(self):

        capabilities = memory_manager.list_capabilities(
            limit=1000
        )

        return {
            "total": len(capabilities),

            "available": sum(
                1 for c in capabilities
                if c.available
            ),

            "unavailable": sum(
                1 for c in capabilities
                if not c.available
            ),

            "unverified": sum(
                1 for c in capabilities
                if c.verification_status == "unverified"
            ),

            "verified": sum(
                1 for c in capabilities
                if c.verification_status == "verified"
            ),

            "functional": sum(
                1 for c in capabilities
                if c.functional_status == "functional"
            ),

            "non_functional": sum(
                1 for c in capabilities
                if c.functional_status == "non_functional"
            ),

            "unknown_functional": sum(
                1 for c in capabilities
                if c.functional_status == "unknown"
            ),

            "categories": sorted(
                set(
                    c.category
                    for c in capabilities
                )
            ),

            "weak": [
                c.name
                for c in capabilities
                if c.confidence < 0.5
            ],

            "strong": [
                c.name
                for c in capabilities
                if c.confidence >= 0.8
            ],
        }


capability_snapshot = CapabilitySnapshot()

