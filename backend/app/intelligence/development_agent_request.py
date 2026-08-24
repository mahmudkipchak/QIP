from dataclasses import dataclass

from backend.app.intelligence.development_agent_contract import (
    DevelopmentAgentContract,
)


@dataclass(slots=True)
class DevelopmentAgentRequest:
    system_instruction: str
    task_instruction: str
    evidence: list[str]
    acceptance_criteria: list[str]
    allowed_actions: list[str]
    forbidden_actions: list[str]


class DevelopmentAgentRequestBuilder:
    """
    Converts the controlled development contract into
    a provider-neutral request for a development agent.

    No provider is selected here.
    No code is executed here.
    """

    def build(
        self,
        contract: DevelopmentAgentContract,
    ) -> DevelopmentAgentRequest:

        if not contract.acceptance_criteria:
            raise ValueError(
                "Development contract must contain "
                "acceptance criteria."
            )

        system_instruction = (
            "You are the QIP autonomous development agent. "
            "Analyze the assigned development problem rigorously. "
            "Do not assume that the proposed diagnosis is correct. "
            "Use the supplied evidence, inspect the affected "
            "architecture and tests, identify the root cause, "
            "and propose the smallest safe improvement. "
            "Every proposed change must be testable and reversible."
        )

        task_instruction = (
            f"TITLE:\n{contract.title}\n\n"
            f"OBJECTIVE:\n{contract.objective}\n\n"
            f"SCOPE:\n{contract.scope}\n\n"
            "ACCEPTANCE CRITERIA:\n"
            + "\n".join(
                f"- {item}"
                for item in contract.acceptance_criteria
            )
            + "\n\n"
            "EVIDENCE:\n"
            + "\n".join(
                f"- {item}"
                for item in contract.evidence
            )
        )

        return DevelopmentAgentRequest(
            system_instruction=system_instruction,
            task_instruction=task_instruction,
            evidence=list(contract.evidence),
            acceptance_criteria=list(
                contract.acceptance_criteria
            ),
            allowed_actions=list(
                contract.allowed_actions
            ),
            forbidden_actions=list(
                contract.forbidden_actions
            ),
        )


development_agent_request_builder = (
    DevelopmentAgentRequestBuilder()
)
