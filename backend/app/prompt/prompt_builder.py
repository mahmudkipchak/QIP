from backend.app.intelligence.system_prompt import system_prompt


class PromptBuilder:
    """
    Builds provider messages from ExecutionContext.
    """

    def build(
        self,
        context,
    ) -> list[dict]:

        messages = [
            {
                "role": "system",
                "content": system_prompt.build(),
            }
        ]

        # -------------------------
        # Knowledge
        # -------------------------

        if context.knowledge:

            messages.append(
                {
                    "role": "system",
                    "content":
                    f"Relevant knowledge:\n\n{context.knowledge}",
                }
            )

        # -------------------------
        # Tool Results
        # -------------------------

        if context.tool_results:

            messages.append(
                {
                    "role": "system",
                    "content":
                    f"Tool Results:\n\n{context.tool_results}",
                }
            )

        # -------------------------
        # Memory
        # -------------------------

        if context.history:

            messages.extend(
                context.history,
            )

        # -------------------------
        # User
        # -------------------------

        messages.append(
            {
                "role": "user",
                "content": context.plan.prompt,
            }
        )

        context.messages = messages

        return messages


prompt_builder = PromptBuilder()