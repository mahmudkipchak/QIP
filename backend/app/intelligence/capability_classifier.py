from backend.app.memory.memory_manager import memory_manager


CATEGORY_RULES = {
    "agents": "agent",
    "intelligence": "intelligence",
    "tools": "tool",
    "knowledge": "knowledge",
    "providers": "provider",
    "memory": "memory",
}


def classify():

    items = memory_manager.list_capabilities(
        limit=1000
    )

    updated = 0

    for item in items:

        category = CATEGORY_RULES.get(
            item.category,
            item.category,
        )

        description = item.description or ""

        if item.category == "agents":
            description = (
                "QIP agent component. "
                + description
            )

        elif item.category == "intelligence":
            description = (
                "QIP intelligence component. "
                + description
            )

        elif item.category == "tools":
            description = (
                "QIP tool component. "
                + description
            )

        elif item.category == "knowledge":
            description = (
                "QIP knowledge component. "
                + description
            )

        elif item.category == "providers":
            description = (
                "QIP provider component. "
                + description
            )

        elif item.category == "memory":
            description = (
                "QIP memory component. "
                + description
            )

        memory_manager.update_capability(
            item.id,
            category=category,
            description=description,
        )

        updated += 1

    return updated


if __name__ == "__main__":
    print("CLASSIFIED:", classify())
