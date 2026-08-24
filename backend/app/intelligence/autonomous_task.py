from dataclasses import dataclass


@dataclass
class AutonomousTask:
    """
    Controlled autonomous repair task.
    """

    working_directory: str
    source_code: str
    diagnosis: dict
    target_path: str
    prompt: str
    test_command: str
    max_attempts: int = 3
    experience_context: str = ""
