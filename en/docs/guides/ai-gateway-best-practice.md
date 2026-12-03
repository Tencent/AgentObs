# AI gateway observability best practice

> For teams that manage LLM calls through an AI gateway: enable observability delivery on the gateway side to add cost, policy-effectiveness, and anomaly-location capabilities with zero code changes.

## Pain points

| Pain point | Symptom |
|---|---|
| Opaque cost | Cannot tell input/output apart, which model or caller consumes the most; duplicate requests exist |
| Hard to validate policy | After configuring routing, fallback, and circuit breaking, it is still hard to tell whether the bottleneck is the gateway, the model, or upstream waiting |
| No evidence for troubleshooting | Hard to locate who triggered 429 / 504 and on which provider; lacks retention and traceability |

Core relationship: the AI gateway is responsible for "handling the request correctly", while Agent Observability is responsible for "finding the problem clearly".

## Integration

1. Enter the AI gateway instance configuration page.
2. Enable observability delivery and choose to deliver to the corresponding Agent Observability application/topic.
3. No collector or business-code changes; call logs for new requests are written automatically.
4. Confirm data in Agent Observability, then use the dashboards and trace search.

## Monitoring

| Panel | Content |
|---|---|
| Global overview | Total requests, error rate, P50/P95/P99, token consumption |
| LLM monitoring | Input/output tokens, cache hit rate, TTFT, top consumers |
| MCP monitoring | Tool call count, success rate, latency distribution |

## Anomaly drill-down

- **Trace tracking**: reconstruct by Trace ID the path of a request entering the gateway, hitting routing, calling the model, and each hop's latency.
- **Session management**: replay multi-turn interactions by session to reproduce the user's real experience.
- Together they compress "find anomaly → locate node" to minutes.

## Example conclusions

After onboarding, one smart-marketing enterprise obtained three quantifiable conclusions:

- Cost structure: input/output token ratio reached 130:1, with cost concentrated in repeatedly sent long instructions; prompt cache hit rate 87.4%.
- Latency breakdown: 99% of requests answered within 2 seconds, median TTFT 0.44 s; the gateway itself took only 9 ms, the rest was upstream models.
- Stability: every call is logged, so anomalies are traceable.

## Recommendations

- Enable observability first, then use data to steer routing, cache, and rate-limit adjustments.
- For long-instruction scenarios, prioritize prompt compression or caching; the gain is usually higher than tuning gateway parameters.
