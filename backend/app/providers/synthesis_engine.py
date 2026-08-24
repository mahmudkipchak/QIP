from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class SynthesisEngine:
    """
    Synthesis Engine V3.

    Combines multiple provider responses into one
    synthesized answer using a selected provider.
    """

    def _build_prompt(
        self,
        responses: list[ProviderResponse],
    ) -> str:

        parts = [
            "Synthesize the following AI answers into one accurate final answer.",
            "Use the useful information from all answers.",
            "Resolve contradictions when possible.",
            "Do not mention the AI providers.",
            "",
        ]

        for index, response in enumerate(
            responses,
            start=1,
        ):
            parts.append(
                f"Answer {index} ({response.provider}):"
            )
            parts.append(response.text)
            parts.append("")

        return "\n".join(parts)

    def synthesize(
        self,
        responses: list[ProviderResponse],
        synthesizer: str,
    ) -> ProviderResponse:

        if not responses:

            return ProviderResponse(
                provider=synthesizer,
                model="",
                text="",
                success=False,
                latency=0.0,
                confidence=0.0,
                error="No responses available for synthesis.",
            )

        provider = provider_manager.get(
            synthesizer,
        )

        prompt = self._build_prompt(
            responses,
        )

        request = ProviderRequest(
            prompt=prompt,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.2,
            max_tokens=4096,
            stream=False,
            metadata={
                "task": "synthesis",
            },
        )

        return provider.chat(
            request,
        )


synthesis_engine = SynthesisEngine()
