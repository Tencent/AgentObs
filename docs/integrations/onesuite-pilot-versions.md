# Onesuite-Pilot 版本说明

> Onesuite-Pilot 版本更新记录。当前数据模型通过 `cls.schema.version` 标识（v1.0.0 起）。

## v1.2.x

| 版本 | 类型 | 说明 |
|---|---|---|
| v1.2.12 | 当前版本、新功能 | 支持 API Key 上报：安装参数 `--cls-api-key` / `-ClsApiKey`，配置文件字段 `flushers.cls.apiKey`，优先级 API Key > SecretId/SecretKey > UIN；刷新安装器即升级到该版本 |
| v1.2.11 | 新功能、修复 | 修复 DeepSeek Harness 0.2.x 采集，补齐失败尝试、重试、整轮失败、工具报错、耗时与 TTFT；Span 属性新增 `cls.schema.version=v1.0.0` |
| v1.2.10 | 新功能、优化 | 新增 OpenCode v2；优化 flush 逻辑，修复部分子节点 Span 关联不匹配 |
| v1.2.9 | 修复 | 修复 OpenClaw 的 Span 组装与会话 Hook 采集 |
| v1.2.8 | 新功能、优化 | 扩展可配置脱敏能力，支持按类型自定义规则；提升采集服务可用性 |
| v1.2.7 | 新功能、修复 | 新增 `agentAlias` 配置；Windows 安装器新增 `-UserName`、`-AutoUpdate`；自动补全 `config.json` 缺失项；修复 `--mirror` 与 macOS 状态栏启动问题 |
| v1.2.4 | 修复 | 修复安装器未指定 npm 镜像时可能异常退出 |
| v1.2.3 | 新功能、修复 | 安装器新增 `--mirror`；支持按 Agent 开关控制采集；新增 `debug.dumpClsSpans`；WorkBuddy 补错误与中间步骤消息；macOS 状态栏新增日报/周报；修复 OpenCode、MiMo Code 缺 `span_id` 与凭证校验失败静默退出 |
| v1.2.2 | 新功能、优化 | 新增 TClaude、TCodex；安装器新增 `--uin`；上报前剥离输入中的运行时上下文 |

## v1.2.0 及更早

| 版本 | 类型 | 说明 |
|---|---|---|
| v1.2.0 | 新功能 | 新增 DeepSeek Harness、Claude Code、Codex、MiMo Code、OpenClaw、Pi Coding Agent、Hermes Agent |
| v1.1.0 | 首发 | 首个版本，支持 WorkBuddy、CodeBuddy；将不同 Agent 原生数据归一化为统一 GenAI 事件结构 |

## 关键说明

- `agentAlias`：配置后 `service.name`、`gen_ai.agent.type` 等 Agent 字段统一使用该值，用于隐藏 Agent 产品标识。
- `debug.dumpClsSpans`：将上报的 Span 转储到本地，便于排查。
- 常规配置变更直接编辑配置文件并 `onesuite-pilot restart`，不要重装；重装会覆盖现有配置。

