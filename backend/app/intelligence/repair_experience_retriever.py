import json

from backend.app.memory.experience_memory import (
    experience_memory,
)


class RepairExperienceRetriever:
    """
    Retrieves previous autonomous repair experience
    relevant to the current diagnosis.
    """

    def retrieve(
        self,
        diagnosis: dict,
        limit: int = 3,
    ) -> list[dict]:

        if not diagnosis:
            return []

        error_type = str(
            diagnosis.get(
                "error_type",
                "",
            )
        ).strip()

        error_message = str(
            diagnosis.get(
                "message",
                "",
            )
        ).strip()

        if not error_type:
            return []

        records = experience_memory.find_similar(
            error_type=error_type,
            error_message=error_message,
            limit=limit,
        )

        result = []

        for record in records:

            successful_patch = None

            if record.successful_patch:

                try:
                    successful_patch = json.loads(
                        record.successful_patch
                    )
                except (
                    json.JSONDecodeError,
                    TypeError,
                ):
                    successful_patch = None

            failed_patches = []

            if record.failed_patches:

                try:
                    failed_patches = json.loads(
                        record.failed_patches
                    )
                except (
                    json.JSONDecodeError,
                    TypeError,
                ):
                    failed_patches = []

            result.append(
                {
                    "id": record.id,
                    "error_type": record.error_type,
                    "error_message": record.error_message,
                    "diagnosis": self._load_json(
                        record.diagnosis
                    ),
                    "target_path": record.target_path,
                    "attempts": record.attempts,
                    "failed_patches": failed_patches,
                    "successful_patch": successful_patch,
                    "test_output": record.test_output,
                }
            )

        return result

    def build_context(
        self,
        diagnosis: dict,
        limit: int = 3,
    ) -> str:

        experiences = self.retrieve(
            diagnosis=diagnosis,
            limit=limit,
        )

        if not experiences:
            return ""

        return json.dumps(
            experiences,
            ensure_ascii=False,
            indent=2,
        )

    @staticmethod
    def _load_json(
        value: str | None,
    ):

        if not value:
            return {}

        try:
            return json.loads(value)
        except (
            json.JSONDecodeError,
            TypeError,
        ):
            return {}


repair_experience_retriever = (
    RepairExperienceRetriever()
)
