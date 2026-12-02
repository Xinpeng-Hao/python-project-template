# 通用 Python 项目模板

同一个模板可以创建普通 Python 项目和 Agent 项目。生成后的目录可以作为独立的 Git 仓库。

| 选项 | 适合什么项目 | 生成内容 |
| --- | --- | --- |
| `base` | 数据处理、业务脚本、命令行工具、新服务的 Python 工程起点 | Python 包、运行入口、配置、日志、测试、CI 和 Dockerfile |
| `agent` | 客服助手、内部助手、投研助手等 | 共用工程配置，另加 Agent 执行循环、可替换的模型和工具、本地运行示例 |

## 生成后的目录结构

以下使用本文的两个示例项目名，展示执行 Copier 生成命令后得到的目录和文件。

### 普通项目 base

```text
inventory-importer/
├── .copier-answers.yml          # 模板生成参数，供后续 Copier 更新使用
├── .dockerignore                # Docker 构建时忽略的文件
├── .env.example                 # 环境变量配置示例
├── .gitignore                   # Git 忽略规则
├── .gitlab-ci.yml               # GitLab CI 检查、测试和构建配置
├── .python-version              # 默认 Python 版本
├── AGENTS.md                    # 项目开发约定
├── Dockerfile                   # Docker 镜像构建配置
├── pyproject.toml               # 项目信息、依赖、构建和工具配置
├── README.md                    # 项目运行和开发说明
├── src/                         # 项目源代码
│   └── inventory_importer_app/  # Python 应用包
│       ├── __init__.py          # 包初始化文件
│       ├── cli.py               # 命令行入口
│       ├── config.py            # 应用配置与环境变量读取
│       ├── domain.py            # 业务规则
│       └── logging.py           # 日志配置
└── tests/                       # 测试代码
    └── test_base.py             # 业务规则和配置测试
```

### Agent 项目 agent

```text
support-assistant/
├── .copier-answers.yml          # 模板生成参数，供后续 Copier 更新使用
├── .dockerignore                # Docker 构建时忽略的文件
├── .env.example                 # 环境变量及模型配置示例
├── .gitignore                   # Git 忽略规则
├── .gitlab-ci.yml               # GitLab CI 检查、测试和构建配置
├── .python-version              # 默认 Python 版本
├── AGENTS.md                    # 项目开发约定
├── Dockerfile                   # Docker 镜像构建配置
├── langgraph.json               # LangGraph 图及 Studio 加载配置
├── pyproject.toml               # 项目信息、依赖、构建和工具配置
├── README.md                    # 项目运行、模型接入和 Studio 使用说明
├── src/                         # 项目源代码
│   └── support_assistant_app/   # Python 应用包
│       ├── __init__.py          # 包初始化文件
│       ├── cli.py               # Agent 命令行入口
│       ├── config.py            # 应用配置、模型参数和执行限制
│       ├── domain.py            # 业务规则
│       ├── example.py           # Agent 调用示例
│       ├── graph.py             # Agent 执行图、模型与工具调用循环
│       ├── logging.py           # 日志配置
│       ├── models.py            # 本地模型替身与真实模型适配
│       ├── prompts.py           # 系统提示词
│       ├── state.py             # Agent 状态定义
│       └── tools.py             # 工具定义与注册
└── tests/                       # 测试代码
    ├── integration/
    │   └── test_harness.py      # Agent 执行、工具调用、执行限制及图加载测试
    └── test_base.py             # 业务规则和配置测试
```

两种项目首次执行 `uv sync` 后，还会在项目根目录下生成 `.venv/`（本地 Python 虚拟环境）和 `uv.lock`（依赖锁文件）。`uv.lock` 随项目代码提交，`.venv/` 由 `.gitignore` 忽略。需要自定义运行配置时，可以将 `.env.example` 复制为本地 `.env`。

## 开始之前

准备 Git 和 Python。生成的项目默认用 Python 3.14.10，uv 可以自动安装该版本。先把这份模板放到本机，确认模板目录里能看到 `copier.yml`。接下来按操作系统选择一节，先安装工具，再任选一种项目生成。两个示例可以在同一个终端窗口里分别执行。

Copier 命令最后两个参数依次是**模板目录**和**生成目录**。新项目会生成在模板目录旁边。如果示例目录已经存在，请修改生成命令里的目标目录变量，选一个新目录。

## Windows PowerShell

### 安装工具

打开 PowerShell。模板放在其他位置时，修改第一行的路径。

```powershell
Set-Location -LiteralPath 'D:\work\python-project-template'
git --version
python --version

$TemplateDir = (Get-Location).Path
$ProjectsDir = Split-Path -Parent $TemplateDir
python -m venv .venv
$ToolPython = Join-Path $TemplateDir '.venv\Scripts\python.exe'
$Uv = Join-Path $TemplateDir '.venv\Scripts\uv.exe'
& $ToolPython -m pip install 'copier==9.11.3' 'uv==0.13.10'
```

如果 `python --version` 显示的是其他版本，而电脑已经安装了 Python 3.11，可以把 `python -m venv .venv` 改成 `py -3.11 -m venv .venv`。也可以用已安装的其他兼容版本来创建工具环境。

### 生成普通项目 base

```powershell
$ProjectDir = Join-Path $ProjectsDir 'inventory-importer'
& $ToolPython -m copier copy --defaults --data preset=base --data project_name=inventory-importer $TemplateDir $ProjectDir
Set-Location -LiteralPath $ProjectDir
& $Uv sync
& $Uv run --locked python -m inventory_importer_app.cli 'ABC   123'
& $Uv run --locked python -m pytest -q
```

程序应输出 `ABC 123`，随后测试应显示 `2 passed`。

### 生成 Agent 项目 agent

```powershell
$ProjectDir = Join-Path $ProjectsDir 'support-assistant'
& $ToolPython -m copier copy --defaults --data preset=agent --data project_name=support-assistant $TemplateDir $ProjectDir
Set-Location -LiteralPath $ProjectDir
& $Uv sync
& $Uv run --locked python -m support_assistant_app.cli 'hello   world'
& $Uv run --locked python -m pytest -q
```

程序应输出 `hello world`，随后测试应显示 `7 passed`。示例使用本地模型替身，无需 API Key。

### PowerShell 命令逐行说明

两组示例按相同的顺序执行。安装工具时，`$TemplateDir` 保存模板目录，`$ProjectsDir` 保存它的上一级目录。`$ToolPython` 和 `$Uv` 分别是模板工具环境中的 `python.exe` 和 `uv.exe`，开头的 `&` 让 PowerShell 执行变量指向的程序。

1. `$ProjectDir = Join-Path $ProjectsDir '项目目录名'` 拼接并保存生成目录的路径。按本文的路径示例，普通项目用 `D:\work\inventory-importer`，Agent 项目用 `D:\work\support-assistant`。
2. `& $ToolPython -m copier copy ... $TemplateDir $ProjectDir` 用工具环境的 Python 运行 Copier 的 `copy` 子命令，根据模板生成项目文件。`--data preset=base` 选择普通项目，`--data preset=agent` 额外生成 Agent 运行代码和示例。`--data project_name=...` 指定项目名，模板据此生成 Python 包名。`--defaults` 为其余问题使用模板默认值，省去交互输入。最后两个参数分别指定模板来源和文件生成位置。 [Copier 参数说明](https://copier.readthedocs.io/en/stable/configuring/#data)
3. `Set-Location -LiteralPath $ProjectDir` 把当前工作目录切换到新项目，后续 uv 命令就会读取这里的 `pyproject.toml`。`-LiteralPath` 按原样使用路径中的字符。 [PowerShell Set-Location](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/set-location)
4. `& $Uv sync` 创建或同步新项目的 `.venv`，安装项目及其依赖，包括 `dev` 组里的 pytest。首次同步会创建 `uv.lock`，记录解析出的依赖版本。 [uv 锁定和同步](https://docs.astral.sh/uv/concepts/projects/sync/)
5. `& $Uv run --locked python -m …` 用新项目环境中的 Python 运行指定模块。`--locked` 要求已有的 `uv.lock` 与项目依赖声明一致，缺失或过期都会报错。普通项目运行 `inventory_importer_app.cli`，直接整理输入中的空白。Agent 项目运行 `support_assistant_app.cli`，由本地示例模型调用文本工具完成同样的处理。输入外面的单引号让 PowerShell 把带空格的文本作为一个参数传入。 [uv 的自动锁定和同步](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)
6. `& $Uv run --locked python -m pytest -q` 用同一个项目环境启动 pytest，并根据项目配置查找和运行 `tests` 目录里的测试。`-q` 缩减输出，保留通过数量等结果摘要。 [pytest 用法](https://docs.pytest.org/en/stable/how-to/usage.html) · [pytest 入门示例](https://docs.pytest.org/en/stable/getting-started.html)

## Linux Bash

### 安装工具

打开 Bash。把第一行改成你的模板目录路径。

```bash
cd "$HOME/work/python-project-template"
git --version
python3 --version

template_dir="$PWD"
projects_dir="$(dirname "$template_dir")"
python3 -m venv .venv
tool_python="$template_dir/.venv/bin/python"
uv_bin="$template_dir/.venv/bin/uv"
"$tool_python" -m pip install 'copier==9.11.3' 'uv==0.13.10'
```

如果 `python3 --version` 显示的是其他版本，而系统已经安装了 Python 3.11，可以用 `python3.11 -m venv .venv` 创建环境。也可以用已安装的其他兼容版本来创建工具环境。

### 生成普通项目 base

```bash
project_dir="$projects_dir/inventory-importer"
"$tool_python" -m copier copy --defaults --data preset=base --data project_name=inventory-importer "$template_dir" "$project_dir"
cd "$project_dir"
"$uv_bin" sync
"$uv_bin" run --locked python -m inventory_importer_app.cli 'ABC   123'
"$uv_bin" run --locked python -m pytest -q
```

程序应输出 `ABC 123`，随后测试应显示 `2 passed`。

### 生成 Agent 项目 agent

```bash
project_dir="$projects_dir/support-assistant"
"$tool_python" -m copier copy --defaults --data preset=agent --data project_name=support-assistant "$template_dir" "$project_dir"
cd "$project_dir"
"$uv_bin" sync
"$uv_bin" run --locked python -m support_assistant_app.cli 'hello   world'
"$uv_bin" run --locked python -m pytest -q
```

程序应输出 `hello world`，随后测试应显示 `7 passed`。示例使用本地模型替身，无需 API Key。

## 软件版本

项目默认使用 3.14.10，支持 3.11 至 3.14。GitLab CI 在四个小版本上运行检查。

| 软件 | 版本 | 记录位置 |
| --- | --- | --- |
| Python | 默认 `3.14.10`，支持 `>=3.11,<3.15` | `.python-version` 设默认值，`pyproject.toml` 设范围，Dockerfile 使用 `python:3.14.10-slim` |
| Copier | 安装示例固定 `9.11.3` | 本 README 和 `copier.yml` 中的最低版本 |
| uv | `0.13.10` | 本 README、GitLab CI 与 Dockerfile |
| Pydantic Settings | `>=2.7,<3`，使用 Pydantic v2 | `pyproject.toml` |
| LangGraph | Agent 选项固定为 `1.2.25` | `pyproject.toml` 和 `uv.lock` |
| LangChain 和 OpenAI 适配包 | `>=1,<2`，Agent 选项包含这些依赖 | `pyproject.toml` |
| Studio CLI | `>=0.4,<1`，Agent 的可选开发依赖 | `pyproject.toml` 的 `studio` 组 |
| Ruff、pytest、Hatchling | 分别为 `>=0.11,<1`、`>=8.3,<10`、`>=1.27,<2` | `pyproject.toml` 的开发依赖与构建配置 |

首次 `uv sync` 按 `.python-version` 选择 Python 并创建 `uv.lock`。它记录应用和开发依赖解析出的精确版本。构建工具版本范围在 `build-system` 中查看。

如果 Windows 应用控制拦截了 uv 自动安装的 Python，可以使用 Python 官方发布的 3.14.10，在项目目录运行 `uv sync --python "你的 Python 安装目录\python.exe"`。 [Python 3.14.10 下载页](https://www.python.org/downloads/release/python-31410/)

## 换成自己的项目名

把 `--data project_name=...` 改成自己的项目名，也把生成目录改成对应名称。项目名用小写字母开头，可以包含数字和连字符。运行命令中的 Python 包名会把连字符换成下划线，再加上 `_app`。例如 `order-assistant` 对应 `python -m order_assistant_app.cli`。首次 `uv sync` 会生成 `uv.lock`，建 Git 仓库时把它和 `.copier-answers.yml` 一起提交。 [Copier 生成](https://copier.readthedocs.io/en/v9.11.3/generating/) · [uv 锁定和同步](https://docs.astral.sh/uv/concepts/projects/sync/)

## 代码应该写在哪里

生成后，在 `src/<包名>/domain.py` 写业务规则，在 `src/<包名>/cli.py` 接入当前运行入口。有 HTTP、gRPC、后台消费等需求时，可以在生成项目里按实际协议增加入口。

Agent 项目的工具、提示词、状态和执行流程分别在 `src/<包名>/tools.py`、`prompts.py`、`state.py` 和 `graph.py`。项目根目录的 `langgraph.json` 指定 Studio 加载哪张图。生成的项目也带有自己的 README，说明如何运行 Studio 和配置真实模型。

## 团队如何维护和升级

团队可以把此模板放进独立 GitLab 仓库并打版本标签。新项目生成时，用 `--vcs-ref <标签>` 固定模板版本。已有项目单独升级时，在升级分支执行 `copier update --vcs-ref <标签>`，审查差异并运行测试。 [Copier 更新](https://copier.readthedocs.io/en/v9.11.3/updating/)

[架构与验收说明](docs/architecture.md) 记录复用边界、业务接入方式和模板验证。
