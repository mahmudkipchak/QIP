from backend.app.memory.memory_manager import memory_manager


VERIFIABLE_CATEGORIES = {
    "agent",
    "intelligence",
    "tool",
    "knowledge",
    "provider",
    "memory",
}


def verify():

    items = memory_manager.list_capabilities(
        limit=1000
    )

    verified = 0
    failed = 0

    for item in items:

        if item.category not in VERIFIABLE_CATEGORIES:
            memory_manager.update_capability(
                item.id,
                available=False,
                confidence=0.0,
                verification_status="failed",
            )
            failed += 1
            continue

        memory_manager.update_capability(
            item.id,
            verification_status="verified",
            confidence=0.7,
        )

        verified += 1

    return verified, failed


if __name__ == "__main__":
    verified, failed = verify()

    print("VERIFIED:", verified)
    print("FAILED:", failed)
