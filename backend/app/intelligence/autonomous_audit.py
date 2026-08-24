import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class AutonomousAuditLog:
    """
    Append-only JSONL audit log for autonomous execution.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def record(
        self,
        event: str,
        **data: Any,
    ) -> dict[str, Any]:

        entry = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "event": event,
            **data,
        }

        with self.path.open(
            "a",
            encoding="utf-8",
        ) as handle:

            handle.write(
                json.dumps(
                    entry,
                    ensure_ascii=False,
                    default=str,
                )
                + "\n"
            )

        return entry

    def read_all(self) -> list[dict[str, Any]]:

        if not self.path.exists():
            return []

        entries = []

        with self.path.open(
            "r",
            encoding="utf-8",
        ) as handle:

            for line in handle:

                line = line.strip()

                if not line:
                    continue

                entries.append(
                    json.loads(line)
                )

        return entries


def create_audit_log(
    path: str | Path,
) -> AutonomousAuditLog:

    return AutonomousAuditLog(path)
