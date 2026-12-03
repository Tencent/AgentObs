# Cloud product integration

> Cloud products can enable delivery or observability on their side to bring gateway, managed-platform, and model-call data into Agent Observability. Integration happens in the cloud product console, usually with no business-code changes.

## Key takeaways

1. AI gateway supports traces and sessions; new requests produce chain data once enabled.
2. ClawPro enterprise admins can enable platform observability for operations observability, session management, and token monitoring.
3. Model routing CMR supports traces and dashboards for troubleshooting rate limits, upstream failures, retries, and fallback.
4. TokenHub currently supports audit-log and call-log delivery; its model-call observability view ships separately per product schedule.
5. Recorded inputs/outputs may contain sensitive content; control access, retention, and scope per business security requirements.

## Solution overview

| Cloud product | Enable location | Observability content | Application name |
|---|---|---|---|
| AI gateway | Instance details → data observability → traces & sessions | Traces, sessions, tokens, cost | `gateway-xxx` |
| ClawPro | Admin console → operations observability / session management / tokens monitoring | Operations metrics, sessions, per-session token usage | `clawpro_application_<region>` |
| Model routing CMR | Instance details → observability | Traces, dashboards | Selected or created at enable time |
| TokenHub | Platform management → platform config → system config → log collection | Audit logs, call-log delivery | Per delivery topic config |

## AI gateway

1. Enter the AI gateway console and select the target instance.
2. Open "Data observability" → "Traces & sessions".
3. If it says not enabled, complete platform enablement and authorization first, then enable traces and sessions.
4. Make new LLM, agent, or MCP requests.
5. In "Traces", filter by status, error type, Trace ID, Session ID, and latency.
6. In "Sessions", replay multi-turn interactions by session, viewing the call tree, tags, inputs/outputs, token consumption, and cost.

Troubleshooting:

| Symptom | Method |
|---|---|
| Slow requests | Compare gateway node and upstream call latency to tell whether time is in the model, tool, or gateway |
| No model node under gateway node | The request was rejected at the gateway layer; check gateway errors and rate-limit config |
| Model node errors | Check the upstream model, request parameters, and error info |
| Success but duplicate model nodes | Retry or fallback may have occurred; check routing and failure policy |

## ClawPro

1. Enter the ClawPro admin console with an enterprise admin account.
2. Under "Operations & observability" → "Operations observability" or "Security audit" → "Session management", complete service enablement and role authorization as prompted.
3. After enabling once, "Operations observability", "Session management", and "Tokens monitoring → by session" become available together.
4. To narrow scope, set "enable scope" at the top of "Operations observability" to switch from all users to per-organization.
5. Local agents must first complete onboarding on the user side before their data can be viewed.

Typical usage:

| Page | Purpose |
|---|---|
| Operations observability | View message volume, success rate, response latency, session scale, tool calls, and error ranking |
| Session management | Filter by agent, date, Session ID, tokens, and Trace count; check inputs/outputs and call statistics |
| Tokens monitoring | View consumption, model called, last activity, and turns per session; export statistics |

## Model routing CMR

1. Enter the model routing instance and open the "Observability" tab.
2. Choose an existing observability application or create one, and configure the logset.
3. Enable input/output recording as needed; once enabled, traces show node Input/Output.
4. Make new requests and wait 1–3 minutes.
5. Enter the application via "View observability" or directly via the corresponding Agent Observability application.

Troubleshooting:

| Symptom | Method |
|---|---|
| Slow requests | Compare gateway node, upstream model call, and gateway overhead |
| Failure with no model node | Check gateway-layer errors, rate-limit config, and usage |
| Failure with a model node | Check the upstream model and error info |
| Success but multiple model nodes | Check whether retry or fallback occurred |

## TokenHub

TokenHub supports two delivery types:

| Type | Recorded content |
|---|---|
| Audit log | Request ID, request time, model, service, API Key, client IP, status code, token usage, latency, and other metadata |
| Call log | All audit-log fields, plus the full request body and model response |

Operation points:

1. Enter the TokenHub console → "Platform management" → "Platform config" → "System config".
2. In the "Log collection" area, enable delivery for audit logs or call logs.
3. Choose the target region; prefer separate log topics for audit logs and call logs.
4. After enabling, query in the topic's Search & Analysis, locating by Request ID or status code.
5. Disabling delivery stops new writes; historical data is retained per the original retention period.

Note: after traces, dashboards, and other views launch in Agent Observability, confirm whether TokenHub data is semantically aligned; current delivered data is better suited to search and retention analysis.
