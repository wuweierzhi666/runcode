# RunCode

RunCode 是面向本地项目的命令行 AI 编程助手，支持文件读写、命令执行、任务管理、多 Agent 协作和上下文压缩。通过 Anthropic SDK 连接官方或兼容接口。

## 安装与启动

需要 Python 3.10+ 和 Git。推荐使用 pipx 安装到独立环境，并将命令加入用户 PATH：

```sh
python -m pip install --user pipx
python -m pipx ensurepath
```

重新打开终端，再执行：

```sh
pipx install "git+https://github.com/wuweierzhi666/runcode.git"
runcode init
```

按提示填写 API Key、模型 ID 和可选的 Anthropic 兼容接口地址。之后在任意项目目录运行：

```sh
cd your-project
runcode
```

输入 `q` 或 `exit` 退出。输入行末添加 `\` 可继续输入。

完整安装、升级、离线分发与故障排查见 [部署指南](DEPLOYMENT.md)。GitHub 安装方式需要仓库已包含本次更新。

## 主要能力

- 文件读取、写入、文本替换、文件匹配和命令执行。
- 任务追踪、依赖管理、子 Agent、团队消息与 Git worktree。
- 内置技能与项目自定义技能加载。
- 工具输出落盘、历史摘要、上下文压缩和请求重试。
- Cron 定时任务、后台执行与 Token 用量统计。
- 用户级配置与项目级配置。

MCP 当前仅包含本地模拟工具注册和调用，尚未实现真实 MCP 服务的网络连接。命令权限检查基于规则匹配，执行命令使用当前用户权限。

## 配置与数据

`runcode init` 将配置保存在 `~/.runcode/.env`（Windows：`%USERPROFILE%\.runcode\.env`）。优先级为：进程环境变量 > 当前目录 `.env` > 用户配置。

当前终端目录就是工作目录。任务、消息、会话记录等运行数据保存在当前项目。内置技能随软件包安装，当前目录 `skills/` 中的同名技能可覆盖内置技能。

## 开发

```sh
git clone https://github.com/wuweierzhi666/runcode.git
cd runcode
python -m pip install -e .
python -m runcode --help
```

核心运行逻辑位于 `runcode/code.py`，命令入口位于 `runcode/cli.py`，配置加载位于 `runcode/config.py`。`runcode/skills/` 是随包分发的内置技能，根目录 `skills/` 是项目级技能；同步维护两处同名技能时应保持内容一致。
