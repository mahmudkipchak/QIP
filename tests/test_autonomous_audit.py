from backend.app.intelligence.autonomous_audit import (
    AutonomousAuditLog,
)


def test_audit_log_records_event(tmp_path):

    path = tmp_path / "autonomous_audit.jsonl"

    audit = AutonomousAuditLog(path)

    entry = audit.record(
        "repair_started",
        task="broken.py",
        provider="lmstudio",
        attempt=1,
    )

    assert entry["event"] == "repair_started"
    assert entry["task"] == "broken.py"
    assert entry["provider"] == "lmstudio"
    assert entry["attempt"] == 1

    assert path.exists()


def test_audit_log_is_jsonl(tmp_path):

    path = tmp_path / "autonomous_audit.jsonl"

    audit = AutonomousAuditLog(path)

    audit.record(
        "repair_started",
        task="broken.py",
    )

    audit.record(
        "repair_finished",
        status="repaired",
    )

    lines = path.read_text(
        encoding="utf-8",
    ).splitlines()

    assert len(lines) == 2

    entries = audit.read_all()

    assert len(entries) == 2
    assert entries[0]["event"] == "repair_started"
    assert entries[1]["event"] == "repair_finished"


def test_audit_log_creates_parent_directory(
    tmp_path,
):

    path = (
        tmp_path
        / "logs"
        / "autonomous"
        / "audit.jsonl"
    )

    audit = AutonomousAuditLog(path)

    audit.record(
        "test",
        value="ok",
    )

    assert path.exists()
    assert audit.read_all()[0]["value"] == "ok"
