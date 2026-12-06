# 部署指南

## 安装一次，在任意终端使用

RunCode 在使用者电脑上运行，每位使用者配置自己的模型凭证。需要 Python 3.10+；从 GitHub 安装还需要 Git。

推荐 pipx 为 RunCode 创建独立环境，同时提供全局命令：

```sh
python -m pip install --user pipx
python -m pipx ensurepath
```

关闭并重新打开终端，然后安装：

```sh
pipx install "git+https://github.com/wuweierzhi666/runcode.git"
runcode --version
runcode init
```

首次启动 `runcode` 时会检测配置；缺少配置则自动进入交互向导，保存成功后直接进入会话。非交互终端缺少配置时给出提示并退出。

也可运行 `runcode init` 或 `runcode config` 打开向导。向导依次提供接口类型选择、兼容接口地址校验、模型 ID 输入和隐藏的密钥输入，最后展示摘要并询问是否保存。兼容接口必须支持 Anthropic Messages API。

修改已有配置时先确认是否更新，各输入项回车保留原值；官方接口选项会清空旧的兼容地址。确认保存之前按 Ctrl+C 或拒绝保存均不会修改配置。向导不发送模型请求，连接是否可用由首次对话验证。

以上 GitHub 命令要求新版本已提交并推送到仓库。发布前可在本地仓库中使用 `pipx install .` 验证。

进入要处理的项目即可启动，无需每次激活虚拟环境：

```sh
cd your-project
runcode
```

支持 Windows PowerShell、CMD 及 macOS/Linux 终端。终端均需继承更新后的 PATH。

## 配置位置与优先级

用户配置位置：

- Windows：`%USERPROFILE%\.runcode\.env`
- macOS/Linux：`~/.runcode/.env`

也可以手动复制仓库中的 `.env.example` 并填入配置。项目需要不同模型时，在启动目录创建 `.env`。

配置优先级从高到低：进程环境变量、当前目录 `.env`、用户级 `.env`。空值会覆盖低优先级配置，例如项目中 `ANTHROPIC_BASE_URL=` 表示使用官方接口。不要提交真实密钥。

| 变量 | 用途 |
| --- | --- |
| `ANTHROPIC_API_KEY` | 模型服务凭证 |
| `MODEL_ID` | 服务商提供的模型 ID，必填 |
| `ANTHROPIC_BASE_URL` | 可选，Anthropic 兼容接口地址 |
| `FALLBACK_MODEL_ID` | 可选，错误恢复使用的备用模型 |

## 升级与卸载

```sh
pipx upgrade runcode
pipx uninstall runcode
```

卸载不会删除用户配置或项目运行数据。使用用户目录配置后，升级无需重新输入密钥。

## 从源码安装

适合需要修改代码的使用者：

```sh
git clone https://github.com/wuweierzhi666/runcode.git
cd runcode
python -m pip install -e .
runcode init
```

如果使用虚拟环境安装，需激活该环境才能使用命令；需要跨终端使用时优先采用 pipx。

## 构建安装包与分发

维护者在仓库根目录构建 wheel：

```sh
python -m pip install build
python -m build
```

将 `dist/` 下的 `.whl` 文件交给使用者安装：

```sh
pipx install ./runcode-1.0.0-py3-none-any.whl
runcode init
```

wheel 已包含内置技能，无需分发完整源码。安装依赖仍需联网；模型调用也需要访问服务商接口。

隔离网络安装时，先在与目标机器相同的操作系统和 Python 版本环境中准备依赖：

```sh
python -m pip download --dest wheelhouse ./dist/runcode-1.0.0-py3-none-any.whl
```

将 wheel 和 `wheelhouse/` 一并传给使用者，再运行：

```sh
pipx install --pip-args="--no-index --find-links=./wheelhouse" ./runcode-1.0.0-py3-none-any.whl
```

## 工作目录与持久化

文件操作针对启动命令时所在目录。`.tasks/`、`.mailboxes/`、`.transcripts/`、`.task_outputs/`、`.memory/`、`.worktrees/` 和 `.scheduled_tasks.json` 均属于当前项目数据。

内置技能从安装包读取，当前目录下的 `skills/` 提供项目级扩展，同名技能优先使用项目版本。Git worktree 功能需要当前项目是 Git 仓库。

定时任务由 RunCode 进程执行；退出程序后不会继续运行。目前不提供系统服务或 Web 服务部署。

## 常见问题

**找不到 `runcode` 或 `pipx`**：执行 `python -m pipx ensurepath`，重新打开终端；仍不可用时检查用户 PATH 是否包含 pipx 报告的命令目录。

**提示缺少配置**：执行 `runcode init`，并检查当前目录 `.env` 或进程环境变量是否存在空值覆盖。

**模型接口报错**：检查模型 ID、API Key 与接口地址是否属于同一服务商，以及接口是否兼容 Anthropic Messages API。

**在其他目录找不到项目技能**：项目技能仅从当前启动目录的 `skills/` 加载；内置技能无需额外配置。

**MCP 连接真实服务失败**：当前只提供本地模拟注册实现，尚不支持连接外部 MCP 服务。
