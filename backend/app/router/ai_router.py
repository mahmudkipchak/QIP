from backend.app.agents.agent_manager import agent_manager
from backend.app.providers.provider_manager import provider_manager


class AIRouter:
    """
    Main AI Router.
    """

    def route(self, prompt: str) -> dict:
        """
        Routes the request to an agent and then to an AI provider.
        """

        agent = agent_manager.select(prompt)

        if agent is None:
            return {
                "status": "error",
                "message": "No suitable agent found.",
            }

        response = provider_manager.chat(
            [
                {
                    "role": "user",
                    "content": prompt,
                }
            ]
        )

        return {
            "status": response["status"],
            "agent": agent.name,
            "provider": response.get("provider"),
            "response": response.get("response"),
        }


ai_router = AIRouter()