# Agent 工具接入（容器环境）

> 将部署在 TKE 中的 AI Agent 通过 Onesuite-Pilot 接入。支持运行期接入（不改镜像）与镜像接入（改镜像）两种方式。

## 核心结论

1. 支持 CodeBuddy、WorkBuddy、DeepSeek Harness、Claude Code、Codex、MiMo Code、OpenClaw、Pi Coding Agent、Hermes Agent、Cursor、OpenCode。
2. 密钥通过 Kubernetes Secret 以环境变量注入，不写入镜像、配置文件或日志。
3. TKE 与主题同地域用内网 Endpoint `<region>.cls.tencentyun.com`，跨地域用公网 Endpoint。
4. 运行期接入不改镜像、启动约 90 秒；镜像接入改镜像、启动秒级，适合规模化生产。

## 两种方式

| 维度 | 运行期接入 | 镜像接入 |
|---|---|---|
| 是否修改镜像 | 否 | 是 |
| 启动耗时 | 约 90 秒 | 秒级 |
| 版本管理 | 安装源控制 | 镜像版本控制 |
| 运行期公网依赖 | 需要 | 不需要 |
| 升级方式 | 重启容器 | 重建镜像 |
| 适用阶段 | 接入与试点 | 规模化生产 |

## 前提条件

- 已创建 Agent 可观测应用，取得 Trace 主题 ID。
- Agent 已部署在 TKE，Kubernetes 1.24+，节点架构 AMD64。
- 容器以非 root 用户运行，具备可写数据目录。
- 不对外暴露 Agent 的未鉴权接口；有命令执行能力的接口（如 OpenCode HTTP）需加口令保护。

## 安装参数

```bash
curl -fsSL https://onesuite-pilot-1254077820.cos.ap-shanghai.myqcloud.com/onesuite-pilot/installer.sh | bash -s -- install \
  --cls-endpoint  "<region>.cls.tencentyun.com" \
  --cls-topic-id  "<TopicId>" \
  --cls-api-key   "<ApiKey>" \
  --user-id       "<UserId>" \
  --agents        opencode
```

| 参数 | 必填 | 说明 |
|---|---|---|
| `--cls-endpoint` | 是 | 地域接入点域名 |
| `--cls-topic-id` | 是 | 日志主题 ID |
| `--cls-api-key` | API Key 鉴权必填 | API Key 鉴权（推荐，优先级最高） |
| `--cls-secret-id` / `--cls-secret-key` | 强鉴权必填 | 最小权限密钥 |
| `--cls-uin` | 弱鉴权必填 | 账号 UIN，需开启主题匿名上传 |
| `--user-id` | 否 | 写入 `gen_ai.user.id`，按用户聚合的主维度 |
| `--user-name` | 否 | 写入 `gen_ai.user.name` |
| `--agent-alias` | 否 | 自定义 Agent 名称，统一写入 Agent 字段 |
| `--agents` | 否 | 逗号分隔的 Agent 标识，如 `opencode`；不填则自动探测 |
| `--data-dir` | 否 | 数据目录 |
| `--mirror` | 否 | npm 镜像，国内建议 `cn` |
| `--auto-update` | 否 | 自动升级 |
| `--skip-cls-check` | 否 | 跳过安装时连通性与鉴权校验 |

鉴权优先级：同时提供密钥对与 UIN 时以密钥对为准；仅 UIN 走弱鉴权；两者均缺则不启用上报。

## 运行期接入（不改镜像）

容器启动脚本按以下顺序执行：预置 Agent 配置 → 安装 Onesuite-Pilot 并注入插件 → 启动 Agent 服务。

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

Kubernetes Secret：

```bash
kubectl -n <Namespace> create secret generic cls-credential \
  --from-literal=apiKey='<ApiKey>'
```

Deployment 环境变量：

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

改用 SecretId/SecretKey 时，Secret 中存 `secretId` / `secretKey`，并改为注入 `ONESUITE_PILOT_CLS_SECRET_ID` / `ONESUITE_PILOT_CLS_SECRET_KEY`；两者都不设置时脚本回退为 `ONESUITE_PILOT_CLS_UIN` 匿名写入。

## 镜像接入（改镜像）

构建阶段只使用占位凭证，真实凭证运行期通过环境变量注入：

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

## 接入验证

1. 执行自检：

```bash
kubectl -n <Namespace> exec <Pod> -- \
  bash -c '$HOME/.local/bin/onesuite-pilot doctor'
```

2. 在 Agent 中发起一次包含模型或工具调用的会话。
3. 进入应用「调用链」，查看最新 Trace 是否包含 ENTRY、AGENT、STEP、CHAT、TOOL。

## 常见问题

| 现象 | 处理 |
|---|---|
| 安装成功但无数据 | 确认 `--agents` 与 Agent 标识一致，容器重启或重建后插件已注入 |
| 弱鉴权无数据 | 确认主题已开启匿名上传和 API/SDK 上传 |
| 上报 401 / 权限不足 | 检查密钥是否对目标主题有 `cls:pushLog` 权限 |
| 同地域延迟高 | 改用内网 Endpoint `<region>.cls.tencentyun.com` |
| 升级后配置丢失 | 重装会覆盖配置，仅全新部署时使用；常规变更改配置文件后 restart |

