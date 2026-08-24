import re


class ToolPlanner:
    """
    Converts a user prompt into tool arguments.
    """

    def plan(
        self,
        tool: str,
        prompt: str,
    ) -> dict:

        prompt = prompt.strip()

        # -------------------------
        # Calculator
        # -------------------------

        if tool == "calculator":

            expression = re.sub(
                r"^(calculate|calc|math|solve)\s+",
                "",
                prompt,
                flags=re.IGNORECASE,
            )

            return {
                "expression": expression.strip(),
            }

        # -------------------------
        # Python
        # -------------------------

        if tool == "python":

            code = re.sub(
                r"^(write\s+python\s+code|write\s+python|run\s+python|execute\s+python|python)\s*",
                "",
                prompt,
                flags=re.IGNORECASE,
            )

            return {
                "code": code.strip(),
            }

        # -------------------------
        # Shell
        # -------------------------

        if tool == "shell":

            command = re.sub(
                r"^(shell|run|execute)\s+",
                "",
                prompt,
                flags=re.IGNORECASE,
            )

            return {
                "command": command.strip(),
            }

        # -------------------------
        # Git
        # -------------------------

        if tool == "git":

            command = re.sub(
                r"^git\s+",
                "",
                prompt,
                flags=re.IGNORECASE,
            )

            return {
                "command": command.strip(),
            }

        # -------------------------
        # File
        # -------------------------

        if tool == "file":

            path = re.sub(
                r"^(open|read|load)\s+",
                "",
                prompt,
                flags=re.IGNORECASE,
            )

            return {
                "path": path.strip(),
            }

        # -------------------------
        # Web
        # -------------------------

        if tool == "web":

            url = re.search(
                r"https?://\S+",
                prompt,
            )

            return {
                "url": url.group(0) if url else prompt,
            }

        # -------------------------

        return {}


tool_planner = ToolPlanner()