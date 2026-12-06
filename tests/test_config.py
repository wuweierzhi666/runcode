import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from runcode.config import load_config, validate_config
from runcode.cli import init_config


class ConfigurationTests(unittest.TestCase):
    def test_precedence_and_empty_override(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            user = base / "user.env"
            project = base / ".env"
            user.write_text("MODEL_ID=user-model\nANTHROPIC_API_KEY=user-key\nANTHROPIC_BASE_URL=https://example.test\n", encoding="utf-8")
            project.write_text("MODEL_ID=project-model\nANTHROPIC_BASE_URL=\n", encoding="utf-8")
            with patch("runcode.config.config_path", return_value=user), patch("runcode.config.Path.cwd", return_value=base), patch.dict(os.environ, {"ANTHROPIC_API_KEY": "process-key"}, clear=True):
                load_config()
                self.assertEqual(os.environ["MODEL_ID"], "project-model")
                self.assertEqual(os.environ["ANTHROPIC_API_KEY"], "process-key")
                self.assertEqual(os.environ["ANTHROPIC_BASE_URL"], "")
                validate_config()

    def test_missing_configuration_has_setup_hint(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(SystemExit, "runcode init"):
                validate_config()

    def test_init_saves_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "user" / ".env"
            with patch("runcode.cli.config_path", return_value=path), patch("runcode.cli.getpass.getpass", return_value="test-key"), patch("builtins.input", side_effect=["1", "test-model", "y"]), patch("builtins.print"):
                init_config()
            with patch("runcode.config.config_path", return_value=path), patch("runcode.config.Path.cwd", return_value=Path(directory)), patch.dict(os.environ, {}, clear=True):
                load_config()
                self.assertEqual(os.environ["ANTHROPIC_API_KEY"], "test-key")
                self.assertEqual(os.environ["MODEL_ID"], "test-model")

    def test_init_does_not_overwrite_without_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text("original", encoding="utf-8")
            with patch("runcode.cli.config_path", return_value=path), patch("builtins.input", return_value="n"):
                init_config()
            self.assertEqual(path.read_text(encoding="utf-8"), "original")


class InteractiveSetupTests(unittest.TestCase):
    def test_cancel_does_not_create_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            with patch("runcode.cli.config_path", return_value=path), patch("builtins.input", side_effect=["1", "model", "n"]), patch("runcode.cli.getpass.getpass", return_value="secret"), patch("builtins.print") as output:
                self.assertFalse(init_config())
            self.assertFalse(path.exists())
            self.assertNotIn("secret", str(output.call_args_list))

    def test_invalid_url_reprompts(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            with patch("runcode.cli.config_path", return_value=path), patch("builtins.input", side_effect=["9", "2", "invalid", "https://api.example.test/anthropic", "model", "y"]), patch("runcode.cli.getpass.getpass", return_value="secret"), patch("builtins.print"):
                self.assertTrue(init_config())
            from dotenv import dotenv_values
            self.assertEqual(dotenv_values(path)["ANTHROPIC_BASE_URL"], "https://api.example.test/anthropic")

    def test_first_start_runs_wizard_then_agent(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        from runcode.cli import main
        run = Mock()
        with patch("sys.argv", ["runcode"]), patch("runcode.cli.read_config", side_effect=[{}, {"MODEL_ID": "model", "ANTHROPIC_API_KEY": "secret"}]), patch("runcode.cli.sys.stdin.isatty", return_value=True), patch("runcode.cli.init_config", return_value=True) as wizard, patch.dict("sys.modules", {"runcode.code": SimpleNamespace(main=run)}), patch("builtins.print"):
            main()
        wizard.assert_called_once()
        run.assert_called_once()

    def test_noninteractive_missing_config_exits(self):
        from runcode.cli import main
        with patch("sys.argv", ["runcode"]), patch("runcode.cli.read_config", return_value={}), patch("runcode.cli.sys.stdin.isatty", return_value=False), patch("runcode.cli.init_config") as wizard:
            with self.assertRaisesRegex(SystemExit, "runcode init"):
                main()
            wizard.assert_not_called()


if __name__ == "__main__":
    unittest.main()
