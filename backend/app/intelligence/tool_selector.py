from backend.app.intelligence.execution_plan import ExecutionPlan


class ToolSelector:
    """
    Selects tools required to execute the task.
    """

    def select(self, plan: ExecutionPlan) -> ExecutionPlan:

        prompt = plan.prompt.lower()

        tools = []

        if any(word in prompt for word in [
            "calculate",
            "math",
            "equation",
            "formula",
        ]):
            tools.append("calculator")

        if any(word in prompt for word in [
            "python",
            "code",
            "script",
            "program",
        ]):
            tools.append("python")

        if any(word in prompt for word in [
            "internet",
            "website",
            "web",
            "google",
            "search",
        ]):
            tools.append("web")

        if any(word in prompt for word in [
            "git",
            "github",
            "commit",
        ]):
            tools.append("git")

        if any(word in prompt for word in [
            "terminal",
            "shell",
            "command",
            "linux",
        ]):
            tools.append("shell")

        if any(word in prompt for word in [
            "file",
            "folder",
            "directory",
            "pdf",
            "docx",
            "excel",
        ]):
            tools.append("file")

        plan.tools = tools

        return plan


tool_selector = ToolSelector()