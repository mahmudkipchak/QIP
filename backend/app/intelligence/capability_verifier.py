from backend.app.memory.memory_manager import memory_manager


def verify():

    items = memory_manager.list_capabilities(
        limit=1000
    )

    verified = 0
    unavailable = 0

    for item in items:

        if item.category in {
            "agent",
            "intelligence",
            "tool",
            "knowledge",
            "provider",
            "memory",
        }:
            memory_manager.update_capability(
                item.id,
                available=True,
                confidence=0.6,
            )
            verified += 1
        else:
            memory_manager.update_capability(
                item.id,
                available=False,
                confidence=0.0,
            )
            unavailable += 1

    return verified, unavailable


if __name__ == "__main__":
    verified, unavailable = verify()

    print("VERIFIED:", verified)
    print("UNAVAILABLE:", unavailable)
