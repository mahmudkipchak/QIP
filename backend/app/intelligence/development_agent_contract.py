from dataclasses import dataclass, field

from backend.app.intelligence.development_specification import (
    DevelopmentSpecification,
)


@dataclass(slots=True)
class DevelopmentAgentContract:
    title: str
    objective: str
    priority: float
    scope: str
    acceptance_criteria: list[str] = field(
        default_factory=list,
    )
    evidence: list[str] = field(
        default_factory=list,
    )
    allowed_actions: list[str] = field(
        default_factory=list,
    )
    forbidden_actions: list[str] = field(
        default_factory=list,
    )


class DevelopmentAgentContractBuilder:
    """
    Creates a controlled contract for an autonomous
    development agent.

    The contract defines:
    - what the agent must solve;
    - what evidence it has;
    - what actions are allowed;
    - what actions are forbidden.

    It does NOT execute the agent.
    """

    def build(
        self,
        specification: DevelopmentSpecification,
    ) -> DevelopmentAgentContract:

        if not specification.title.strip():
            raise ValueError(
                "Development specification title "
                "cannot be empty."
            )

        if not specification.objective.strip():
            raise ValueError(
                "Development specification objective "
                "cannot be empty."
            )

        return DevelopmentAgentContract(
            title=specification.title,
            objective=specification.objective,
            priority=specification.priority,
            scope=specification.scope,
            acceptance_criteria=list(
                specification.acceptance_criteria
            ),
            evidence=list(
                specification.evidence
            ),
            allowed_actions=[
                "inspect_source_code",
                "inspect_tests",
                "inspect_architecture",
                "analyze_dependencies",
                "propose_changes",
                "write_regression_tests",
                "prepare_patch",
                "run_allowed_tests",
            ],
            forbidden_actions=[
                "modify_files_outside_workspace",
                "execute_arbitrary_shell_commands",
                "change_security_controls",
                "disable_global_kill_switch",
                "bypass_validation",
                "bypass_budget_limits",
                "deploy_without_approval",
            ],
        )


development_agent_contract_builder = (
    DevelopmentAgentContractBuilder()
)
