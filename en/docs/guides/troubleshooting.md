# Troubleshooting guide

> Organizes typical problems in Agent Observability integration and console usage by "symptom → investigation → root cause → fix", for frontline support, development, and QA.

## Key takeaways

1. When "no data / wrong data" appears, first determine the layer: **collector did not send → data landed but fields are abnormal → data landed normally but console query/display is wrong**. The most effective tool is to query raw spans back on the Trace topic with SearchLog/SQL.
2. The three most common causes of "install succeeded but no data": anonymous upload missing UIN, wrong `--agents` value, agent not restarted.
3. The Java SDK throws when credentials are missing, which fails application startup.
4. Session Trace count and first-input/last-output mis-attribution is caused by LangChain SDK 0.0.2 mis-attaching child nodes under concurrency; upgrading to 0.0.3 resolves it.
5. Token, request, and session conventions follow [`../data-specs/metrics.md`](../data-specs/metrics.md).

## 1. General investigation approach

1. **Confirm target**: the application's Trace topic ID, region, and time window are correct.
2. **Confirm collector**:
   - onesuite-pilot: run `onesuite-pilot status`; on failure `onesuite-pilot doctor`; use `onesuite-pilot info` for version and effective config.
   - SDK: check exporter logs for sent / failed / dropped.
   - Short process: confirm `flush()` / `shutdown()` is called before exit.
3. **Confirm ingestion**: in topic search run `traceID:"<traceID>"`, or filter by session/service name, then use SQL to count spans and root spans (`COUNT_IF("parentSpanID" = '')`).
4. **Confirm display**: when ingestion is fine but the console is wrong, capture the SearchLog query the console actually sends and compare it with the manual SQL result.

## 2. Quick reference

| # | Symptom | Layer | Status |
|---|---|---|---|
| 1 | Install succeeded but no data | Integration config | Investigate below |
| 2 | Java app fails to start | SDK config | Investigate below |
| 3 | Session page intermittently empty | Console/SQL engine | Add CAST on the query side |
| 4 | Session Trace count vs detail mismatch / mis-attribution | SDK + console convention | Upgrade SDK to 0.0.3 |
| 5 | Cost shows ¥0 | Console price table | Add model unit price |
| 6 | Last LLM call is split | Old collector version | Upgrade the collector |
| 7 | SQL token count is 0 | Query syntax | See below |
| 8 | TTFT not found | SDK capability/index | See below |
| 9 | Other environment errors | Environment | See below |

## 3. Detailed issues

### 3.1 Install succeeded but no data

Order of investigation:

1. Check whether the install command includes `--cls-uin` / `CLS_UIN` (for anonymous upload); confirm the log topic has anonymous upload enabled.
2. Use `onesuite-pilot info` to check whether reporting is disabled.
3. If `--agents` is set, confirm it matches ids in `agents.d` (e.g. `pi-coding-agent` for Pi, `claude-code` for Claude Code); without it, every detected agent is enabled.
4. Confirm the agent was **fully restarted** (new session + messages); Claude Code needs a new terminal; Codex desktop needs Hook trust.

### 3.2 Java app fails to start

After integrating AgentScope Java or Spring AI SDK, the app throws `IllegalStateException` at startup: the Java SDK throws when credentials are missing. Configure `CLS_API_KEY` (recommended) or SecretId/SecretKey (prefer a sub-account with write permission only on the target topic); JDK 17+ is required.

### 3.3 Session page intermittently empty

Same application and time range; session list sometimes has data, sometimes empty, while writes are fine. Root cause: SQL `IN` subqueries on JSON sub-fields have unstable results. Fix: add `CAST(... AS varchar)` on both sides and on the subquery's `GROUP BY/ORDER BY`.

### 3.4 Session Trace count vs detail mismatch / mis-attribution

The list's Traces Count differs from detail count, and first input/last output shows other sessions' content. Root cause: LangChain SDK 0.0.2 mis-attaches child Spans under another session's agent under concurrency. Fix: upgrade to 0.0.3. The console list and detail should also unify attribution by the root Span's `session.id`.

### 3.5 Cost shows ¥0

Tokens are normal but cost is ¥0. Root cause: the model is not in the console price table. Fix: add the model unit price under "Rule settings · Cost estimate", or add a custom model.

### 3.6 Last LLM call is split

Trace latency too short, tokens only count the first round, last output is not the final answer. Root cause: the old collector splits the last call at polling batch boundaries. Fix: upgrade onesuite-pilot.

### 3.7 SQL token count is 0

`json_extract_scalar(attribute, '$.gen_ai.usage.total_tokens')` returns null or 0. Fix: use double-quote dot syntax and fall back to input + output:

```sql
* | SELECT SUM(
    COALESCE(
      "attribute.gen_ai.usage.total_tokens",
      COALESCE("attribute.gen_ai.usage.input_tokens", 0) + COALESCE("attribute.gen_ai.usage.output_tokens", 0)
    )
  ) AS total_tokens
```

### 3.8 TTFT not found

| Symptom | Cause | Fix |
|---|---|---|
| Search reports `not indexed` | Field has no index by default | Use SQL `LIKE` or pull raw logs |
| Some SDKs have no TTFT | Not reported in current version | Use `gen_ai.chat.duration_ms` instead |
| Langfuse path has no TTFT | Langfuse only has `completion_start_time` | Expected |
| Non-streaming has no TTFT | SDKs only write TTFT on the streaming path | Switch to streaming |

### 3.9 Other environment errors

| Symptom | Cause | Fix |
|---|---|---|
| Eino `NewHandler` returns region/credentials required | Wrong variable names | Use `CLS_DEFAULT_REGION`, `TENCENTCLOUD_SECRET_ID/KEY` |
| OpenAI Agents SDK reports 0 span | Tracing disabled | Do not call `set_tracing_disabled(True)` |
| Spring AI model call 404 | base URL contains `/v1` | Remove `/v1` |
| `TopicNotExist` | Wrong region | Use the topic's actual region |
| Export returns `404` | Topic ID does not exist or does not match the region, or the credential is invalid | Check the Trace topic ID (not the application ID) and region first, then the API Key / keys |
| Langfuse logs 403 | Langfuse's own exporter uses a placeholder key, unrelated to this product | Check the log topic results |
| AgentScope 1.x plugin silently skipped | Missing `tqdm`; incompatible with `mcp>=2` | Install `tqdm`, use `mcp<2` |

## 4. Product & integration FAQ

### 4.1 Relationship with Langfuse / OpenTelemetry

With existing Langfuse SDK instrumentation, you can export OpenTelemetry traces directly to Agent Observability, without deploying a Langfuse Server or sending to Langfuse Cloud. The Langfuse SDK keeps its own field semantics (see `data-specs/langfuse-field-spec.md`); official integrations and self-instrumentation follow `data-specs/trace-span-spec.md`.

### 4.2 Prerequisites before integration

Common prerequisites (follow the chosen integration doc):

- The platform is enabled and an application created, with the Trace topic ID obtained.
- Credentials with write permission on the target topic are ready (CAM sub-account, role, or temporary credentials).
- The endpoint of the application's region is obtained; private-network domains only work in the private network.

### 4.3 Region requirements for application, log topic, and endpoint

The application and Trace topic must be in the same region; the configured endpoint must also match the topic region. For example, Guangzhou public is `ap-guangzhou.cls.tencentcs.com`. Cross-region mixing causes validation or write failures.

### 4.4 Why no Trace yet

- No business activity: idle periods produce no new data.
- Batch reporting: the collector buffers locally until a threshold is reached.
- Refresh cycle: wait at least one refresh cycle after testing; short processes should call `flush()` / `shutdown()` before exit.

### 4.5 Why duplicate Traces for one task

Usually multiple reporting paths are enabled in one process (e.g. Onesuite-Pilot and the DeepSeek Harness plugin both point to the same topic), or SDK `setup()` is called repeatedly, or official tracing and other OpenTelemetry instrumentation are enabled simultaneously. Keep one reporting path per agent instance.

### 4.6 Why messages, tool arguments, or tokens are missing

- Missing input/output or tool arguments: check whether content capture is disabled; when disabled, the call tree, tokens, latency, and status are still reported.
- Missing tokens or model attributes: these come from the model service response; when the model does not return them, they cannot be derived.

### 4.7 Does Onesuite-Pilot need reinstalling to change config

No. Edit the config file directly (macOS/Linux `~/.onesuite-pilot/config.json`, Windows `%USERPROFILE%\.onesuite-pilot\config.json`) and run `onesuite-pilot restart`. Reinstalling overwrites existing config; use it only for fresh deployments.
