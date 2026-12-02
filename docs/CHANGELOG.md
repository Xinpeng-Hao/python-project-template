# 变更日志

## 未发布

- base 统一普通 Python 项目和服务底座，包含 gRPC、Nacos、Protobuf。模板提供 base、agent 两种预设。
- Agent 使用平级目录与共享 Harness，支持独立模型配置和子 Agent 委派。
- 两种预设均生成 `docs/architecture.md`，记录项目架构和开发文档目录职责。
- 旧 Agent 项目升级时需将 prompts、models、tools 和 state 的业务自定义迁移至新结构。

- base 增加 runtime_mode 和 include_llm、服务编排和领域算法目录、动态配置、追踪及 Worker 示例，多阶段容器构建。现有 base 项目升级需迁移 contracts 至 proto，生成命令改为 scripts/gen_proto.py。
