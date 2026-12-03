# ClawPro sales agent observability best practice

> For teams deploying sales agents on ClawPro at scale: use observability to turn agents from a black box into measurable, analyzable assets.

## Common pain points

| Pain point | Symptom |
|---|---|
| Invisible performance | Responses slow down or occasionally spike; cannot tell whether the bottleneck is the model, the tool, or the client |
| Unmeasurable effectiveness | Skills lack call statistics; cannot tell high/low frequency or success/failure |
| Opaque execution | Only inputs and outputs are visible; intermediate tool calls, inputs/outputs, and latency are hidden |

## Core capabilities

### Response performance observability

- Shows response latency and P50/P95/P99 distribution trends; long spikes are visible.
- Splits "agent internal processing" and "client" latency to decide where to optimize.
- Provides error-rate trends and alerting to catch anomalies early.

### Skill statistics

- Per-Skill call count, success rate, and average latency.
- Horizontal comparison identifies primary and frequently failing Skills.
- Infers the Skills and combinations top salespeople use, distilling reusable SOPs.

### Trace chains and session replay

- Full-chain visualization: tool calls and model responses form a complete Trace; inspect each node's input/output, latency, and status.
- Session replay: reconstruct a whole multi-turn conversation by Session.
- Problem-session location: filter by Session ID, duration, and Trace count to isolate sessions with "error" and "TOOL" tags.

Typical call view:

```text
start → invoke_agent → step → chat / execute_tool → end
```

Error nodes are highlighted in red, breakpoints are obvious; on the right you can toggle between raw JSON and formatted view.

## Recommendations

- Solve "see it" before "analyze it"; without visibility into the middle, optimization is guesswork.
- Use unified fields to link context: for example use `runid` to link multiple calls of the same context and solve "out-of-order answers".
- Good field design and instrumentation conventions make a class of hard problems easy to troubleshoot.
