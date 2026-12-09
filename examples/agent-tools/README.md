# 本机 Agent 工具接入示例（OpenCode / OpenClaw 等）

本机编码 Agent（CodeBuddy、WorkBuddy、Claude Code、Codex、Cursor、MiMo Code、OpenCode、OpenClaw、Pi Coding Agent、Hermes Agent 等）通过 `onesuite-pilot` 采集，不属于代码库接入，因此本目录给出可执行的安装与验证命令。

## 选择目标 Agent

`--agents` 必须填 `agents.d` 中的精确 id：

| 页面选项 | `--agents` 取值 |
|---|---|
| OpenCode | `opencode` |
| OpenClaw | `openclaw` |
| CodeBuddy | `codebuddy` |
| Claude Code | `claude-code` |
| Codex | `codex` |
| Cursor | `cursor` |

## 安装（macOS / Linux）

在控制台「快速接入」选择 Agent 工具，复制安装命令后执行：

```bash
# API Key 方式（推荐）
./installer.sh \
  --agents 'opencode,openclaw' \
  --cls-api-key '<ApiKey>' \
  --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' \
  --cls-topic-id '<TopicId>'

# SecretId/SecretKey 方式
./installer.sh \
  --agents 'opencode,openclaw' \
  --cls-secret-id '<SecretId>' \
  --cls-secret-key '<SecretKey>' \
  --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' \
  --cls-topic-id '<TopicId>'
```

匿名写入方式（主题需开启匿名上传）：

```bash
./installer.sh \
  --agents 'opencode,openclaw' \
  --cls-uin '<UIN>' \
  --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' \
  --cls-topic-id '<TopicId>'
```

## 验证

1. 完全重启 OpenCode / OpenClaw。
2. 新建会话，连发两条包含模型调用的消息。
3. 约 1 分钟后执行：

```bash
onesuite-pilot status
onesuite-pilot info
```

4. 在 Agent 可观测应用「调用链」中查看 `entry → agent → step → chat / tool` 的 Trace。

## 排障

- 安装成功但无数据：确认已完全重启 IDE/CLI，Claude Code 还需新开终端。
- 所有 Agent 都是 `enabled:false`：`--agents` 取值写错，按 `agents.d` 精确 id 填写。
- 匿名写入无数据：确认命令带 `--cls-uin`，且主题已开启匿名上传。

完整说明见 [`docs/integrations/onesuite-pilot.md`](../../docs/integrations/onesuite-pilot.md)。

## DeepSeek Harness（DSH 插件）

DeepSeek Harness 不走 onesuite-pilot，改用 DSH 原生插件 `tencentcloud-agentobs-sdk-dsh`。

安装：

```bash
dsh plugin --profile web add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile headless add tencentcloud-agentobs-sdk-dsh
dsh plugin --profile harness add tencentcloud-agentobs-sdk-dsh
```

配置（SecretId/SecretKey）：

```bash
export CLS_ENDPOINT='ap-guangzhou.cls.tencentcs.com'
export CLS_TOPIC_ID='<TopicId>'
export CLS_SECRET_ID='<SecretId>'
export CLS_SECRET_KEY='<SecretKey>'
export CLS_SERVICE_NAME='deepseek-harness'
```

验证：重启 DSH，确认日志出现 `[cls-dsh] loaded`。注意不要同时启用 onesuite-pilot 的 `dsh` 采集，否则会重复上报。

完整说明见 [`docs/integrations/deepseek-harness.md`](../../docs/integrations/deepseek-harness.md)。
