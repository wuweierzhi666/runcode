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
            with patch("runcode.cli.config_path", return_value=path), patch("runcode.cli.getpass.getpass", return_value="test-key"), patch("builtins.input", side_effect=["test-model", ""]), patch("builtins.print"):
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


if __name__ == "__main__":
    unittest.main()
