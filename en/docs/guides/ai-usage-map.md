# AI Usage Map

> Entry point for AI tools and automation agents: find product context, usage paths, runnable examples, and the demo environment in one page.

## Key conclusions

1. **Read the contract first.** Before writing integration or query code, read [`en/llms.txt`](../../../en/llms.txt), [`AGENTS.md`](../../../AGENTS.md), field specs, and metric definitions.
2. **Prefer runnable examples.** Choose the closest sample in [`examples/`](../../../examples/) before writing new code.
3. **Check the console map.** For UI capabilities, filters, and settings, read [`overview/console-guide.md`](../overview/console-guide.md).
4. **Demo is read-only.** Use the [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) to preview UI workflows; do not use it as an integration test environment.
5. **Use canonical fields.** Do not infer field names; follow [`data-specs/trace-span-spec.md`](../data-specs/trace-span-spec.md) and [`data-specs/metrics.md`](../data-specs/metrics.md).

## 1. Choose docs by task

| AI task | Read first | Then do |
|---|---|---|
| Define product capabilities | [`overview/what-is-agentobs.md`](../overview/what-is-agentobs.md) · [`overview/benefits-and-scenarios.md`](../overview/benefits-and-scenarios.md) | Produce a capability summary |
| Integrate a framework | [`getting-started/quickstart.md`](../getting-started/quickstart.md) · matching `integrations/*.md` | Adapt the closest example |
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

| Example | Stack | Demonstrates |
|---|---|---|
| [`examples/python/langchain`](../../../examples/python/langchain) | LangChain / LangGraph | SDK integration, tool calls, ReAct turns |
| [`examples/python/python-agent`](../../../examples/python/python-agent) | Python agent | Zero-code LangGraph Agent integration |
| [`examples/python/openai-agents`](../../../examples/python/openai-agents) | OpenAI Agents SDK | Agent and tool-call capture |
| [`examples/python/langfuse`](../../../examples/python/langfuse) | Langfuse + OTLP | Direct export of existing Langfuse instrumentation |
| [`examples/go/eino`](../../../examples/go/eino) | Eino (Go) | ADK Agent and Graph / Chain / Workflow callback capture |

Credentials, regions, and topic IDs are placeholders. Configure real values securely in the local environment; never put secrets in the repository, conversation, logs, or screenshots.

## 4. Recommended AI workflow

1. Use [`en/llms.txt`](../../../en/llms.txt) to locate documentation.
2. Read [`AGENTS.md`](../../../AGENTS.md) for repository conventions and security rules.
3. Read the target integration guide and field spec.
4. Adapt the nearest sample in `examples/`.
5. Wait for batching to complete before validating in the console or SQL.
6. If data is missing, follow [`guides/troubleshooting.md`](troubleshooting.md).
