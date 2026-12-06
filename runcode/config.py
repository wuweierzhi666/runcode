"""User and project configuration loading."""
import os
from pathlib import Path
from dotenv import dotenv_values


def config_path():
    return Path.home() / ".runcode" / ".env"


def load_config():
    values = {}
    for path in (config_path(), Path.cwd() / ".env"):
        if not path.is_file():
            continue
        try:
            content = dotenv_values(path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            content = dotenv_values(path, encoding="gbk")
        values.update({key: value for key, value in content.items() if value is not None})
    for key, value in values.items():
        os.environ.setdefault(key, value)


def validate_config():
    missing = [key for key in ("MODEL_ID",) if not os.getenv(key)]
    if not (os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")):
        missing.append("ANTHROPIC_API_KEY")
    if missing:
        raise SystemExit("缺少配置：" + ", ".join(missing) + "。请先运行 runcode init。")
