# AgentObs · Tencent Cloud Agent Observability

> A Tencent Cloud observability product for AI agents. It captures every session, every reasoning turn, and every model or tool call to answer: "Did the AI get it right, where is it slow, and where do the tokens go?"

[English](README.en.md) | [简体中文](README.md)

Entry points: [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe) | [Demo environment](https://clsdemo.qcloud.com/cls/agent/observe) (read-only demo data; no writes or configuration changes).

> **Let AI onboard you**: give this repository to your AI coding assistant and have it follow [`en/docs/guides/ai-onboarding.md`](en/docs/guides/ai-onboarding.md); if your client supports Skills, installing the [Agent Observability Skill](https://skillhub.cn/skills/tencentcloud-agentobs-skill) is the easiest path. Onboarding needs only three values: region, Trace topic ID, and API Key (how to get them: section 2 of [`en/docs/getting-started/quickstart.md`](en/docs/getting-started/quickstart.md)).

## What is this

AgentObs is a Tencent Cloud observability product for AI agents. It serves agent developers, SREs, business owners, algorithm engineers, and prompt engineers with:

- **Traces**: reconstructs the full Span tree of "entry → agent → ReAct turn → model/tool call".
- **Session replay**: replays multi-turn conversations like a chat history, with expandable tool calls.
- **Metrics & cost**: unified metrics for requests, tokens, cache hits, TTFT, tool calls, and cost.
- **Multiple integrations**: covers local coding agents, mainstream agent-framework SDKs, Langfuse, and DeepSeek Harness.
- **AI-friendly**: field specs, metric definitions, and query statements are all published as Markdown that AI tools can read and execute.
- **Machine-readable contracts**: field specs ship with a JSON Schema and sample data for validating payloads and driving integrations.

The product journey is "**see it → understand it → improve it**". Today the "see it" layer (traces, sessions, dashboards, quick onboarding) is live; intelligent analysis and evaluation experiments are in progress.

## Getting started

| I want to... | Read |
|---|---|
| Understand positioning and core concepts | [`en/docs/overview/what-is-agentobs.md`](en/docs/overview/what-is-agentobs.md) |
| See product updates and announcements | [`en/docs/announcements.md`](en/docs/announcements.md) |
| Understand benefits and use cases | [`en/docs/overview/benefits-and-scenarios.md`](en/docs/overview/benefits-and-scenarios.md) |
| Learn the object model and Span types | [`en/docs/overview/core-concepts.md`](en/docs/overview/core-concepts.md) |
| Start integrating (choosing + quickstart) | [`en/docs/getting-started/quickstart.md`](en/docs/getting-started/quickstart.md) |
| Let AI onboard me | [`en/docs/guides/ai-onboarding.md`](en/docs/guides/ai-onboarding.md) |
| Configure credentials and permissions | [`en/docs/getting-started/auth-and-access.md`](en/docs/getting-started/auth-and-access.md) |
| Create an API Key | [`en/docs/api/api-key.md`](en/docs/api/api-key.md) |
| Look up fields / metric definitions | [`en/docs/data-specs/trace-span-spec.md`](en/docs/data-specs/trace-span-spec.md) · [`en/docs/data-specs/metrics.md`](en/docs/data-specs/metrics.md) |
| Integrate a specific framework or tool | [`en/docs/integrations/`](en/docs/integrations/) |
| Use AI for onboarding or querying | [`en/docs/guides/ai-usage-map.md`](en/docs/guides/ai-usage-map.md) |
| Curate evaluation samples with datasets | [`en/docs/guides/datasets.md`](en/docs/guides/datasets.md) |
| Manage applications via API | [`en/docs/api/README.md`](en/docs/api/README.md) |
| Troubleshoot problems | [`en/docs/guides/troubleshooting.md`](en/docs/guides/troubleshooting.md) |
| Validate payloads / browse sample data | [`scripts/validate-trace.py`](scripts/validate-trace.py) · [`schemas/trace-span.schema.json`](schemas/trace-span.schema.json) · [`examples/traces/`](examples/traces/) |
| Check rate, pagination, size and retention limits | [`docs/overview/limits-and-quotas.md`](docs/overview/limits-and-quotas.md) |
| Grab a ready-made SQL query | [`queries/README.md`](queries/README.md) |
| Browse examples (English index) | [`examples/README.en.md`](examples/README.en.md) |

See the full navigation in [`en/docs/index.md`](en/docs/index.md). AI tools should start with [`AGENTS.md`](AGENTS.md) (routes by task, Chinese) / [`llms.txt`](llms.txt), or [`en/llms.txt`](en/llms.txt) (English).

> The full documentation set is available in both Chinese (`docs/`) and English (`en/docs/`). Chinese remains the default entry point.

## Repository layout

```
.
├── README.md            # Product and repository overview (Chinese, default)
├── README.en.md         # Product and repository overview (English)
├── AGENTS.md            # Usage notes for AI agents
├── llms.txt             # LLM document index (Chinese)
├── llms-full.txt        # Full text of all Chinese documents
├── CHANGELOG.md         # Change log
├── CONTRIBUTING.md      # Contribution guide
├── CODE_OF_CONDUCT.md   # Code of conduct
├── SECURITY.md          # Security and reporting notes
├── schemas/             # JSON Schema (machine-readable field contracts)
├── queries/             # Ready-to-run SQL templates, one question per file
├── examples/
│   ├── traces/          # Sanitized sample data (entry/agent/step/chat/tool)
│   ├── python/          # Runnable Python integration examples
│   ├── go/              # Runnable Go integration examples
│   ├── java/            # Spring AI / AgentScope Java integration examples
│   └── agent-tools/     # OpenCode / OpenClaw and other local-agent installs
├── scripts/             # Build and validation scripts
├── .github/             # CI and issue templates
└── docs/
    ├── overview/        # Product overview, core concepts, console
    ├── getting-started/ # Quickstart, authentication and permissions
    ├── data-specs/      # Trace/Span field specs, metric definitions
    ├── integrations/    # Per-integration guides
    ├── guides/          # Query analysis, troubleshooting
    └── api/             # Agent application management API reference
└── en/                  # English mirror of the docs/ set (en/docs, en/llms.txt)
```

## Conventions

- Keys, tokens, UINs, and topic IDs in the docs use the placeholders `<ApiKey>`, `<SecretId>`, `<SecretKey>`, `<UIN>`, and `<TopicId>`. The repository contains **no real credentials**.
- Field specs and metric definitions match the actual stored format in production; SQL examples can run directly in the query console.
- Documentation is available in Chinese (`docs/`) and English (`en/docs/`); Chinese is the default entry point.

## Validation & CI

```bash
bash scripts/build-llms.sh          # rebuild llms-full.txt
python scripts/check-links.py       # check internal relative links
python scripts/validate-samples.py  # validate sample data (requires pip install jsonschema)
```

`.github/workflows/ci.yml` runs the above checks on push and pull requests.

## License

This repository is licensed under the [Apache License 2.0](LICENSE).
