# What is AgentObs

> Explains what Agent Observability (AgentObs) is, who it is for, how it differs from traditional APM, and how data is ingested and flows. Intended as shared background for developers, SREs, product, and operations before reading other documents.

## Key takeaways

1. **Positioning**: AgentObs is a Tencent Cloud observability product for AI agents. It answers not the traditional APM question "is the system stable?" but "did the AI get it right, where is it slow, and where does the money go?"
2. **Product journey**: "see it → understand it → improve it". Today the "see it" layer (traces, sessions, dashboards, quick onboarding) is live; intelligent analysis, alerting, and evaluation experiments are still in progress.
3. **Object model**: the only object a user must create is an "Application". Everything else (services, agents, sessions, turns, traces, spans, LLM calls, tool calls, users) is derived from reported data.
4. **Five integration types**: Agent tools (local coding-agent collector + DeepSeek Harness plugin), Python agent (non-invasive), framework SDKs, Langfuse, and cloud products (planned). The first four are live.
5. **Data flow**: reporting clients write to a log topic (Trace topic) → the console queries and renders in real time via CQL/SQL. There is no extra pre-aggregation layer; every number shown on a page can be reproduced with SQL in Search & Analysis.

## 1. Positioning

### 1.1 One-line positioning

For agent applications, AgentObs captures, stores, searches, analyzes, and visualizes every session, every reasoning turn, and every model and tool call. Its audience extends from operations to development, algorithms, product, and operations.

### 1.2 How it differs from traditional APM

| Dimension | Traditional APM | Agent Observability |
|---|---|---|
| Observed object | Stateless microservices, endpoints, instances | Stateful, multi-step, non-deterministic agent execution |
| Call path | Relatively fixed | Decided dynamically by the model: whether to call a tool, which one, and how many rounds |
| Failure shape | HTTP 5xx, timeouts, stack traces | Many failures do not surface in status codes, e.g. `finish_reasons` of `length` / `aborted` / `error`, wrong tool arguments, loops, wrong answers |
| Core question | Is the system stable? | Did the AI get it right, where is it slow, and where do the tokens go? |
| Key data | Metrics + logs + traces | On top of that: input/output messages, tokens, model, tool arguments/results, session context |

A typical hidden failure: a chat call fails during inference (truncated, aborted, or the model reports an error), yet `statusCode` is still `OK`. Relying on status codes alone misses this, so failure detection must also look at the chat Span's `finish_reasons` and the tool Span's `error.type` ("dual-track detection").

### 1.3 Product shape

- Entry: Tencent Cloud console → Application Center → the "Agent Observability" card, which opens the application list.
- Console: [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe).
- Shape: after entering an application, a dedicated left navigation (quick onboarding, overview, observability analysis, evaluation & experiments, operations config) covers everything from integration to analysis.
- Hosting: data lives in logsets and log topics under the customer's account; storage, search, permissions, and billing are provided by the platform.

## 2. Target users and typical scenarios

| Role | Core question | Primary pages |
|---|---|---|
| Agent developer | The answer is "wrong" in production; what happened in between? Why did a tool fail? | Traces, Trace details, Sessions |
| SRE | Is anything failing now? Which model/tool is getting slower? | Overview (performance), Trace filtering, alerting (planned) |
| Business owner / product | Request volume, token and cost trends; which agent or model consumes the budget? | Overview (overview, cost & tokens) |
| Algorithm / prompt engineer | Did a prompt or model change improve or degrade quality? | Evaluation & Experiments (planned) |
| Operations / managers | Who is using it and how well; usage and cost across multiple coding agents in the team | Overview user-dimension filters, session list |

Typical scenarios:

1. **Developer troubleshooting**: a user reports a wrong answer; the developer locates the session by Session ID or keyword, finds the offending turn, then opens the Trace detail and inspects each Span's model inputs, outputs, and tool returns.
2. **Unified coding-agent management**: team members use CodeBuddy, Claude Code, Codex, and others; after installing the local collector once on each, usage, tokens, and cost aggregate into a single application.
3. **Cost review**: on the Cost & Tokens dashboard, break down tokens by model and agent, then convert to money using configured unit prices.
4. **Framework app observability**: after self-built agents based on LangChain, AgentScope, and similar add an SDK, every production request forms a Trace tree, with replayable ReAct turns and tool calls.
5. **Migrating existing Langfuse users**: keep existing Langfuse instrumentation, switch to an OTLP exporter writing to the log topic; data stays in the account and no self-hosted ClickHouse is required.

## 3. Integration types

### 3.1 Five integration types

| Category | Carrier | Covered targets | What the user must do | Status |
|---|---|---|---|---|
| Agent tools | onesuite-pilot local resident collector; DeepSeek Harness uses a standalone plugin | CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, MiMo Code, OpenCode, OpenClaw, Hermes, Pi Coding Agent, plus DeepSeek Harness | Run a single install command, or use the AgentObs Skill in an AI tool for one-click onboarding; no business-code changes | Live |
| Python agent | `agentobs-instrument` + `tencentcloud-agentobs-python-agent` | OpenAI SDK, OpenAI Agents SDK, Anthropic SDK, LangChain/LangGraph, AgentScope, LiteLLM, Google ADK, Claude Agent SDK, MCP | Install the agent, configure environment variables, prefix the launch command with `agentobs-instrument`; no business-code changes | Live |
| Framework SDK | `tencentcloud-agentobs-sdk-*` (Python / Java / Go) | AgentScope (Python/Java), OpenAI Agents SDK, LangChain/LangGraph, Spring AI, Eino | Add a dependency, initialize capture, associate sessions and users | Live |
| Langfuse | Langfuse SDK + OpenTelemetry OTLP/HTTP exporter, writing to `https://{region}.cls.tencentcs.com/v1/traces` | Applications already instrumented with Langfuse, plus frameworks or self-built apps not yet covered (fallback path) | Create an instrumentation file and import it first in the entry point; existing instrumentation stays unchanged | Live |
| Cloud products | Enable delivery on the cloud product side (e.g. model routing / LLM gateway) | Traffic passing through the gateway | Enable delivery per instance in integration management; no SDK, no code changes | Planned |

### 3.2 Data tiers

Different integration methods provide different data depth, which determines the analyses available in an application. The tier is determined by the fields actually reported, independent of application type.

| Tier | Data | Available analyses | Typical sources |
|---|---|---|---|
| L1 Traffic | Requests, tokens, cost, model, latency, errors | Overview, token analysis | Cloud product gateway delivery |
| L2 Session | Adds `session.id`, user identity | Adds session and user attribution | — |
| L3 Execution | Adds LLM / TOOL Span trees | Adds behavior analysis, execution quality, behavior paths | Agent tools, framework SDKs, Langfuse |
| L4 Full chain | Adds backend CLIENT / SERVER Spans | Adds dependency and latency attribution | Application service integration (planned) |

When the tier is insufficient, analysis pages show an explanation (current tier, why it cannot be computed, and which tier would enable it) instead of empty charts.

## 4. Data flow

1. **Capture**: the local collector, SDK, or Langfuse exporter produces Spans at agent runtime. Short-lived processes must call `shutdown` before exit, or the final batch may be lost.
2. **Write**: call the write interface (API or OTLP `/v1/traces`), authenticated by SecretId/SecretKey or anonymous upload + UIN, writing to the application's Trace log topic.
3. **Store & index**: when creating an application, the system creates a dedicated log topic in the selected logset and initializes indexes; data is stored with OTLP-aligned fields.
4. **Query & analyze**: the console queries in real time via CQL/SQL with no pre-aggregation layer; AI analysis, alerting, and evaluation consume the same data.

## 5. Relationship to other observability efforts

AgentObs's Span layering and "dual-track failure detection" inherit ideas from the OpenClaw end-to-end observability and ClawPro operations-observability phases. Today OpenClaw is just one integration target within the Agent tools category; AgentObs has grown into a framework-agnostic, general-purpose product.
