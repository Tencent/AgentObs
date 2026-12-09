# Documentation

> The documentation index for AgentObs (Tencent Cloud Agent Observability). Organized as "learn the product → data specs → integrate → guides".

## Reading paths

| Role | Recommended reading |
|---|---|
| New to the product | `overview/` → `data-specs/trace-span-spec.md` → `getting-started/quickstart.md` |
| Supporting customer onboarding | `getting-started/` → `integrations/` → `guides/troubleshooting.md` |
| Data analysis / console development | `data-specs/` → `guides/query-and-analysis.md` |

## Contents

### Overview

- [What is AgentObs](overview/what-is-agentobs.md) — positioning, target users, integration types, data flow
- [Core concepts](overview/core-concepts.md) — object model, Span types, key fields, conventions
- [Benefits and use cases](overview/benefits-and-scenarios.md) — benefits, typical scenarios, adoption path
- [Console guide](overview/console-guide.md) — page structure and capabilities
- [Limits and quotas](overview/limits-and-quotas.md) — API rate, pagination, payload size, retention, and what is still unverified

Console: [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe).

### Updates & announcements

- [Updates & announcements](announcements.md) — product updates, feature launch status, and version announcements

### Data specs

- [Trace and Span field spec](data-specs/trace-span-spec.md) — top-level/attribute/resource fields, per-Span-type fields
- [Trace normalization](data-specs/trace-normalization.md) — rules that unify multi-source fields into canonical fields
- [Langfuse SDK Trace field spec](data-specs/langfuse-field-spec.md) — fields and search for Langfuse-type applications
- [Metric definitions and calculation rules](data-specs/metrics.md) — request/session/token/TTFT/error/cost conventions and SQL

### Getting started

- [Quick start](getting-started/quickstart.md) — integration selection and minimal steps
- [Authentication and permissions](getting-started/auth-and-access.md) — credential matrix, CAM permissions, endpoint

### Integration guides

- [Agent tool integration (onesuite-pilot)](integrations/onesuite-pilot.md)
- [Agent tool integration (container)](integrations/onesuite-pilot-container.md) — TKE runtime / image approaches
- [Onesuite-Pilot version notes](integrations/onesuite-pilot-versions.md)
- [Python agent integration](integrations/python-agent.md) — non-invasive capture of Python frameworks and model SDKs
- [Framework SDK overview](integrations/frameworks-sdk.md)
- [OpenAI Agents SDK integration](integrations/openai-agents-sdk.md)
- [LangChain / LangGraph SDK integration](integrations/langchain-sdk.md)
- [AgentScope SDK integration](integrations/agentscope-sdk.md)
- [Spring AI SDK integration](integrations/spring-ai-sdk.md)
- [Eino SDK integration](integrations/eino-sdk.md) — ADK / Graph / Chain / Workflow callback capture
- [trpc-agent-go integration](integrations/trpc-agent-go.md) — Agent OTLP or Langfuse semantic reporting
- [Langfuse SDK integration](integrations/langfuse-sdk.md)
- [DeepSeek Harness integration](integrations/deepseek-harness.md)
- [Cloud product integration](integrations/cloud-gateways.md) — AI gateway, ClawPro, model routing CMR, TokenHub
- [Agent Observability Skill](integrations/agentobs-skill.md)

### Guides

- [Query & analysis with SQL](guides/query-and-analysis.md)
- [Datasets](guides/datasets.md) — create, manage, and reuse evaluation data
- [AI gateway observability best practice](guides/ai-gateway-best-practice.md)
- [ClawPro sales agent observability best practice](guides/clawpro-best-practice.md)
- [AI usage map](guides/ai-usage-map.md) — AI task paths, demo, and runnable examples
- [AI onboarding workflow](guides/ai-onboarding.md) — six steps to onboard a user: scenario, method, three values, config, run, verify
- [Troubleshooting guide](guides/troubleshooting.md)

### API reference

- [Agent application API overview](api/README.md) — endpoint, common parameters, API list, and SDK usage
- [Create Agent application](api/create-agent-application.md)
- [Describe Agent applications](api/describe-agent-applications.md)
- [Modify Agent application](api/modify-agent-application.md)
- [Delete Agent application](api/delete-agent-application.md)
- [API Key management](api/api-key.md) — CreateApiKey, DescribeApiKeys, DescribeApiKey, ModifyApiKeyStatus, DeleteApiKey

### Machine-readable contracts (schemas and examples)

- [Trace Span JSON Schema](../../schemas/trace-span.schema.json) — machine-readable contract for the field spec
- [Sample data](../../examples/traces/) — sanitized entry/agent/step/chat/tool spans plus a full chain in `full-trace.json`
- [Runnable examples](../../examples/) — Python, Go, and Java integration examples
- [Examples index (English)](../../examples/README.en.md) — status table and expected output for every example
- [SQL templates](../../queries/README.md) — one question per file, ready to paste into the query console
