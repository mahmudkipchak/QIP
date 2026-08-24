import json
from dataclasses import dataclass

from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.provider_request import ProviderRequest


@dataclass
class Patch:
    path: str
    line: int
    content: str


class PatchPlanner:

    def parse(
        self,
        response: str,
    ) -> Patch:

        try:
            data = json.loads(response)

        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError(
                "Patch response is not valid JSON."
            ) from exc

        if not isinstance(data, dict):
            raise ValueError(
                "Patch response must be a JSON object."
            )

        try:
            path = data["path"]
            line = data["line"]
            content = data["content"]

        except KeyError as exc:
            raise ValueError(
                f"Patch response is missing field: {exc.args[0]}"
            ) from exc

        if not isinstance(path, str) or not path.strip():
            raise ValueError(
                "Patch path must be a non-empty string."
            )

        if (
            isinstance(line, bool)
            or not isinstance(line, int)
            or line < 1
        ):
            raise ValueError(
                "Patch line must be a positive integer."
            )

        if not isinstance(content, str):
            raise ValueError(
                "Patch content must be a string."
            )

        return Patch(
            path=path,
            line=line,
            content=content,
        )

    def _build_request(
        self,
        prompt: str,
        source_code: str,
        diagnosis: dict,
        target_path: str,
        experience_context: str = "",
    ) -> ProviderRequest:

        experience_section = ""

        if experience_context:
            experience_section = (
                "PREVIOUS REPAIR EXPERIENCE:\n"
                f"{experience_context}\n\n"
            )

        request_prompt = (
            "You are QIP's autonomous code repair planner.\n\n"

            "Your task is to repair ONE existing source file.\n\n"

            f"TARGET FILE: {target_path}\n\n"

            f"TASK:\n{prompt}\n\n"

            "DIAGNOSIS:\n"
            f"{json.dumps(diagnosis, ensure_ascii=False)}\n\n"

            "SOURCE CODE OF TARGET FILE:\n"
            f"{source_code}\n\n"

            f"{experience_section}"

            "IMPORTANT RULES:\n"
            f"1. You MUST modify only the target file: {target_path}.\n"
            f"2. The value of JSON field 'path' MUST be exactly: {target_path}.\n"
            "3. 'line' must be the 1-based line number to replace.\n"
            "4. 'content' must contain the complete replacement line.\n"
            "5. Return ONLY JSON.\n"
            "6. Do NOT return Markdown.\n"
            "7. Do NOT explain your answer.\n"
            "8. Previous repair experience is evidence only. "
            "Verify it against the current source code.\n\n"

            "Required JSON format:\n"
            '{"path": "TARGET_PATH", "line": 1, "content": "replacement line"}'
        )

        return ProviderRequest(
            prompt=request_prompt,
            messages=[
                {
                    "role": "user",
                    "content": request_prompt,
                }
            ],
            temperature=0.0,
            max_tokens=2048,
            tools=[],
            metadata={
                "task": "code_patch",
                "target_path": target_path,
            },
            stream=False,
        )

    def plan(
        self,
        provider=None,
        prompt: str = "",
        source_code: str = "",
        diagnosis: dict | None = None,
        target_path: str = "broken.py",
        experience_context: str = "",
    ) -> Patch:

        if diagnosis is None:
            diagnosis = {}

        if provider is None:

            providers = provider_manager.available()

            if not providers:
                raise RuntimeError(
                    "No AI provider is registered."
                )

            provider = providers[0]

        request = self._build_request(
            prompt=prompt,
            source_code=source_code,
            diagnosis=diagnosis,
            target_path=target_path,
            experience_context=experience_context,
        )

        response = provider.chat(
            request=request,
        )

        if not response.success:
            raise RuntimeError(
                response.error
                or "Patch provider failed."
            )

        patch = self.parse(
            response.text,
        )

        if patch.path != target_path:
            raise ValueError(
                "AI returned a patch for the wrong file: "
                f"expected '{target_path}', "
                f"got '{patch.path}'."
            )

        return patch


patch_planner = PatchPlanner()
