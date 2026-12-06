"""User and project configuration loading."""
import os
from pathlib import Path
from dotenv import dotenv_values


def config_path():
    return Path.home() / ".runcode" / ".env"


def read_config():
    values = {}
    for path in (config_path(), Path.cwd() / ".env"):
        if not path.is_file():
            continue
        try:
            content = dotenv_values(path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            content = dotenv_values(path, encoding="gbk")
        values.update({key: value for key, value in content.items() if value is not None})
    return {**values, **os.environ}


def load_config():
    for key, value in read_config().items():
        os.environ.setdefault(key, value)


def missing_config(values):
    missing = [key for key in ("MODEL_ID",) if not values.get(key)]
    if not (values.get("ANTHROPIC_API_KEY") or
            (values.get("ANTHROPIC_AUTH_TOKEN") and not values.get("ANTHROPIC_BASE_URL"))):
        missing.append("ANTHROPIC_API_KEY")
    return missing


def validate_config():
    missing = missing_config(os.environ)
    if missing:
        raise SystemExit("缺少配置：" + ", ".join(missing) + "。请先运行 runcode init。")
