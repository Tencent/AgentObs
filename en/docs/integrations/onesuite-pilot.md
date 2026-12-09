# Agent tool integration (onesuite-pilot)

> Explains how to use onesuite-pilot to report sessions, model calls, and tool calls from local coding agents (CodeBuddy, WorkBuddy, Claude Code, OpenCode, etc.) to the log topic.

## Key takeaways

1. onesuite-pilot is a user-level resident collector: on install it injects Hooks or plugins into each agent; the agent writes local JSONL at runtime; the collector reads it, assembles `entry → agent → step → chat / tool` traces, and reports them to the log topic.
2. `--agents` is optional; without it, every agent detected on the machine is enabled. When set, it must use comma-separated ids from `agents.d`; a **wrong id does not error, but that agent is not enabled**.
3. After installation, **fully restart the IDE / CLI** (Claude Code also needs a new terminal), start a new session and send two messages, then run `onesuite-pilot status` after about 1 minute to confirm "reporting normal".
4. Authentication supports API Key (recommended, `--cls-api-key`), SecretId/SecretKey, and anonymous upload (UIN), with priority API Key > SecretId/SecretKey > UIN.
5. DeepSeek Harness does not go through onesuite-pilot; use the DSH plugin instead.

## 1. Supported agents

Agent tools exposed on the page and `--agents` values:

| Page option | `--agents` value |
|---|---|
| CodeBuddy | `codebuddy` |
| WorkBuddy | `workbuddy` |
| Claude Code | `claude-code` |
| Codex | `codex` |
| Cursor | `cursor` |
| MiMo Code | `mimo-code` |
| Pi Coding Agent | `pi-coding-agent` |
| OpenCode | `opencode` |
| OpenClaw | `openclaw` |
| Hermes Agent | `hermes` |

## 2. Installation

1. In the console "Quick onboarding", choose the agent tool and generate the install command.
2. Run `installer.sh` on macOS/Linux or `installer.ps1` on Windows.
3. Pass credentials via args or environment variables:

```bash
# API Key (recommended)
--cls-api-key '<ApiKey>' --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' --cls-topic-id '<TopicId>'

# SecretId/SecretKey
--cls-secret-id '<SecretId>' --cls-secret-key '<SecretKey>' --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' --cls-topic-id '<TopicId>'

# anonymous upload (topic needs anonymous upload enabled)
--cls-uin '<UIN>' --cls-endpoint 'ap-guangzhou.cls.tencentcs.com' --cls-topic-id '<TopicId>'
```

On Windows PowerShell the equivalents are `-ClsApiKey` / `-ClsSecretId` / `-ClsSecretKey` / `-ClsUin`. When several credentials are passed, precedence is `API Key > SecretId/SecretKey > UIN`. Existing installs need no reinstall: in `~/.onesuite-pilot/config.json`, replace `secretId` / `secretKey` (or `uin`) under `flushers.cls` with `"apiKey": "<ApiKey>"`, then run `onesuite-pilot restart`.

4. Fully restart the IDE / CLI, start a new session and send two messages, then run `onesuite-pilot status` after about 1 minute.

## 3. Common commands

```bash
onesuite-pilot status    # view collector status
onesuite-pilot info      # view version and effective config
onesuite-pilot doctor    # diagnose anomalies
```

## 4. Verification

1. Trigger a session containing model and tool calls.
2. In the console "Traces", view the latest Trace; it should contain ENTRY, AGENT, STEP, CHAT, TOOL.

## 5. FAQ

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | Installed but no data | IDE/CLI not restarted | Fully quit and restart, then start a new session and send messages |
| 2 | All agents `enabled:false` | `--agents` value doesn't match ids | Use exact ids |
| 3 | Anonymous upload installed but no data | Command missing UIN, or topic has anonymous upload disabled | Add UIN; enable anonymous upload |
| 4 | Trace latency too short, tokens only first round | Old collector splits across batches | Upgrade to a newer version |

## 6. Permissions

Writing the target topic requires `cls:pushLog`. Use a CAM sub-account key authorized only on that topic. See [`../getting-started/auth-and-access.md`](../getting-started/auth-and-access.md).
