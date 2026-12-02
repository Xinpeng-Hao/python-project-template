# 模板架构与验收

会议讨论希望 Python 有统一工程基线，也希望 Agent 执行底层能适配不同业务。落地为 Copier 的两个生成选项，`base` 复用 Python 工程规范，`agent` 额外复用 Agent Harness。会议中的量化脚本、回测和数据接入属于 QuantHelm 实施内容，产品边界按其概要设计执行。

| 复用项 | 模板职责 | 新项目职责 |
| --- | --- | --- |
| 工程基线 | 包布局、uv、配置、日志、Ruff、pytest、GitLab CI 和构建 | 选择入口和部署环境，提交实际依赖锁 |
| Agent Harness | 运行模型、调用允许的工具、处理结果、限制总耗时及步骤 | 提供模型、提示词、工具与相应业务规则 |
| 基础设施 | 提供环境变量配置及镜像构建入口 | 按项目选择 HTTP、gRPC、Nacos、数据库、MQ 等适配 |
| 行业能力 | 用文本处理样例演示工具接入 | 编写实际工具、权限判断、评估数据和业务测试 |

## 接入方法

普通项目先替换 `domain.py` 的示例规则，再根据需求接命令行、HTTP 或 gRPC。Agent 项目在运行入口选择模型适配器，注册工具并设置提示词。模板的示例只处理文本。项目接入写工具时，由服务入口根据认证结果建立可信调用上下文，通过 LangGraph 的 `context` 传给工具。工具使用 `ToolRuntime.context` 读取上下文并检查权限。 [LangGraph 工具上下文](https://docs.langchain.com/oss/python/langchain/tools#context)

当前选择 LangGraph 实现执行循环，沿用团队已有的图编排方式。Harness 直接接收模型对象、提示词和工具列表，同一个执行循环可以切换供应商或工具集。测试使用同一入口注入模型替身，验证调用行为。生成的 Agent 项目用 `graph.py` 装配流程，`state.py`、`prompts.py` 和 `tools.py` 管理各自的定义。根目录 `langgraph.json` 注册供 Studio 加载的图。会话和持久化由项目按业务所有权接入。 [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)

QuantHelm 可以选择 `agent` 作为可复用的开发起点，再按概要设计接入 Kratos/gRPC、Nacos、SessionService 及金融专用工具。现有 `quanthelm-python-template` 可作为该项目的 gRPC 和回测 Worker 接入参考。

## 验收

| 用例 ID | 优先级 | 前置条件 | 操作 | 预期 |
| --- | --- | --- | --- | --- |
| PYT-01 | 高 | Copier、uv 和 Python 已就绪 | 分别用不同项目名生成 `base` 和 `agent` | 两个项目的包名、运行命令、依赖和说明匹配所选类型 |
| PYT-02 | 高 | Agent 项目已生成 | 执行 pytest | 同一 Harness 可以运行文本工具和库存工具，超时及重复调用受控 |
| PYT-03 | 高 | 两个项目都已生成依赖锁 | 执行 Ruff、pytest 和 uv build | 两个项目可运行并构建为独立 Python 包 |
| PYT-04 | 高 | 回归脚本已在临时 Git 仓创建两个测试标签 | 分别对 `base` 和 `agent` 执行 `copier update` | 模板文件按版本更新，项目自己提交的业务代码保留 |
| PYT-05 | 低 | 生成项目已安装开发依赖 | 执行 pytest 的日志用例 | 异常日志在 JSON 的 `exception` 字段保留异常栈 |

模板仓库的 GitHub Actions 在 Python 3.11 和 3.14.10 上运行生成与升级回归。也可以在模板仓库运行同一个脚本。脚本在临时目录中为两种项目执行依赖同步、Ruff、pytest、命令行示例和打包，再用临时标签测试升级。正式发布标签由模板维护者在通过验收的提交上创建。

```text
python -m pip install copier==9.11.3 uv==0.13.10
python scripts/verify_template.py
```

2026 年 12 月 2 日在 Windows 上用 Python 3.14.10 验证了 `base` 3 项和 `agent` 8 项测试，两种项目的 Ruff、CLI、打包和临时标签升级均通过。LangGraph CLI 校验识别到 1 张图。Python 3.11 的 Agent 测试收集受本机应用控制限制，GitHub Actions 的实际运行结果待验证。

真实模型、容器镜像和公司 GitLab Runner 根据各项目部署环境验收。
