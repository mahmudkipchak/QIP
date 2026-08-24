import requests

from backend.app.tools.base_tool import BaseTool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class WebTool(BaseTool):
    """
    HTTP client for QIP.
    """

    @property
    def name(self) -> str:
        return "web"

    def execute(
        self,
        context: ExecutionContext,
        url: str,
        method: str = "GET",
        headers: dict | None = None,
        params: dict | None = None,
        json: dict | None = None,
        **kwargs,
    ) -> ToolResult:

        try:

            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                json=json,
                timeout=context.timeout,
            )

            return ToolResult(
                success=response.ok,
                output={
                    "status_code": response.status_code,
                    "text": response.text,
                    "headers": dict(response.headers),
                },
            )

        except Exception as e:

            return ToolResult(
                success=False,
                error=str(e),
            )


web_tool = WebTool()