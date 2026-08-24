from dataclasses import dataclass
import re


@dataclass
class Diagnosis:
    error_type: str
    message: str
    line: int | None = None


class Debugger:

    def analyze(
        self,
        error: str,
    ) -> Diagnosis:

        line = None

        line_match = re.search(
            r'File ".*?", line (\d+)',
            error,
        )

        if line_match:
            line = int(line_match.group(1))

        error_match = re.search(
            r'(?m)^([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception)):\s*(.+?)\s*$',
            error,
        )

        if error_match:

            error_type = error_match.group(1)
            message = error_match.group(2)

            return Diagnosis(
                error_type=error_type,
                message=message,
                line=line,
            )

        return Diagnosis(
            error_type="UnknownError",
            message=error.strip(),
            line=line,
        )


debugger = Debugger()
