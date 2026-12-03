# AgentObs · Tencent Cloud Agent Observability

> A Tencent Cloud observability product for AI agents. It captures every session, every reasoning turn, and every model or tool call to answer: "Did the AI get it right, where is it slow, and where do the tokens go?"

[English](README.en.md) | [简体中文](README.md)

Console: [Agent Observability console](https://console.cloud.tencent.com/cls/agent/observe).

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
| Understand positioning and core concepts | [`docs/overview/what-is-agentobs.md`](docs/overview/what-is-agentobs.md) |
| See product updates and announcements | [`docs/announcements.md`](docs/announcements.md) |
| Understand benefits and use cases | [`docs/overview/benefits-and-scenarios.md`](docs/overview/benefits-and-scenarios.md) |
| Learn the object model and Span types | [`docs/overview/core-concepts.md`](docs/overview/core-concepts.md) |
| Start integrating (choosing + quickstart) | [`docs/getting-started/quickstart.md`](docs/getting-started/quickstart.md) |
| Configure credentials and permissions | [`docs/getting-started/auth-and-access.md`](docs/getting-started/auth-and-access.md) |
| Look up fields / metric definitions | [`docs/data-specs/trace-span-spec.md`](docs/data-specs/trace-span-spec.md) · [`docs/data-specs/metrics.md`](docs/data-specs/metrics.md) |
| Integrate a specific framework or tool | [`docs/integrations/`](docs/integrations/) |
| Curate evaluation samples with datasets | [`docs/guides/datasets.md`](docs/guides/datasets.md) |
| Troubleshoot problems | [`docs/guides/troubleshooting.md`](docs/guides/troubleshooting.md) |
| Validate payloads / browse sample data | [`schemas/trace-span.schema.json`](schemas/trace-span.schema.json) · [`examples/traces/`](examples/traces/) |

See the full navigation in [`docs/index.md`](docs/index.md). AI tools should start with [`llms.txt`](llms.txt) / [`AGENTS.md`](AGENTS.md).

> Note: the detailed docs under `docs/` are currently written in Chinese. This README is the English entry point.

## Repository layout

```
.
├── README.md            # Product and repository overview (Chinese)
├── README.en.md         # Product and repository overview (English)
├── AGENTS.md            # Usage notes for AI agents
├── llms.txt             # LLM document index (llmstxt.org spec)
├── llms-full.txt        # Full text of all documents
├── CHANGELOG.md         # Change log
├── CONTRIBUTING.md      # Contribution guide
├── CODE_OF_CONDUCT.md   # Code of conduct
├── SECURITY.md          # Security and reporting notes
├── schemas/             # JSON Schema (machine-readable field contracts)
├── examples/
│   ├── traces/          # Sanitized sample data (entry/agent/step/chat/tool)
│   ├── python/          # Runnable Python integration examples
│   └── go/              # Runnable Go integration examples
├── scripts/             # Build and validation scripts
├── .github/             # CI and issue templates
└── docs/
    ├── overview/        # Product overview, core concepts, console
    ├── getting-started/ # Quickstart, authentication and permissions
    ├── data-specs/      # Trace/Span field specs, metric definitions
    ├── integrations/    # Per-integration guides
    └── guides/          # Query analysis, troubleshooting
```

## Conventions

- Keys, tokens, UINs, and topic IDs in the docs use the placeholders `<SecretId>`, `<SecretKey>`, `<UIN>`, and `<TopicId>`. The repository contains **no real credentials**.
- Field specs and metric definitions match the actual stored format in production; SQL examples can run directly in the query console.
- Documentation is primarily in Chinese; the English version of this README is the current English entry point.

## Validation & CI

```bash
bash scripts/build-llms.sh          # rebuild llms-full.txt
python scripts/check-links.py       # check internal relative links
python scripts/validate-samples.py  # validate sample data (requires pip install jsonschema)
```

`.github/workflows/ci.yml` runs the above checks on push and pull requests.

## License

The license for this documentation repository, and whether the source will be open, is still under review. Do not distribute the contents of this repository publicly before formal release.
