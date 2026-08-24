from backend.app.orchestrator.coordinator import coordinator


class ChatService:
    """
    Main application chat service.
    """

    def chat(
        self,
        prompt: str,
        **kwargs,
    ) -> dict:

        result = coordinator.execute(
            prompt=prompt,
            **kwargs,
        )

        return result


chat_service = ChatService()