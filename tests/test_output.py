"""Verify terminal output without starting runtime threads or loading credentials."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock


class OutputTests(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).resolve().parents[1] / "runcode" / "code.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in ("print_assistant_content", "agent_loop")]
        self.output = Mock()
        self.scope = {"terminal_print": self.output}
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), self.scope)

    def test_sdk_and_serialized_text_are_visible(self):
        self.scope["print_assistant_content"]([SimpleNamespace(type="text", text="你好"), {"type": "text", "text": "[Error] request failed"}, {"type": "tool_use", "name": "bash"}])
        self.assertEqual([call.args[0] for call in self.output.call_args_list], ["你好", "[Error] request failed"])

    def test_string_and_blank_content(self):
        self.scope["print_assistant_content"]("你好\n")
        self.scope["print_assistant_content"]([{"type": "text", "text": "  "}])
        self.output.assert_called_once_with("你好")

    def test_api_failure_is_printed_before_loop_returns(self):
        state = SimpleNamespace(has_attempted_reactive_compact=False)
        self.scope.update(rounds_since_todo=0, DEFAULT_MAX_TOKENS=8000,
            RecoveryState=lambda: state, assemble_tool_pool=lambda: ([], {}),
            consume_cron_queue=lambda: [], inject_background_notifications=lambda _: None,
            prepare_context=lambda _: None, update_context=lambda *args: {},
            call_llm=Mock(side_effect=RuntimeError("request failed")),
            is_prompt_too_long_error=lambda _: False)
        messages = [{"role": "user", "content": "你好"}]
        self.scope["agent_loop"](messages, {})
        self.output.assert_called_once_with("[Error] RuntimeError: request failed")


class CompactInterfaceTests(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).resolve().parents[1] / "runcode" / "code.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        names = {"ui_log", "ui_log_text", "ui_tool_output", "ui_turn_footer", "ui_duration"}
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        self.print = Mock()
        self.scope = {"VERBOSE": False, "print": self.print}
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(source), "exec"), self.scope)

    def test_debug_logs_hidden_but_permissions_visible(self):
        self.scope["ui_log"]("hook", "internal")
        self.scope["ui_log"]("token", "usage")
        self.print.assert_not_called()
        self.scope["ui_log"]("permission", "approval needed")
        self.print.assert_called_once()

    def test_success_output_hidden_but_errors_visible(self):
        self.scope["ui_tool_output"]("Directory listing")
        self.print.assert_not_called()
        self.scope["ui_tool_output"]("Error: command exited with code 1")
        self.print.assert_called_once()

    def test_verbose_keeps_debug_output(self):
        self.scope["VERBOSE"] = True
        self.scope["ui_log"]("hook", "internal")
        self.scope["ui_tool_output"]("Directory listing")
        self.assertEqual(self.print.call_count, 2)


if __name__ == "__main__":
    unittest.main()
