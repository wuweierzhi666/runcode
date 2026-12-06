"""Interactive setup and command line entry point."""
import argparse
import os
from pathlib import Path
import getpass
import sys
from urllib.parse import urlparse
from dotenv import dotenv_values, set_key
from . import __version__
from .config import config_path, read_config, missing_config


def prompt_required(label, default="", secret=False):
    while True:
        suffix = "（回车保留）" if secret and default else (f" [{default}]" if default else "")
        value = (getpass.getpass if secret else input)(f"  {label}{suffix}: ").strip()
        value = value or default
        if value:
            return value
        print("  此项不能为空，请重新输入。")


def init_config():
    path = config_path()
    existing = {}
    if path.exists():
        answer = input(f"配置已存在：{path}，是否更新？[y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            return False
        try:
            existing = dotenv_values(path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            existing = dotenv_values(path, encoding="gbk")
    print("\n  ┌──────────────────────────────────┐")
    print("  │       RunCode · 配置向导          │")
    print("  └──────────────────────────────────┘")
    print("  随时按 Ctrl+C 取消，确认前不会写入配置。\n")
    print("  1. Anthropic 官方接口\n  2. 其他 Anthropic 兼容接口")
    default = "2" if existing.get("ANTHROPIC_BASE_URL") else "1"
    while True:
        provider = input(f"  [1/3] 选择接口类型 [{default}]: ").strip() or default
        if provider in ("1", "2"):
            break
        print("  请输入 1 或 2。")
    base_url = ""
    if provider == "2":
        while True:
            base_url = prompt_required("接口地址", existing.get("ANTHROPIC_BASE_URL") or "")
            parsed = urlparse(base_url)
            if parsed.scheme in ("http", "https") and parsed.hostname and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment:
                break
            print("  请输入完整的 HTTP(S) 接口地址，不要包含凭证、查询参数或片段。")
    model = prompt_required("[2/3] 模型 ID", existing.get("MODEL_ID") or "")
    key = prompt_required("[3/3] API Key（输入隐藏）", existing.get("ANTHROPIC_API_KEY") or "", secret=True)
    print("\n  请确认配置：")
    print(f"  接口：{base_url or 'Anthropic 官方接口'}")
    print(f"  模型：{model}\n  密钥：已填写（隐藏）\n  保存到：{path}")
    if input("  保存配置？[Y/n] ").strip().lower() not in ("", "y", "yes"):
        print("  已取消，配置未保存。")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=True)
    for name, value in (("ANTHROPIC_API_KEY", key), ("MODEL_ID", model),
                        ("ANTHROPIC_BASE_URL", base_url)):
        set_key(str(path), name, value)
    print("\n  配置已保存。进入项目目录运行 runcode 即可开始。")
    if any(name in os.environ for name in ("ANTHROPIC_API_KEY", "MODEL_ID", "ANTHROPIC_BASE_URL")) or (Path.cwd() / ".env").exists():
        print("  当前环境变量或项目 .env 的同名配置优先于用户配置。")
    return True


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True, write_through=True)
    parser = argparse.ArgumentParser(description="RunCode 命令行 AI 编程助手")
    parser.add_argument("--version", action="version", version=f"runcode {__version__}")
    parser.add_argument("--verbose", action="store_true", help="显示工具输出、调试日志和 Token 用量")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("init", help="打开交互配置向导")
    subparsers.add_parser("config", help="修改用户配置")
    args = parser.parse_args()
    if args.verbose:
        os.environ["RUNCODE_VERBOSE"] = "1"
    try:
        if args.command in ("init", "config"):
            init_config()
            return
        if missing_config(read_config()):
            if not sys.stdin.isatty():
                raise SystemExit("缺少配置，请在交互终端运行 runcode init。")
            print("欢迎使用 RunCode！先完成模型配置，即可开始。")
            if not init_config():
                return
            if missing_config(read_config()):
                raise SystemExit("当前环境变量或项目 .env 覆盖了用户配置，请检查同名空值。")
    except (KeyboardInterrupt, EOFError):
        print("\n已取消配置。")
        return
    print("  RunCode 正在启动…", flush=True)
    from .code import main as run
    if sys.stdout.isatty():
        print("\033[1A\r\033[2K", end="", flush=True)
    run()
