# Agent 工具接入（onesuite-pilot）

> 说明如何用 onesuite-pilot 把本机编码 Agent（CodeBuddy、WorkBuddy、Claude Code、OpenCode 等）的会话、模型调用和工具调用上报到 CLS。

## 核心结论

1. onesuite-pilot 是用户级常驻采集器：安装时向各 Agent 注入 Hook 或插件，Agent 运行时写本地 JSONL，采集器读取后组装成 `entry → agent → step → chat / tool` 的 Trace 上报到 CLS。
2. `--agents` 必须写 `agents.d` 中的 id，**填错不报错，但所有 Agent 都不会启用**。
3. 安装完成后必须**完全重启 IDE / CLI**（Claude Code 还要新开终端），新建会话连发两条消息，约 1 分钟后执行 `onesuite-pilot status` 确认「上报正常」。
4. 鉴权支持 SecretId/SecretKey 和匿名写入（UIN）。
5. DeepSeek Harness 不走 onesuite-pilot，改用 DSH 插件。

## 1. 支持的 Agent

页面开放的 Agent 工具与 `--agents` 取值：

| 页面选项 | `--agents` 取值 |
|---|---|
| CodeBuddy | `codebuddy` |
| WorkBuddy | `workbuddy` |
| Claude Code | `claude-code` |
| Codex | `codex` |
| Cursor | `cursor` |
| MiMo Code | `mimo-code` |
| Pi Coding Agent | `pi-coding-agent` |
| OpenCode | `opencode` |
| OpenClaw | `openclaw` |
| Hermes Agent | `hermes` |

## 2. 安装

1. 在控制台「快速接入」选择 Agent 工具，生成安装命令。
2. macOS/Linux 执行 `installer.sh`，Windows 执行 `installer.ps1`。
3. 通过参数或环境变量传入凭证：

```bash
# SecretId/SecretKey
--cls-secret-id '<SecretId>' --cls-secret-key '<SecretKey>' --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' --cls-topic-id '<TopicId>'

# 匿名写入（主题需开启匿名上传）
--cls-uin '<UIN>' --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' --cls-topic-id '<TopicId>'
```

4. 完全重启 IDE / CLI，新建会话发两条消息，约 1 分钟后执行 `onesuite-pilot status`。

## 3. 常用命令

```bash
onesuite-pilot status    # 查看采集状态
onesuite-pilot info      # 查看版本与生效配置
onesuite-pilot doctor    # 诊断异常
```

## 4. 验证

1. 触发一次包含模型调用和工具调用的会话。
2. 在控制台「调用链」查看最新 Trace，应包含 ENTRY、AGENT、STEP、CHAT、TOOL。

## 5. 常见问题

| # | 现象 | 原因 | 处理 |
|---|---|---|---|
| 1 | 安装成功但没数据 | 未重启 IDE/CLI | 完全退出重启，新建会话发消息 |
| 2 | 所有 Agent 为 `enabled:false` | `--agents` 取值与 id 不一致 | 按精确 id 填写 |
| 3 | 匿名写入安装成功但无数据 | 命令缺 UIN，或主题未开启匿名上传 | 补 UIN；开启匿名上传 |
| 4 | Trace 耗时偏短、token 只算第一轮 | 采集器旧版本跨批次拆分 | 升级到新版本 |

## 6. 权限

写入目标主题需要 `cls:pushLog`。建议使用只授权该主题的 CAM 子账号密钥。详见 [`../getting-started/auth-and-access.md`](../getting-started/auth-and-access.md)。
