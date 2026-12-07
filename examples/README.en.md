# Examples and Sample Data

[简体中文](README.md) | English

This directory holds two kinds of content:

- `traces/` — desensitized span samples (single spans and a full trace). Use them to understand field structure, test parsing logic, or validate integration output.
- `python/`, `go/`, `java/` — integration example code. Runnability is listed in the table below.
- `agent-tools/` — install and verification commands for local coding agents (OpenCode, OpenClaw, and others).

## Integration examples

The `Status` column decides whether an AI can copy the code as a template:

- **Runnable** — dependencies are complete; fill in credentials and it produces data.
- **Needs internal artifact repo** — code is complete, but dependencies are not on a public repository and the repository URL must be replaced before building.
- **Skeleton** — shows only initialization and instrumentation points; business construction must be completed for your framework version.
- **Snippet** — paste into an existing project; cannot compile standalone.

| Example | Status | Description | What you should see |
|---|---|---|---|
| `python/langchain` | Runnable | LangChain/LangGraph SDK, covers tool calls and ReAct rounds | entry + agent + step + chat + tool |
| `python/python-agent` | Runnable | Non-intrusive probe (`agentobs-instrument`), covers a LangGraph agent | entry + agent + step + chat + tool |
| `python/openai-agents` | Runnable | OpenAI Agents SDK, covers tool calls | entry + agent + chat + tool |
| `python/langfuse` | Runnable | Langfuse instrumentation + direct OTLP upload | entry + agent + chat |
| `python/openai-sdk` | Runnable | Native OpenAI SDK + Python probe (non-intrusive) | entry + chat |
| `python/agent-application` | Runnable | Application management API lifecycle (create / describe / modify / delete) | An application appears in the console, then is deleted |
| `python/agentscope` | Skeleton | AgentScope Python SDK instrumentation points | Data appears only after you complete the agent construction |
| `go/eino` | Runnable | Eino SDK (ADK agent) with a built-in stub model; runs offline | entry + agent + step + chat |
| `go/trpc-agent-go` | Snippet | trpc-agent-go OTLP/HTTP upload helper | Data appears only after pasting into a project |
| `java/spring-ai` | Needs internal artifact repo | Spring AI SDK, Spring Boot application | entry + chat |
| `java/agentscope` | Skeleton | AgentScope Java SDK instrumentation points | Data appears only after completing model/toolkit |
| `agent-tools` | Command snippets | Install and verification for local agents such as OpenCode and OpenClaw | The local agent produces real sessions |

After running any example, hand the exported spans to the validator to confirm the structure:

```bash
python scripts/validate-trace.py trace-export.json
```

Without real data, validate the toolchain against the full sample trace first:

```bash
python scripts/validate-trace.py examples/traces/full-trace.json
```

## About the sample data

`traces/*.json` files are **decoded semantic structures** (`attribute` and `resource` are objects). In raw logs these two fields are JSON strings, so decode before reading:

```sql
-- attribute is a string in raw logs
* | SELECT json_extract_scalar(attribute, '$."gen_ai.request.model"') AS model LIMIT 10
```

The samples pair with `schemas/trace-span.schema.json` and can be checked with `scripts/validate-samples.py`.

## Validating samples

```bash
pip install jsonschema
python scripts/validate-samples.py
```

Each sample in `traces/` is validated against the schema and against the semantic rules in `docs/data-specs/trace-span-spec.md`.

## Related

- Data specification: [`docs/data-specs/trace-span-spec.md`](../docs/data-specs/trace-span-spec.md)
- Query templates: [`queries/README.md`](../queries/README.md)
- Integration guides: [`docs/integrations/`](../docs/integrations/)
- Chinese index: [`README.md`](README.md)
