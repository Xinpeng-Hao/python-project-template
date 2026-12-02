# 通用 Python 项目模板

同一个模板可以创建普通 Python 项目和 Agent 项目。生成后的目录可以作为独立的 Git 仓库。

| 选项 | 适合什么项目 | 生成内容 |
| --- | --- | --- |
| `base` | 数据处理、业务脚本、命令行工具、新服务的 Python 工程起点 | 四层结构、services、CLI、可选 gRPC、Worker、直接 LLM、CI 和 Dockerfile |
| `agent` | 客服助手、内部助手、投研助手等 | 服务底座、平级 Agent、通用 Harness 和主子 Agent 委派示例 |

## 生成后的目录结构

以下使用本文的两个示例项目名，展示执行 Copier 生成命令后得到的目录结构。每个目录右侧的注释说明其职责。

### 普通项目 base

以下展示 `runtime_mode=grpc_worker`、`include_llm=true` 时的完整结构，方便查看所有可选模块。

```text
inventory-importer/                      # 普通 Python 项目根目录
├── .copier-answers.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── .gitlab-ci.yml
├── .python-version
├── AGENTS.md
├── Dockerfile
├── pyproject.toml
├── README.md
├── docs/                                # 架构设计和开发文档
│   └── architecture.md
├── proto/                               # Protobuf 源契约目录
│   └── probe.proto
├── scripts/                             # 开发辅助脚本
│   ├── gen_proto.py
│   └── check.py
├── src/                                 # Python 源码目录
│   └── inventory_importer_app/          # 应用主包
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py
│       ├── cli.py
│       ├── logging.py
│       ├── config/                      # 配置管理
│       │   ├── __init__.py
│       │   ├── settings.py
│       │   └── dynamic.py
│       ├── infra/                       # 通用技术基础设施
│       │   ├── __init__.py
│       │   ├── context.py
│       │   ├── errors.py
│       │   ├── logging.py
│       │   ├── tracing.py
│       │   └── nacos.py
│       ├── gen/                         # 存放 Protobuf 自动生成的 Python 模块
│       │   ├── __init__.py
│       │   └── README.md
│       ├── entrypoints/                 # 应用入口层，负责接收外部请求和转换协议
│       │   ├── __init__.py
│       │   ├── cli.py
│       │   ├── grpc/                    # gRPC 服务入口（runtime_mode 含 grpc）
│       │   │   ├── __init__.py
│       │   │   ├── server.py
│       │   │   ├── interceptors.py
│       │   │   └── servicers/           # gRPC 服务方法实现
│       │   │       ├── __init__.py
│       │   │       └── probe.py
│       │   └── worker/                  # 后台任务入口（runtime_mode 含 worker）
│       │       ├── __init__.py
│       │       └── runner.py
│       ├── app/                         # 应用层，编排业务用例与服务调用
│       │   ├── __init__.py
│       │   ├── services/                # 业务服务和确定性工作流
│       │   │   ├── __init__.py
│       │   │   └── example_service.py
│       │   └── prompts/                 # 固定 Prompt 与模型输出处理（include_llm=true）
│       │       ├── __init__.py
│       │       └── example_prompt.py
│       ├── domain/                      # 领域层，保存领域模型、规则与算法
│       │   ├── __init__.py
│       │   ├── models.py
│       │   ├── enums.py
│       │   ├── errors.py
│       │   └── core/                    # 独立于外部协议的核心业务逻辑与计算
│       │       ├── __init__.py
│       │       └── example_logic.py
│       └── client/                      # 外部依赖适配层，封装外部服务调用及协议转换
│           ├── __init__.py
│           ├── grpc_channel.py
│           ├── services/                # 各外部服务的调用封装
│           │   ├── __init__.py
│           │   └── example.py
│           └── llm_adapter.py
└── tests/                               # 自动化测试目录
    ├── conftest.py
    ├── fixtures/                        # 测试输入、样例数据及其他测试资源
    │   └── README.md
    ├── unit/                            # 不依赖真实外部服务的单元测试
    │   ├── test_base.py
    │   ├── test_runtime.py
    │   ├── test_worker.py
    │   └── test_llm.py
    └── integration/                     # 跨组件和协议集成测试
        ├── test_grpc.py
        ├── test_errors.py
        └── test_nacos.py
```

base 支持 `runtime_mode=cli|grpc|worker|grpc_worker`，默认 grpc，CLI 始终可用。通过 `include_llm=true` 生成固定 Prompt 和直接模型客户端。

### Agent 项目 agent

```text
support-assistant/                       # Agent 项目根目录
├── .copier-answers.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── .gitlab-ci.yml
├── .python-version
├── AGENTS.md
├── Dockerfile
├── pyproject.toml
├── README.md
├── langgraph.json
├── contracts/                           # Protobuf 契约及生成工具
│   ├── probe.proto
│   └── generate.py
├── docs/                                # 架构设计和开发文档
│   └── architecture.md
├── scripts/                             # 开发辅助脚本
│   └── check.py
├── src/                                 # Python 源码目录
│   └── support_assistant_app/           # Agent 应用主包
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py
│       ├── cli.py
│       ├── graph.py
│       ├── example.py
│       ├── logging.py
│       ├── config/                      # 应用配置管理
│       │   └── __init__.py
│       ├── infra/                       # 通用技术基础设施
│       │   ├── __init__.py
│       │   ├── context.py
│       │   ├── logging.py
│       │   └── nacos.py
│       ├── entrypoints/                 # 应用入口层，负责接入命令行与 gRPC 请求
│       │   ├── __init__.py
│       │   ├── cli.py
│       │   └── grpc/                    # gRPC 服务入口
│       │       ├── __init__.py
│       │       ├── server.py
│       │       ├── interceptors.py
│       │       └── servicers/           # gRPC 服务方法实现
│       │           ├── __init__.py
│       │           └── probe.py
│       ├── app/                         # 应用层，组织 Agent、共享能力及确定性工作流
│       │   ├── __init__.py
│       │   ├── agents/                  # 平级组织各 Agent，分别维护其业务行为
│       │   │   ├── __init__.py
│       │   │   ├── main_agent/          # 默认主 Agent，负责处理输入及委派任务
│       │   │   │   ├── __init__.py
│       │   │   │   ├── graph.py
│       │   │   │   ├── state.py
│       │   │   │   └── instructions.md
│       │   │   └── example_agent/       # 示例子 Agent，可被委派或独立执行
│       │   │       ├── __init__.py
│       │   │       ├── graph.py
│       │   │       ├── state.py
│       │   │       └── instructions.md
│       │   ├── harness/                 # 共享 Agent 运行框架
│       │   │   ├── __init__.py
│       │   │   ├── runtime.py
│       │   │   ├── dispatcher.py
│       │   │   ├── registry.py
│       │   │   ├── context_builder.py
│       │   │   ├── guards.py
│       │   │   └── state.py
│       │   ├── tools/                   # Agent 可按需注册的业务工具
│       │   │   ├── __init__.py
│       │   │   └── text.py
│       │   ├── skills/                  # Agent 技能指令及其引用资料
│       │   │   ├── __init__.py
│       │   │   └── example/             # 示例技能目录
│       │   │       └── SKILL.md
│       │   └── workflows/               # 确定性业务流程与编排
│       │       ├── __init__.py
│       │       └── normalize.py
│       ├── domain/                      # 领域层，保存独立于 Agent 框架的业务规则
│       │   └── __init__.py
│       ├── client/                      # 外部服务与模型客户端适配层
│       │   ├── __init__.py
│       │   ├── grpc_channel.py
│       │   └── llm_adapter.py
│       └── gen/                         # 存放 Protobuf 自动生成的 Python 模块
│           ├── __init__.py
│           └── README.md
└── tests/                               # 自动化测试目录
    ├── unit/                            # 单元测试
    │   └── test_base.py
    └── integration/                     # 跨组件和协议集成测试
        ├── test_grpc.py
        └── test_harness.py
```

主 Agent 名称默认 `main_agent`，通过 Copier 参数 `agent_name` 自定义。各 Agent 平铺，父子委派关系由具体 Agent 调用 `harness/dispatcher.py` 声明。

两种项目首次执行 `uv run` 或 `uv sync` 后，还会在项目根目录下生成 `.venv/`（本地 Python 虚拟环境）和 `uv.lock`（依赖锁文件）。`uv.lock` 随项目代码提交，`.venv/` 由 `.gitignore` 忽略。需要自定义运行配置时，可以将 `.env.example` 复制为本地 `.env`。

## 快速开始

### 1. 安装工具（仅首次）

先安装 Git 和 uv。已有 uv 可以跳过安装。Python 和 Copier 由 uv 自动准备。

Windows PowerShell

```powershell
winget install --id astral-sh.uv -e --version 0.13.10
```

Linux Bash

```bash
curl -LsSf https://astral.sh/uv/0.13.10/install.sh | sh
```

安装后重新打开终端，确认 `uv --version` 命令可用。 [uv 安装说明](https://docs.astral.sh/uv/getting-started/installation/)

### 2. 生成项目

进入模板目录（包含 `copier.yml`）。以下命令在 Windows 和 Linux 通用，任选一种项目类型，生成到模板的同级新目录。

#### 普通项目 base

```bash
uvx -w copier==9.11.3 python -m copier copy -r HEAD . ../inventory-importer
```

交互时选择 `Python base`，项目名输入 `inventory-importer`，按需要选择运行模式和直接 LLM 开关。

#### Agent 项目 agent

```bash
uvx -w copier==9.11.3 python -m copier copy -r HEAD . ../support-assistant
```

交互时选择 `Python agent`，项目名输入 `support-assistant`，主 Agent 名称直接回车使用默认值 `main_agent`。

`uvx` 自动准备工具环境，`-w` 指定 Copier 依赖和版本，`-r HEAD` 使用模板当前版本。每次生成前回到模板目录，并选用尚未存在的目标目录。

### 3. 运行与检查

普通项目

```bash
cd ../inventory-importer
uv run python scripts/gen_proto.py
uv run python -m inventory_importer_app 'ABC   123'
uv run python scripts/check.py
```

Agent 项目

```bash
cd ../support-assistant
uv run python contracts/generate.py
uv run python -m support_assistant_app 'hello   world'
uv run python scripts/check.py
```

首次 `uv run` 自动安装依赖、创建 `.venv` 和 `uv.lock`。示例分别输出 `ABC 123` 和 `hello world`，Agent 示例无需 API Key。`scripts/check.py` 集中执行 Protobuf 契约、Ruff 和 pytest 检查。

在生成目录启动本地 gRPC 服务（以普通项目为例）。

```bash
uv run python -m inventory_importer_app --serve
```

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

首次 `uv run` 或 `uv sync` 按 `.python-version` 选择 Python 并创建 `uv.lock`。它记录应用和开发依赖解析出的精确版本。构建工具版本范围在 `build-system` 中查看。

如果 Windows 应用控制拦截了 uv 自动安装的 Python，可以使用 Python 官方发布的 3.14.10，在项目目录运行 `uv sync --python "你的 Python 安装目录\python.exe"`。 [Python 3.14.10 下载页](https://www.python.org/downloads/release/python-31410/)

## 换成自己的项目名

生成命令最后一个参数是目标目录，交互时输入对应的项目名。项目名用小写字母开头，可以包含数字和连字符。Python 包名会把连字符换成下划线，再加上 `_app`。例如 `order-assistant` 对应 `uv run python -m order_assistant_app`。建 Git 仓库时，将首次运行生成的 `uv.lock` 和 `.copier-answers.yml` 一起提交。 [Copier 生成](https://copier.readthedocs.io/en/v9.11.3/generating/) · [uv 锁定和同步](https://docs.astral.sh/uv/concepts/projects/sync/)

## 代码应该写在哪里

生成后，在 `src/<包名>/domain/` 写业务规则，在 `src/<包名>/cli.py` 接入当前运行入口。有 HTTP、gRPC、后台消费等需求时，可以在生成项目里按实际协议增加入口。

base 和 agent 项目采用 entrypoints、app、domain、client 四层，infra 提供技术底座。base 的确定性流程放 app/services，可选直接模型调用通过 app/prompts。agent 的确定性流程放 app/workflows，模型推理与工具选择放 app/agents，公用运行能力放 app/harness。gen 为只读生成物，仅 entrypoints/grpc 和 client 可导入。

## 团队如何维护和升级

团队可以把此模板放进独立 GitLab 仓库并打版本标签。新项目生成时，用 `-r <标签>` 固定模板版本。已有项目单独升级时，在升级分支执行 `uvx -w copier==9.11.3 python -m copier update -r <标签>`，审查差异并运行测试。 [Copier 更新](https://copier.readthedocs.io/en/v9.11.3/updating/)

[架构与验收说明](docs/architecture.md) 记录复用边界、业务接入方式和模板验证。
