from backend.app.core.kernel import kernel
from backend.app.tools.tool_manager import tool_manager


def test_tool_registration():
    kernel.start()

    tools = tool_manager.list()

    assert "calculator" in tools
    assert "python" in tools
    assert "shell" in tools
    assert "git" in tools
    assert "file" in tools
    assert "web" in tools


def test_tool_exists():
    kernel.start()

    assert tool_manager.exists("calculator")
    assert tool_manager.exists("python")
    assert tool_manager.exists("shell")
    assert tool_manager.exists("git")
    assert tool_manager.exists("file")
    assert tool_manager.exists("web")


def test_tool_get():
    kernel.start()

    tool = tool_manager.get("python")

    assert tool is not None
    assert tool.name == "python"