# 问题排查手册

> 按「现象 → 排查步骤 → 根因 → 处理」整理 Agent 可观测接入与控制台使用中的典型问题，供一线支持、研发与测试同学对照排查。

## 核心结论

1. 排查「看不到数据 / 数据不对」时，先分清问题在哪一层：**采集端没发 → 入库了但字段异常 → 入库正常但控制台查询/展示有误**。最有效的手段是直接在 Trace 主题用 SearchLog/SQL 回查原始 span。
2. 「安装成功但没数据」最常见的三种原因：匿名写入缺 UIN、`--agents` 取值写错、Agent 未重启。
3. Java SDK 缺凭证时会直接导致应用启动失败。
4. 会话 Trace 条数、首次输入/最后输出串号，根因是 LangChain SDK 0.0.2 并发挂错父节点，升级到 0.0.3 可解决。
5. Token、请求、会话等口径以 [`../data-specs/metrics.md`](../data-specs/metrics.md) 为准。

## 1. 通用排查思路

1. **确认目标**：应用绑定的 Trace 主题 ID、地域、时间窗是否正确。
2. **确认采集端**：
   - onesuite-pilot：执行 `onesuite-pilot status`，异常时 `onesuite-pilot doctor`，用 `onesuite-pilot info` 查看版本和生效配置。
   - SDK：查看 exporter 日志中的 sent / failed / dropped。
   - 短进程：确认退出前调用了 `flush()` / `shutdown()`。
3. **确认入库**：在主题检索中执行 `traceID:"<traceID>"`，或按 session/服务名过滤，再用 SQL 统计 span 数与根 span 数（`COUNT_IF("parentSpanID" = '')`）。
4. **确认展示**：入库正常但控制台异常时，抓取控制台实际发出的 SearchLog Query 与手工 SQL 结果比对。

## 2. 问题速查

| # | 现象 | 所在层 | 状态 |
|---|---|---|---|
| 1 | 安装成功但无数据 | 接入配置 | 按下方排查 |
| 2 | Java 应用启动异常 | SDK 配置 | 按下方排查 |
| 3 | 会话页数据时有时无 | 控制台/SQL 引擎 | 需在查询侧加 CAST |
| 4 | 会话 Trace 条数与详情不一致 / 串号 | SDK + 控制台口径 | 升级 SDK 到 0.0.3 |
| 5 | 成本显示 ¥0 | 控制台价格表 | 补充模型单价 |
| 6 | 最后一轮 LLM 调用被拆分 | 采集端旧版本 | 升级采集器 |
| 7 | SQL 统计 Token 为 0 | 查询写法 | 见下方 |
| 8 | 查不到 TTFT | SDK 能力/索引 | 见下方 |
| 9 | 其他环境类报错 | 环境 | 见下方 |

## 3. 问题详解

### 3.1 安装成功但无数据

排查顺序：

1. 检查安装命令是否包含 `--cls-uin` / `CLS_UIN`（匿名写入时）；确认日志主题已开启匿名上传。
2. 用 `onesuite-pilot info` 查看 上报是否为 disabled。
3. 如果填写了 `--agents`，确认取值与 `agents.d` 中的 id 一致（如 Pi 写成 `pi-coding-agent`，Claude Code 写成 `claude-code`）；不填则自动接入探测到的所有 Agent。
4. 确认已**完全重启** Agent（新建会话发消息），Claude Code 需新开终端，Codex 桌面版需信任 Hook。

### 3.2 Java 应用启动异常

接入 AgentScope Java 或 Spring AI SDK 后应用启动报 `IllegalStateException`：Java SDK 在缺少凭证时直接抛异常。配置 `CLS_API_KEY`（推荐），或 SecretId/SecretKey（建议只有目标主题写入权限的子账号），需要 JDK 17+。

### 3.3 会话页数据时有时无

同一应用、同一时间范围，会话列表刷新时有时有数据、有时为空，但写入正常。根因是 SQL 对 JSON 子字段做 `IN` 子查询时结果不确定。处理：`IN` 两侧以及子查询的 `GROUP BY/ORDER BY` 加 `CAST(... AS varchar)`。

### 3.4 会话 Trace 条数与详情不一致 / 串号

列表显示 Traces Count 与详情条数不一致，首次输入/最后输出出现其他会话内容。根因是 LangChain SDK 0.0.2 并发时子 Span 挂到其他会话的 agent 下。处理：升级到 0.0.3。建议控制台列表与详情统一按根 Span 的 `session.id` 归属。

### 3.5 成本显示 ¥0

Token 正常但成本为 ¥0。根因：控制台价格表中没有该模型。处理：在「规则设置 · 成本估算」中补充模型单价，或新增自定义模型。

### 3.6 最后一轮 LLM 调用被拆分

Trace 耗时偏短、token 只算第一轮、最后输出不是最终答复。根因：采集器旧版本在轮询批次边界拆分最后一轮调用。处理：升级 onesuite-pilot 到新版本。

### 3.7 SQL 统计 Token 为 0

`json_extract_scalar(attribute, '$.gen_ai.usage.total_tokens')` 返回 null 或 0。处理：用双引号点号语法，并用 input + output 兜底：

```sql
* | SELECT SUM(
    COALESCE(
      "attribute.gen_ai.usage.total_tokens",
      COALESCE("attribute.gen_ai.usage.input_tokens", 0) + COALESCE("attribute.gen_ai.usage.output_tokens", 0)
    )
  ) AS total_tokens
```

### 3.8 查不到 TTFT

| 现象 | 原因 | 处理 |
|---|---|---|
| 检索报 `not indexed` | 字段默认未建索引 | 用 SQL `LIKE` 统计或拉原始日志 |
| 某些 SDK 无 TTFT | 当前版本不上报 | 用 `gen_ai.chat.duration_ms` 替代 |
| Langfuse 路径无 TTFT | Langfuse 只有 `completion_start_time` | 属预期 |
| 非流式调用无 TTFT | 各 SDK 只在流式链路写入 | 改用流式 |

### 3.9 其他环境类报错

| 现象 | 原因 | 处理 |
|---|---|---|
| Eino `NewHandler` 返回 region/credentials required | 配了错误变量名 | 用 `CLS_DEFAULT_REGION`、`TENCENTCLOUD_SECRET_ID/KEY` |
| OpenAI Agents SDK 上报 0 span | 关闭了 tracing | 不要 `set_tracing_disabled(True)` |
| Spring AI 调模型 404 | base URL 带 `/v1` | 去掉 `/v1` |
| `TopicNotExist` | 地域写错 | 按主题实际地域填写 |
| 上报返回 `404` | 主题 ID 不存在、与地域不匹配，或凭证无效 | 先核对 Trace 主题 ID（不是应用 ID）与地域，再核对 API Key / 密钥 |
| Langfuse 日志出现 403 | Langfuse 自带 exporter 用占位密钥，与本产品无关 | 以日志主题回查结果为准 |
| AgentScope 1.x 插件被静默跳过 | 缺 `tqdm`；与 `mcp>=2` 不兼容 | 补装 `tqdm`，使用 `mcp<2` |

## 4. 产品与接入 FAQ

### 4.1 与 Langfuse / OpenTelemetry 的关系

已使用 Langfuse SDK 埋点时，可将 OpenTelemetry Trace 直传到 Agent 可观测，无需部署 Langfuse Server，也不发送到 Langfuse Cloud。Langfuse SDK 接入保留自身字段语义，字段以 `data-specs/langfuse-field-spec.md` 为准；官方接入方式与自行埋点以 `data-specs/trace-span-spec.md` 为准。

### 4.2 接入前需要满足哪些前提

常见前提（以所选接入文档为准）：

- 已开通平台并创建应用，取得 Trace 主题 ID。
- 已准备具备目标主题写入权限的凭证（CAM 子账号、角色或临时密钥）。
- 已获取应用所在地域的接入点；内网域名仅在内网环境可用。

### 4.3 应用、日志主题与 Endpoint 的地域要求

应用与 Trace 主题须位于同一地域；接入端配置的 Endpoint 也必须与该主题地域一致。例如广州外网为 `ap-guangzhou.cls.tencentcs.com`。跨地域混用会导致校验失败或写入失败。

### 4.4 为什么暂时看不到 Trace

- 未产生业务活动：空闲期不会产生新数据。
- 攒批上报：采集器本地缓冲达到阈值后才上报。
- 刷新周期：完成测试后等待至少一个刷新周期；短进程退出前执行 `flush()` / `shutdown()`。

### 4.5 同一次任务为什么出现重复 Trace

通常是同一进程启用了多条上报路径（如 Onesuite-Pilot 与 DeepSeek Harness 插件指向同一主题），或重复调用 SDK `setup()`，或同时启用官方 Tracing 与其他 OpenTelemetry 插桩。建议同一 Agent 实例只保留一条上报路径。

### 4.6 为什么缺少消息、工具参数或 Token

- 缺输入输出或工具参数：检查是否关闭内容采集；关闭后调用树、Token、耗时和状态仍上报。
- 缺 Token 或模型属性：来自模型服务返回，模型未返回对应字段时无法推算。

### 4.7 Onesuite-Pilot 改配置需要重装吗

不需要。直接编辑配置文件（macOS/Linux 为 `~/.onesuite-pilot/config.json`，Windows 为 `%USERPROFILE%\.onesuite-pilot\config.json`）并 `onesuite-pilot restart`。重装会覆盖现有配置，仅全新部署时使用。
