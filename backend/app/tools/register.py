from backend.app.tools.tool_manager import tool_manager

from backend.app.tools.calculator_tool import calculator_tool
from backend.app.tools.python_tool import python_tool
from backend.app.tools.shell_tool import shell_tool
from backend.app.tools.git_tool import git_tool
from backend.app.tools.file_tool import file_tool
from backend.app.tools.web_tool import web_tool


def register_tools():

    tool_manager.clear()

    tool_manager.register(calculator_tool)
    tool_manager.register(python_tool)
    tool_manager.register(shell_tool)
    tool_manager.register(git_tool)
    tool_manager.register(file_tool)
    tool_manager.register(web_tool)