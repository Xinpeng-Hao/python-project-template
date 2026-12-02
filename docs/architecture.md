# 模板架构与验收

| 预设 | 项目范围 |
| --- | --- |
| base | 普通 Python 项目、确定性服务或 Worker，按 runtime_mode 选择入口，可选直接 LLM |
| agent | 多 Agent 应用，含 base 工程底座与共享 Harness |

## 分层

- entrypoints 按协议组织。集群内微服务默认仅暴露 gRPC，HTTP 如启用仅用于健康检查和指标。
- base 的 app/services 管理确定性业务编排，可选 app/prompts 管理固定 LLM 提示词。Agent 的 app/workflows 管理确定性业务编排，app/agents 管理带模型推理和工具选择的流程。Agent 平铺，父子关系通过 dispatcher 创建的委派工具声明。
- app/harness 复用执行图、注册、上下文、预算和委派。业务工具及技能位于 app/tools 和 app/skills，工具通过显式注册选择。
- domain 管理独立于框架和网络的领域规则，client 适配外部服务，infra 管理上下文、日志及 Nacos。
- base 的 proto 与 agent 的 contracts 保存源契约，gen 保存生成物。业务源码中仅 entrypoints/grpc 与 client 可导入 gen。持久化数据由具备数据所有权的服务管理。

Nacos 参考 [Python 与 Go 通信验证报告](../../Server/demo/python-go-grpc/REPORT.md)，固定 SDK 2.0.9，默认显式 public 命名空间。具体服务负责真实集群、认证、错误映射、追踪和 TLS 联调。

## 验收用例

| ID | 优先级 | 前置条件 | 操作 | 预期 |
| --- | --- | --- | --- | --- |
| PYT-01 | 高 | Copier、uv 可用 | 生成两个预设 | 目录、包名和依赖符合角色 |
| PYT-02 | 高 | Agent 已生成 | 运行 CLI 和 test_harness | 主子协作、子 Agent 独立运行、限制及取消通过 |
| PYT-03 | 高 | 已同步依赖 | 生成 stub、Ruff、pytest、uv build | 检查及构建通过 |
| PYT-04 | 高 | 临时两版本模板及业务代码 | copier update | 说明更新、业务修改保留 |
| PYT-05 | 高 | base 已生成 stub | test_grpc 和 test_nacos | Unary、服务端流、metadata、模拟注册注销与轮询通过 |

模板验证命令为 `python scripts/verify_template.py`。
