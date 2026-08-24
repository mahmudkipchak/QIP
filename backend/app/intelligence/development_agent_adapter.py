from backend.app.intelligence.development_agent_request import (
    DevelopmentAgentRequest,
)
from backend.app.intelligence.development_agent_result import (
    DevelopmentAgentResult,
)
from backend.app.providers.multi_provider_executor import (
    multi_provider_executor,
)
from backend.app.providers.performance.performance_recorder import (
    performance_recorder,
)
from backend.app.providers.provider_request import (
    ProviderRequest,
)


class DevelopmentAgentAdapter:
    """
    Controlled adapter between the development-agent layer
    and QIP's existing multi-provider execution system.

    Analysis only:
    - sends the request to selected providers;
    - collects provider responses;
    - records provider performance;
    - does not modify source code;
    - does not apply patches;
    - does not deploy anything.
    """

    def execute(
        self,
        providers: list[str],
        request: DevelopmentAgentRequest,
    ) -> DevelopmentAgentResult:

        if not providers:
            return DevelopmentAgentResult(
                success=False,
                status="no_providers",
                error="No development providers supplied.",
            )

        if not request.task_instruction.strip():
            return DevelopmentAgentResult(
                success=False,
                status="invalid_request",
                error="Development agent request is empty.",
            )

        messages = [
            {
                "role": "system",
                "content": request.system_instruction,
            },
            {
                "role": "user",
                "content": request.task_instruction,
            },
        ]

        provider_request = ProviderRequest(
            prompt=request.task_instruction,
            messages=messages,
            temperature=0.2,
            max_tokens=4096,
            tools=[],
            metadata={
                "qip_agent": "development",
                "mode": "analysis_only",
            },
            stream=False,
        )

        responses = (
            multi_provider_executor.execute(
                providers=providers,
                request=provider_request,
            )
        )

        performance_recorder.record(
            task_type="development",
            responses=responses,
            evaluations=[],
        )

        successful = [
            response
            for response in responses
            if response.success
            and response.text.strip()
        ]

        if not successful:

            errors = [
                response.error
                for response in responses
                if response.error
            ]

            return DevelopmentAgentResult(
                success=False,
                status="all_providers_failed",
                error=(
                    "; ".join(errors)
                    if errors
                    else "All development providers failed."
                ),
            )

        combined_analysis = "\n\n".join(
            (
                f"[Provider: {response.provider}]\n"
                f"{response.text}"
            )
            for response in successful
        )

        confidence = max(
            (
                response.confidence
                for response in successful
            ),
            default=0.0,
        )

        return DevelopmentAgentResult(
            success=True,
            status="analysis_received",
            analysis=combined_analysis,
            confidence=confidence,
            evidence=[
                f"provider={response.provider}"
                for response in successful
            ],
        )


development_agent_adapter = DevelopmentAgentAdapter()
