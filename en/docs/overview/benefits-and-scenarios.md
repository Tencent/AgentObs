# Benefits and use cases

> Explains the advantages of Agent Observability over observing single model calls, and how common businesses put it into practice.

## Key takeaways

1. Observes the full agent chain, covering planning, model calls, tool calls, and the final answer.
2. Provides dashboards, traces, and session views out of the box, with no need to build dashboards first.
3. Integration paths cover local agents, Python agent, framework SDKs, Langfuse SDK, and cloud products.
4. Datasets turn production issues into reusable samples for tuning and regression validation.
5. Trace data lives in the log topic bound to the application, enabling per-application isolation and reuse of storage, indexing, and search.

## Benefits

### Full-chain reconstruction

AgentObs captures sessions, traces, and spans. Trace details show the call tree and per-node inputs/outputs, so you can locate slow requests, failing requests, and abnormal tool calls. Failing traces mark where the error signal originates, making further drill-down easier. The session view aggregates multi-turn context by session with session-level token and cost statistics.

### Out-of-the-box views

| Page | Purpose |
|---|---|
| Dashboard | Requests, errors, latency percentiles, model latency, cost, tokens, and call-type distribution |
| Traces | Filter by status, error type, latency, and drill into a single request |
| Sessions | Replay multi-turn interactions and analyze usage patterns |

### Multiple integration paths

| Scenario | Recommended path |
|---|---|
| Local coding agent | onesuite-pilot collector |
| Python framework or model SDK | Python agent; framework SDK when necessary |
| Java / Go framework | Corresponding framework SDK |
| Existing Langfuse instrumentation | Langfuse SDK + OTLP direct export |
| Cloud gateway or managed platform | Enable delivery or observability on the cloud product side |

### Dataset accumulation

Calls that perform poorly in production can be imported into a dataset; local evaluation samples can be uploaded; manual cases can be entered. The same dataset can be reused across validation rounds to compare different models, prompts, or agent versions.

## Use cases

| Scenario | Pain point | How Agent Observability helps |
|---|---|---|
| Agent tool troubleshooting | Many steps and frequent tool calls; terminal output alone cannot tell whether the model, the tool, or orchestration is slow | The collector reconstructs the full trace and reports requests, errors, latency percentiles, and token trends |
| Framework app observability | Production issues span multiple Spans; troubleshooting relies on scattered records | Python agent or SDK captures uniformly, showing call types, inputs/outputs, and execution paths |
| Token and cost analysis | With many models and agents in parallel, rising consumption is hard to attribute | Cost & Tokens views drill down by application, model, and session to locate retries and long-context impact |
| Multi-turn session review | A single Trace cannot reflect whole-session latency and cost | Session view aggregates multi-turn context and compares against user feedback to locate abnormal turns |
| Tuning and regression | Hard to accumulate failing samples and pin inputs for comparison | Import datasets from traces or upload existing samples, reused for debugging, regression, and evaluation |

## Adoption path

1. Create an application and integrate one minimal viable scenario.
2. Trigger a request that includes both a model call and a tool call, and confirm the Trace structure is complete.
3. Confirm baseline requests, tokens, latency, and errors on the dashboard.
4. Add typical failing traces to a dataset to form regression samples.
5. Handle production issues via traces, sessions, and datasets in that order.
