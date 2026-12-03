# Console guide

> Explains the page structure and core capabilities of the AgentObs console, helping users quickly find "where to look at what". Intended for first-time console users and for people introducing the product shape to customers.

## Key takeaways

1. Console entry: [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe) (Tencent Cloud console → Application Center → "Agent Observability"); it opens the application list. After entering an application, a dedicated left navigation is used.
2. The application is the only object you must create. When creating it you choose a name, region, and logset; the system automatically creates the Trace log topic and initializes indexes.
3. Main pages inside an application: Quick onboarding, Overview (dashboard), Traces, Sessions, Evaluation & Experiments (planned), and Operations config (system settings).
4. Color rules apply site-wide: positive metrics are green when rising; negative metrics (errors, latency, timeout rate) are red when rising; the Cost & Tokens page uses the positive color throughout.
5. This guide describes "live" capabilities; planned pages are explicitly marked.

Before integrating, you can visit the [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) to preview pages (demo data; writes and configuration changes are not supported).

## 1. Application management

### 1.1 Create an application

| Field | Description |
|---|---|
| Application name | Required; leading/trailing spaces are trimmed; editable after creation |
| Region | Required; defaults to Guangzhou; immutable after creation |
| Logset | Required; only logsets in the current region are listed; multiple applications can share one logset; the last item is "+ create logset" |

After creation, a dedicated log topic is automatically created under the selected logset with indexes initialized; onboarding instructions are in "Quick onboarding" inside the application.

### 1.2 Rename and delete

- **Rename**: changes only the display name; AppID and existing reporting configuration are unaffected.
- **Delete (double confirmation)**: "also delete the associated log topic" is unchecked by default. When unchecked, only the managed relationship is removed and the topic and data are kept; when checked, the application's topic is deleted. The logset is never deleted in any case.

## 2. Quick onboarding

Entry: application details → Quick onboarding. The page shape depends on the application integration type (Agent type / Langfuse type).

### 2.1 Agent-type application

Steps: ① choose an integration method → ② configure and complete onboarding. The left side is a card list of integration targets.

| Group | Supported |
|---|---|
| Agent tools | CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, MiMo Code, OpenCode, OpenClaw, Hermes, Pi Coding Agent, DeepSeek Harness |
| Agent frameworks | AgentScope (Python/Java), OpenAI Agents SDK, LangChain/LangGraph, Spring AI, Eino |

Each integration target offers two methods:

| Method | Content |
|---|---|
| AI onboarding | Generates a prompt for an AI tool that supports Skills to run the AgentObs Skill, completing installation and validation automatically; SecretId/SecretKey are configured only in local environment variables, not written into the conversation |
| Manual onboarding | "Configure integration info" (OS, auth method, advanced settings) → "Run installation" (step-by-step code blocks) → verify reporting |

Authentication: Agent tools and DeepSeek Harness can use SecretId/SecretKey or anonymous upload; the five frameworks only support SecretId/SecretKey.

### 2.2 Langfuse-type application

The page only has "configure and complete onboarding". Configuration: language (Python / TypeScript·Node.js), authentication (SecretId/SecretKey or STS temporary credentials), and network (public/private). Steps: configure `.env` → install dependencies → create an instrumentation file → import it first in the entry point → verify reporting.

Verify reporting in Search & Analysis:

```sql
* | SELECT traceID, spanID, name, duration, statusCode ORDER BY __TIMESTAMP__ DESC LIMIT 10
```

## 3. Overview (dashboard)

| Tab | Question it answers | Main content |
|---|---|---|
| Overview | Is today's call volume, tokens, and model call count better or worse than yesterday | Six KPIs (agent count, requests, model calls, input/output/total tokens, with day-over-day comparison); request/error trends; model call trends; Top10 by agent and by agent × model; token distribution histogram (overlaid P50/P90/P99) |
| Performance | Which period is slow, and is it the whole Trace or a single LLM call | Request and model KPI groups; request latency distribution and percentile trends; model latency distribution; Top10 model calls and average latency; agent × model detail table |
| Cost & Tokens | Where does the money go | Input/output/total and average KPIs; token trends; single-LLM and whole-request token distributions; Top10 by agent/model; per-model TPS; cost detail table |
| Application observability | How the agent framework itself is running | Span type distribution and average latency; LLM group (calls/errors, latency percentiles, TTFT percentiles); TOOL group (calls/errors, average latency); AGENT/STEP latency percentiles |

Filters: service (primary dimension, always shown), User ID, User Name, model, etc.; selecting one refreshes immediately. No agent filter is provided because `agent.name` is often missing or fixed to `main`, lacking discriminating power.

| Filter | Agent integration field | Langfuse integration field |
|---|---|---|
| User ID | `attribute.gen_ai.user.id` | `attribute.user.id` |
| User name | `attribute.gen_ai.user.name` | Not supported |
| Service name | `resource.service.name` | `service` |

## 4. Traces

| Area | Description |
|---|---|
| View | Traces (one row per Trace, based on the root Span) / Observations (flattened by Span) |
| Filters | Trace/Span status, Span type (Observations only), Trace ID/Session ID, model, ReAct round range (to find loops), latency, tokens/cost |
| List columns | Status, time, Trace ID, Input (first 200 chars), Output, Operation, latency, Tokens, cost, Session ID, User ID/User Name, Metadata |
| Row interaction | Clicking a row opens the Trace detail drawer with the list kept in the background; ERROR rows have a red left border and ERROR marker |
| Search bar | KV search; AI natural-language entry is planned |

Search syntax follows: `key:value`, uppercase `AND / OR / NOT`, `>` `<` comparison, `[a TO b]` range, `*` wildcard, `"phrase"`. Example:

```text
status:ERROR duration:>5000 model:gpt-4o
```

## 5. Trace detail

Opens as a drawer from the right; width is draggable; previous/next navigation is supported.

| Area | Content |
|---|---|
| Header | Trace ID, start/end time, latency, tokens, cost, model, and other summary fields |
| Span tree | Indentation + connecting lines express hierarchy; each row shows type icon, name, latency, tokens (LLM only), error marker |
| Span detail | Adapts by type: LLM shows Input/Output/Metadata; TOOL shows parameters/return/Metadata; AGENT shows Input/Output; STEP shows Metadata |
| Formatted / JSON | Each Span can toggle between human-readable and raw JSON tree |
| Observations | A flat timeline under AGENT-type Spans |
| AI analysis | Diagnoses the current Trace and offers suggestions (scope follows production) |

## 6. Sessions

### 6.1 Session list

Columns: Session ID, start time, session span, Traces Count, first input, last output, User ID, Tokens, cost. Search supports KV search plus left-side filters.

### 6.2 Session detail

- Header KPIs: start time, session span, Trace count, LLM call count, total tokens, total cost, user count.
- **Conversation tab**: renders "user message → agent reply" per turn from top to bottom, with expandable tool calls; supports message index, expand/collapse all, per-turn tokens and cost details, and Markdown rendering.
- **Traces view**: switch between traces within the session and click into the corresponding Trace detail.

## 7. System settings

| Sub-page | Content |
|---|---|
| Application info | Application name (editable), AppID, region, creation time; bound logset and log topic; delete application |
| Cost estimate | Configure input/output/cache-read/cache-write unit prices per model; preset models cannot be edited/deleted; custom models can be added |
| Error rules | Preset rules (root status-code anomaly, root finish_reasons anomaly, LLM call failure, TOOL call failure, AGENT execution failure, finish_reasons containing error/aborted, etc.); supports add, edit, enable/disable |
| Permission policies | Four roles: observability read-only / developer troubleshooting / application admin / custom; the permission matrix covers product, data, and operations sides |
| Model integration | Self-hosted model integration for evaluation (coming soon) |

Design principle: never show configuration items that are not implemented; cost unit prices and failure rules are centralized in system settings and reused across pages.

## 8. Evaluation & Experiments (planned)

Planned directions for datasets, evaluation, and experiments: one-click addition of bad cases to datasets, LLM-as-Judge auto-scoring, manual annotation queues, multi-version prompt/model batch runs, and A/B comparison.
