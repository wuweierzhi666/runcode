"""Command line entry point without runtime side effects for setup commands."""
import argparse
import getpass
import sys
from dotenv import set_key
from . import __version__
from .config import config_path


def init_config():
    path = config_path()
    if path.exists():
        answer = input(f"配置已存在：{path}，是否更新？[y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            return
    key = getpass.getpass("API Key（输入不显示）: ").strip()
    model = input("模型 ID: ").strip()
    base_url = input("Anthropic 兼容接口地址（官方接口留空）: ").strip()
    if not key or not model:
        raise SystemExit("API Key 和模型 ID 不能为空，配置未保存。")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=True)
    for name, value in (("ANTHROPIC_API_KEY", key), ("MODEL_ID", model),
                        ("ANTHROPIC_BASE_URL", base_url)):
        set_key(str(path), name, value)
    print(f"配置已保存：{path}\n进入任意项目目录，运行 runcode 即可开始。")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="RunCode 命令行 AI 编程助手")
    parser.add_argument("--version", action="version", version=f"runcode {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("init", help="配置用户级 API Key 和模型")
    args = parser.parse_args()
    if args.command == "init":
        init_config()
        return
    from .code import main as run
    run()
