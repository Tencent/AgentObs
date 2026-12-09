# AI Usage Map

> Entry point for AI tools and automation agents: find product context, usage paths, runnable examples, and the demo environment in one page.

## Key conclusions

1. **When onboarding a user, follow [`ai-onboarding.md`](ai-onboarding.md)**: identify the scenario → pick the method → collect region / Trace topic ID / API Key → write config → run → verify.
2. **Read the contract first.** Before writing integration or query code, read [`en/llms.txt`](../../../en/llms.txt), [`AGENTS.md`](../../../AGENTS.md), field specs, and metric definitions.
3. **Prefer runnable examples.** Choose the closest sample in [`examples/`](../../../examples/) before writing new code.
4. **Check the console map.** For UI capabilities, filters, and settings, read [`overview/console-guide.md`](../overview/console-guide.md).
5. **Demo is read-only.** Use the [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) to preview UI workflows; do not use it as an integration test environment.
6. **Use canonical fields.** Do not infer field names; follow [`data-specs/trace-span-spec.md`](../data-specs/trace-span-spec.md) and [`data-specs/metrics.md`](../data-specs/metrics.md).

## 1. Choose docs by task

| AI task | Read first | Then do |
|---|---|---|
| Define product capabilities | [`overview/what-is-agentobs.md`](../overview/what-is-agentobs.md) · [`overview/benefits-and-scenarios.md`](../overview/benefits-and-scenarios.md) | Produce a capability summary |
| Integrate a framework | [`guides/ai-onboarding.md`](ai-onboarding.md) · matching `integrations/*.md` | Follow the six-step workflow and adapt the closest example |
| Get an API Key / Trace topic ID | [`api/api-key.md`](../api/api-key.md) · section 2 of [`getting-started/quickstart.md`](../getting-started/quickstart.md) | Have the user run `examples/python/agent-application/get_credentials.py` locally |
| Query traces, tokens, or cost | [`guides/query-and-analysis.md`](query-and-analysis.md) | Replace filters in the SQL templates |
| Debug missing data | [`guides/troubleshooting.md`](troubleshooting.md) | Check credentials, region, topic ID, restart, and flush |
| Build evaluation data | [`guides/datasets.md`](datasets.md) | Import from traces or upload files |
| Validate reported data | [`schemas/trace-span.schema.json`](../../../schemas/trace-span.schema.json) · [`examples/traces/full-trace.json`](../../../examples/traces/full-trace.json) | Validate an export with `scripts/validate-trace.py`; validate samples with `scripts/validate-samples.py` |

## 2. Demo and console

| Entry point | Purpose |
|---|---|
| [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) | Read-only demo data for dashboards, traces, sessions, and filters |
| [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe) | Create applications, onboard data, and inspect metrics and traces |

The demo environment does not support writes or configuration changes. Generated onboarding steps should point users to their own console, not the demo environment.

## 3. Runnable examples

| Example | Stack | Status | Demonstrates |
|---|---|---|---|
| [`examples/python/python-agent`](../../../examples/python/python-agent) | Python agent | Runnable | Zero-code LangGraph Agent integration |
| [`examples/python/openai-sdk`](../../../examples/python/openai-sdk) | Python agent + OpenAI SDK | Runnable | Native model-call capture |
| [`examples/python/langchain`](../../../examples/python/langchain) | LangChain / LangGraph SDK | Runnable | SDK integration, tool calls, ReAct turns |
| [`examples/python/openai-agents`](../../../examples/python/openai-agents) | OpenAI Agents SDK | Runnable | Agent and tool-call capture |
| [`examples/python/langfuse`](../../../examples/python/langfuse) | Langfuse + OTLP | Runnable | Direct export of existing Langfuse instrumentation |
| [`examples/python/agent-application`](../../../examples/python/agent-application) | Cloud API (Python) | Runnable | Prepare ingestion credentials (`get_credentials.py`); application lifecycle |
| [`examples/python/agentscope`](../../../examples/python/agentscope) | AgentScope Python SDK | Skeleton | Instrumentation points |
| [`examples/go/eino`](../../../examples/go/eino) | Eino (Go) | Runnable | ADK Agent with a built-in stub model; runs offline |
| [`examples/go/trpc-agent-go`](../../../examples/go/trpc-agent-go) | trpc-agent-go | Snippet | OTLP/HTTP upload helper |
| [`examples/java/spring-ai`](../../../examples/java/spring-ai) | Spring AI | Runnable | Spring Boot application integration |
| [`examples/java/agentscope`](../../../examples/java/agentscope) | AgentScope Java SDK | Skeleton | Instrumentation points |
| [`examples/agent-tools`](../../../examples/agent-tools) | onesuite-pilot | Command snippets | Local coding agent install and verification |

Status meanings: [`examples/README.en.md`](../../../examples/README.en.md).

Credentials, regions, and topic IDs are placeholders. Configure real values securely in the local environment; never put secrets in the repository, conversation, logs, or screenshots.

## 4. Recommended AI workflow

1. Use [`en/llms.txt`](../../../en/llms.txt) to locate documentation.
2. To onboard a user, follow the six steps in [`ai-onboarding.md`](ai-onboarding.md).
3. Read the target integration guide and field spec, and adapt the nearest sample in `examples/`.
4. Wait for batching to complete before validating in the console or SQL.
5. If data is missing, follow [`guides/troubleshooting.md`](troubleshooting.md).
6. When editing this repository's docs, read the editing rules in [`AGENTS.md`](../../../AGENTS.md).
