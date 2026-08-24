from backend.app.memory.memory_manager import memory_manager

from backend.app.orchestrator.context_builder import context_builder
from backend.app.orchestrator.task import Task
from backend.app.orchestrator.execution_report import (
    ExecutionReport,
)

from backend.app.prompt.prompt_builder import prompt_builder

from backend.app.workflow.workflow_builder import workflow_builder
from backend.app.workflow.workflow_runtime import WorkflowRuntime
from backend.app.workflow.workflow_executor import workflow_executor

from backend.app.providers.multi_provider_executor import (
    multi_provider_executor,
)

from backend.app.providers.response_collector import (
    response_collector,
)

from backend.app.providers.consensus_engine import (
    consensus_engine,
)

from backend.app.providers.response_verifier import (
    response_verifier,
)

from backend.app.providers.performance.performance_recorder import (
    performance_recorder,
)

from backend.app.intelligence.execution_reflection_service import (
    execution_reflection_service,
)


class Executor:
    """
    QIP Multi Provider Executor.

    Execution pipeline:

        Context
            ↓
        Workflow
            ↓
        Tools
            ↓
        Prompt
            ↓
        Provider Execution
            ↓
        Response Collector
            ↓
        Consensus Engine
            ↓
        Response Verifier
            ↓
        Performance Recorder
            ↓
        Memory
    """

    CONVERSATION_ID = "default"

    def execute(
        self,
        task: Task,
    ) -> ExecutionReport:

        plan = task.plan

        # -------------------------
        # Context
        # -------------------------

        context = context_builder.build(
            task,
        )

        # -------------------------
        # Workflow
        # -------------------------

        workflow = workflow_builder.build(
            plan,
        )

        runtime = WorkflowRuntime(
            workflow,
        )

        context = workflow_executor.execute(
            runtime,
            context,
        )


        # -------------------------
        # Prompt
        # -------------------------

        context.messages = (
            prompt_builder.build(
                context,
            )
        )

        plan.request.messages = (
            context.messages
        )

        # -------------------------
        # Provider execution
        # -------------------------

        provider_responses = (
            multi_provider_executor.execute(
                providers=plan.providers,
                request=plan.request,
            )
        )

        # -------------------------
        # Response collection
        # -------------------------

        provider_responses = (
            response_collector.collect(
                provider_responses,
            )
        )

        context.provider_responses = (
            provider_responses
        )

        # -------------------------
        # Consensus
        # -------------------------

        consensus = (
            consensus_engine.build(
                provider_responses,
            )
        )

        # -------------------------
        # Verification
        # -------------------------

        consensus = (
            response_verifier.verify(
                consensus,
            )
        )

        # -------------------------
        # Performance Memory
        # -------------------------

        performance_recorder.record(
            task_type=plan.metadata.get(
                "request_type",
                "chat",
            ),
            responses=provider_responses,
            evaluations=consensus.evaluations,
        )

        # -------------------------
        # Context response
        # -------------------------

        context.consensus = consensus

        context.response = (
            consensus.answer
        )

        # -------------------------
        # Conversation memory
        # -------------------------

        if plan.use_memory:

            memory_manager.add_message(
                self.CONVERSATION_ID,
                {
                    "role": "user",
                    "content": plan.prompt,
                },
            )

            memory_manager.add_message(
                self.CONVERSATION_ID,
                {
                    "role": "assistant",
                    "content": consensus.answer,
                },
            )

        # -------------------------
        # Self-reflection
        # -------------------------

        reflection_report = ExecutionReport(
            status="success",
            provider=consensus.winner,
            response=consensus.answer,
            confidence=consensus.confidence,
            providers_used=(
                consensus.providers_used
            ),
            successful_providers=(
                consensus.successful_providers
            ),
            disagreements=(
                consensus.disagreements
            ),
            evaluations=(
                consensus.evaluations
            ),
            judge_results=(
                consensus.judge_results
            ),
            evidence=(
                consensus.evidence
            ),
            provider_responses=(
                provider_responses
            ),
            tool_results=(
                context.tool_results
            ),
        )

        reflection_memory_saved = (
            execution_reflection_service.process(
                reflection_report
            )
        )

        # -------------------------
        # Execution report
        # -------------------------

        return ExecutionReport(
            status="success",
            provider=consensus.winner,
            response=consensus.answer,
            confidence=consensus.confidence,
            providers_used=(
                consensus.providers_used
            ),
            successful_providers=(
                consensus.successful_providers
            ),
            disagreements=(
                consensus.disagreements
            ),
            evaluations=(
                consensus.evaluations
            ),
            judge_results=(
                consensus.judge_results
            ),
            evidence=(
                consensus.evidence
            ),
            provider_responses=(
                provider_responses
            ),
            tool_results=(
                context.tool_results
            ),
            metadata={
                "reflection_memory_saved": (
                    reflection_memory_saved
                ),
            },
        )
executor = Executor()




