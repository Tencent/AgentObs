# Agent tool integration (container environment)

> Onboard AI agents deployed in TKE via Onesuite-Pilot. Supports runtime integration (no image changes) and image integration (image changes).

## Key takeaways

1. Supports CodeBuddy, WorkBuddy, DeepSeek Harness, Claude Code, Codex, MiMo Code, OpenClaw, Pi Coding Agent, Hermes Agent, Cursor, OpenCode.
2. Secrets are injected via Kubernetes Secret as environment variables, never written into the image, config files, or logs.
3. Same-region TKE uses the private endpoint `<region>.cls.tencentyun.com`; cross-region uses the public endpoint.
4. Runtime integration does not change the image and takes about 90 seconds to start; image integration changes the image and starts in seconds, suited for production at scale.

## Two methods

| Dimension | Runtime integration | Image integration |
|---|---|---|
| Image changes | No | Yes |
| Startup time | ~90 s | Seconds |
| Version management | Install source controlled | Image version controlled |
| Runtime public dependency | Required | Not required |
| Upgrade | Restart container | Rebuild image |
| Stage | Onboarding & pilot | Production at scale |

## Prerequisites

- An Agent Observability application exists with the Trace topic ID obtained.
- The agent is deployed in TKE, Kubernetes 1.24+, AMD64 nodes.
- The container runs as a non-root user with a writable data directory.
- Do not expose unauthenticated agent endpoints; endpoints with command execution (e.g. OpenCode HTTP) need password protection.

## Install parameters

```bash
curl -fsSL https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh | bash -s -- install \
  --cls-endpoint  "<region>.cls.tencentyun.com" \
  --cls-topic-id  "<TopicId>" \
  --cls-api-key   "<ApiKey>" \
  --user-id       "<UserId>" \
  --agents        opencode
```

| Arg | Required | Description |
|---|---|---|
| `--cls-endpoint` | yes | Region endpoint domain |
| `--cls-topic-id` | yes | Log topic ID |
| `--cls-api-key` | required for API Key auth | API Key auth (recommended, highest precedence) |
| `--cls-secret-id` / `--cls-secret-key` | required for strong auth | Least-privilege key |
| `--cls-uin` | required for weak auth | Account UIN; topic anonymous upload enabled |
| `--user-id` | no | Writes `gen_ai.user.id`, primary user-aggregation dimension |
| `--user-name` | no | Writes `gen_ai.user.name` |
| `--agent-alias` | no | Custom agent name, uniformly written to agent fields |
| `--agents` | no | Comma-separated agent identifiers, e.g. `opencode`; auto-detects when empty |
| `--data-dir` | no | Data directory |
| `--mirror` | no | npm mirror; `cn` recommended in mainland China |
| `--auto-update` | no | Auto-upgrade |
| `--skip-cls-check` | no | Skip connectivity and auth validation at install |

Auth priority: when both the key pair and UIN are provided, the key pair wins; UIN only means weak auth; neither means reporting disabled.

## Runtime integration (no image change)

The container start script runs: preset agent config → install Onesuite-Pilot and inject the plugin → start the agent service.

```bash
#!/usr/bin/env bash
set -uo pipefail

: "${HOME:=/home/appuser}"
PILOT_BIN="${HOME}/.local/bin/onesuite-pilot"
INSTALLER_URL="https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh"

mkdir -p "${HOME}/.config/opencode"
[ -f "${HOME}/.config/opencode/opencode.json" ] || echo '{}' > "${HOME}/.config/opencode/opencode.json"

install_pilot() {
  curl -fsSL --retry 3 --max-time 180 -o /tmp/installer.sh "${INSTALLER_URL}"
  local args=(
    --cls-endpoint "${ONESUITE_PILOT_CLS_ENDPOINT}"
    --cls-topic-id "${ONESUITE_PILOT_CLS_TOPIC_ID}"
    --user-id      "${ONESUITE_PILOT_USER_ID}"
    --agents opencode --lang en
  )
  if [ -n "${ONESUITE_PILOT_CLS_API_KEY:-}" ]; then
    args+=(--cls-api-key "${ONESUITE_PILOT_CLS_API_KEY}")
  elif [ -n "${ONESUITE_PILOT_CLS_SECRET_ID:-}" ]; then
    args+=(--cls-secret-id "${ONESUITE_PILOT_CLS_SECRET_ID}")
    args+=(--cls-secret-key "${ONESUITE_PILOT_CLS_SECRET_KEY}")
  else
    args+=(--cls-uin "${ONESUITE_PILOT_CLS_UIN}")
  fi
  bash /tmp/installer.sh install "${args[@]}" 2>&1 | tail -20
  rm -f /tmp/installer.sh
}

if [ -x "${PILOT_BIN}" ]; then
  "${PILOT_BIN}" start
else
  install_pilot
fi

"${PILOT_BIN}" doctor 2>&1 | tail -10

shutdown() {
  "${PILOT_BIN}" restart >/dev/null 2>&1
  sleep 3
  "${PILOT_BIN}" stop >/dev/null 2>&1
  [ -n "${OPENCODE_PID:-}" ] && kill -TERM "${OPENCODE_PID}" 2>/dev/null
  wait 2>/dev/null
  exit 0
}
trap shutdown SIGTERM SIGINT

opencode serve --port "${AGENT_PORT:-4096}" --hostname 0.0.0.0 &
OPENCODE_PID=$!
wait "${OPENCODE_PID}"
```

Kubernetes Secret:

```bash
kubectl -n <Namespace> create secret generic cls-credential \
  --from-literal=apiKey='<ApiKey>'
```

Deployment environment variables:

```yaml
env:
  - name: ONESUITE_PILOT_CLS_ENDPOINT
    value: "<region>.cls.tencentyun.com"
  - name: ONESUITE_PILOT_CLS_TOPIC_ID
    value: "<TopicId>"
  - name: ONESUITE_PILOT_USER_ID
    value: "<UserId>"
  - name: ONESUITE_PILOT_CLS_API_KEY
    valueFrom:
      secretKeyRef:
        name: cls-credential
        key: apiKey
```

To use SecretId/SecretKey instead, store `secretId` / `secretKey` in the Secret and inject `ONESUITE_PILOT_CLS_SECRET_ID` / `ONESUITE_PILOT_CLS_SECRET_KEY`; if neither is set, the script falls back to `ONESUITE_PILOT_CLS_UIN` anonymous writes.

## Image integration (image change)

Use placeholder credentials at build time; real credentials are injected at runtime via environment variables:

```dockerfile
FROM <YOUR_OPENCODE_BASE_IMAGE>

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

ENV HOME=/home/appuser
RUN mkdir -p /home/appuser && chown -R 1000:1000 /home/appuser
USER 1000
WORKDIR /home/appuser

ENV ONESUITE_PILOT_DATA_DIR=/home/appuser/.onesuite-pilot

RUN mkdir -p $HOME/.config/opencode \
 && echo '{}' > $HOME/.config/opencode/opencode.json

ARG INSTALLER_URL=https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh
RUN curl -fsSL --max-time 180 -o /tmp/installer.sh "${INSTALLER_URL}" \
 && bash /tmp/installer.sh install \
      --cls-endpoint "placeholder.cls.tencentcs.com" \
      --cls-topic-id "00000000-0000-0000-0000-000000000000" \
      --cls-uin      "0" \
      --user-id      "placeholder" \
      --data-dir     "${ONESUITE_PILOT_DATA_DIR}" \
      --agents opencode --lang en \
 && rm -f /tmp/installer.sh

RUN grep -q "plugin.mjs" $HOME/.config/opencode/opencode.json \
 && test -f ${ONESUITE_PILOT_DATA_DIR}/plugins/opencode/plugin.mjs

COPY --chown=1000:1000 entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
```

## Verification

1. Run a self-check:

```bash
kubectl -n <Namespace> exec <Pod> -- \
  bash -c '$HOME/.local/bin/onesuite-pilot doctor'
```

2. Start a session in the agent containing a model or tool call.
3. In the application "Traces", check whether the latest Trace contains ENTRY, AGENT, STEP, CHAT, TOOL.

## FAQ

| Symptom | Fix |
|---|---|
| Installed but no data | Confirm `--agents` matches the agent identifier and the plugin is injected after container restart/rebuild |
| Weak auth no data | Confirm the topic has anonymous upload and API/SDK upload enabled |
| 401 / insufficient permission | Check the key has `cls:pushLog` on the target topic |
| High same-region latency | Switch to the private endpoint `<region>.cls.tencentyun.com` |
| Config lost after upgrade | Reinstalling overwrites config; use only for fresh deployments; routine changes edit config then restart |
