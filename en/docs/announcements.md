# Updates & Announcements

> Product updates, feature launch status, and version announcements for Agent Observability. Announcements follow the live production releases; this page is updated over time.

## Product updates

As of now, the following capabilities are available:

| Module | Status | Description |
|---|---|---|
| Application management | Live | Create applications, regions and logsets, quick onboarding, application list |
| Dashboards | Live | Overview, performance, cost & tokens, and application observability views |
| Traces | Live | Traces / Observations views, filtering, and details |
| Sessions | Live | Multi-turn conversations grouped by session, with session-level tokens and cost |
| Datasets | Live | Import from traces, file upload, manual entry, export, and status management |
| Integration | Live | Local agents (host/container), Python agent, framework SDKs, Langfuse, cloud products |
| Evaluation & Experiments | Planned | Evaluations, prompt/model batch runs, and A/B comparison |

## Feature updates

The following entries mirror the public website release notes, newest first:

| Update | Description | Date | Related docs |
|---|---|---|---|
| Expanded ecosystem | Added Eino, Spring AI, OpenClaw 2.0, and OpenCode V2 integrations. | 2026-10 | [`integrations/eino-sdk.md`](integrations/eino-sdk.md) · [`integrations/spring-ai-sdk.md`](integrations/spring-ai-sdk.md) · [`integrations/onesuite-pilot.md`](integrations/onesuite-pilot.md) |
| Resource tags | Supported resource tags when creating applications, with tag-based permission policies. | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| Share filters | Filter conditions can be shared through links; users with access can reproduce the same filtered result. | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| Fuzzy username search | Added fuzzy username search in the traces view. | 2026-10 | [`overview/console-guide.md`](overview/console-guide.md) |
| Expanded ecosystem | Added OpenAI SDK, AgentScope Java, AgentScope Python, LangChain, LangGraph, and Deepagents integrations. | 2026-09 | [`getting-started/quickstart.md`](getting-started/quickstart.md) · [`integrations/frameworks-sdk.md`](integrations/frameworks-sdk.md) |
| Observability data masking | Added masking for sensitive data such as secrets and ID numbers. | 2026-09 | [`overview/what-is-agentobs.md`](overview/what-is-agentobs.md) |
| Custom identifiers | Supported custom Service Name and Agent name. | 2026-09 | [`overview/core-concepts.md`](overview/core-concepts.md) |
| Data normalization | Added server-side normalization for Langfuse and OTLP data. | 2026-09 | [`data-specs/trace-normalization.md`](data-specs/trace-normalization.md) |
| No-login demo | Added a no-login demo for previewing the product before onboarding. | 2026-09 | [AgentObs demo environment](https://clsdemo.qcloud.com/cls/agent/observe) |
| Trace favorites | Added Trace favorites for later lookup and review. | 2026-09 | [`overview/console-guide.md`](overview/console-guide.md) |
| Trace and session filters | Added filters by User ID, name, input, output, and more. | 2026-09 | [`overview/console-guide.md`](overview/console-guide.md) |
| Dataset basics | Added basic dataset capabilities for centralized evaluation-data management. | 2026-09 | [`guides/datasets.md`](guides/datasets.md) |

Public release notes: [Updates and announcements](https://cloud.tencent.com/document/product/614/140981).

## Announcements

There are currently no standalone announcements. Version updates for collectors and SDKs are available in:

- [`en/docs/integrations/onesuite-pilot-versions.md`](integrations/onesuite-pilot-versions.md) — Onesuite-Pilot version notes.
- [`CHANGELOG.md`](../../CHANGELOG.md) — change log for this documentation repository.

## Update conventions

- Announcements follow the live production releases. When adding entries, record the date, scope of impact, and description without inventing dates.
- When capabilities change, update the "Product updates" table above and `en/docs/overview/what-is-agentobs.md` accordingly.
