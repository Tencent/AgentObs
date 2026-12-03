# Agent Observability Skill (tencentcloud-agentobs-skill)

> Explains the positioning, capabilities, installation, and usage of the "Tencent Cloud Agent Observability Skill". The Skill targets developers working in AI coding assistants, completing "integration + validation + analysis" via natural language.

## Key takeaways

1. `tencentcloud-agentobs-skill` is an orchestration Skill for "integration + validation + analysis", onboarding framework SDKs, local coding agents (onesuite-pilot), and DeepSeek Harness into Agent Observability, then querying and analyzing via SearchLog.
2. The single success criterion: a real Trace for this run is found via SearchLog, and topic, parent-child structure, identity, and time window all pass validation.
3. Credentials are configured only via environment variables or a Skill-specific credential file; keys are never sent in conversation.
4. Interaction principles: read-only identification first, check existing integrations before creating resources; ask only one blocking question at a time.
5. The Skill source is Apache-2.0 licensed.

## 1. Positioning

The Skill targets developers working in AI coding assistants (WorkBuddy, CodeBuddy, Claude Code, Codex, etc.) and solves two stages:

| Stage | Problem solved | Result |
|---|---|---|
| Integration & validation | Identify the project or local agent, check credentials and environment, prepare logset/application/topic, complete SDK/Hook/plugin configuration | SearchLog finds one structurally complete real Trace |
| Read-only analysis | Analyze errors, slow traces, tokens, user and session quality | Conclusions with time range, query conventions, and TraceID evidence |

## 2. Integration matrix

| Type | Method | Description |
|---|---|---|
| Code SDK | Langfuse (Python/TypeScript) | Standard OTLP/HTTP exporter |
| Code SDK | OpenAI Agents SDK, AgentScope (Python/Java), Spring AI, LangChain/LangGraph, Eino | `tencentcloud-agentobs-sdk-*` |
| Local agent | CodeBuddy, WorkBuddy, Claude Code, Codex, Cursor, OpenCode, MiMo Code, OpenClaw, Pi Coding Agent, Hermes Agent, etc. | onesuite-pilot user-level service + Hook/plugin |
| DSH | DeepSeek Harness CLI | npm plugin `tencentcloud-agentobs-sdk-dsh` direct export |

## 3. Installation

1. Install from SkillHub: `https://skillhub.cn/skills/tencentcloud-agentobs-skill`.
2. Or place the repo in the client's Skill directory (e.g. `~/.workbuddy/skills/tencentcloud-agentobs-skill`).
3. Describe the need directly in conversation, for example:

```text
Onboard this LangChain project into Tencent Cloud Agent Observability, Guangzhou region.
```

```text
Analyze this agent's errors, slow traces, and token consumption over the last hour.
```

## 4. Runtime dependencies

| Dependency | Requirement |
|---|---|
| Skill itself | Python 3.9+; install `tencentcloud-sdk-python-common`, `-cls`, `-sts` as needed when calling cloud APIs |
| Langfuse | Python: `langfuse==3.15.0`; Node: `@langfuse/*@6.1.1` |
| Java SDK | JDK 17+ |
| Eino | Go 1.23+, Eino v0.9.x |
| DSH | Node.js 22+ |

## 5. Credential configuration

- Use a CAM sub-account SecretId/SecretKey with minimum required permissions; do not send them in chat.
- Desktop agents use the Skill-specific credential file `<Skill directory>/.credentials/credentials.env`, allowing only two entries:

```dotenv
TENCENTCLOUD_SECRET_ID=<SecretId>
TENCENTCLOUD_SECRET_KEY=<SecretKey>
```

- macOS/Linux permissions `0600` or `0400`; Windows restricts the ACL to the current user, SYSTEM, and Administrators.
- `TENCENTCLOUD_TOKEN` is requested only when the user explicitly uses temporary credentials.

## 6. Workflow (user perspective)

| Step | What the Skill does | What the user does |
|---|---|---|
| 1. Target identification | Determine task mode, integration target, Region; return only the next step | None |
| 2. Existing-integration check | Diagnose existing local integrations | If Region conflicts, choose validate or migrate |
| 3. Credentials & environment | Check credentials and environment | Create the credential file when missing |
| 4. Resource plan | Show app name, logset, reuse/create actions | Confirm execution |
| 5. Local integration | Execute installation/instrumentation by method | Run the install script and enter the key |
| 6. Wait & test | Report "config complete, Trace not yet verified" | Start a new session to produce a real call |
| 7. Trace verification | Validate topic, structure, identity, time | None |
| 8. Close-out | Output the result card and console link | Continue asking analysis questions |

## 7. Result states

| State | Meaning |
|---|---|
| Resources ready | Logset, application, topic reused or created |
| Config complete | SDK instrumentation, Hook, plugin, config written |
| Trace arrived | SearchLog found this run's Trace |
| Verified | Structure, identity, topic, time all pass |

When the Trace arrives but model, token, session, etc. are missing, return "partially verified" and list the missing fields.
