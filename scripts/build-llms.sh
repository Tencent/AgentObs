#!/usr/bin/env bash
# 生成 llms-full.txt：按固定顺序拼接所有文档正文。
set -euo pipefail
cd "$(dirname "$0")/.."

out="llms-full.txt"

{
  echo "# AgentObs（腾讯云 Agent 可观测）文档全文"
  echo
  echo "> 本文件由 scripts/build-llms.sh 自动生成，聚合了本仓库全部文档正文，供 LLM 一次性读取。"
  echo "> 索引见 llms.txt，仓库说明见 README.md。"
  echo

  for f in \
    "docs/announcements.md" \
    "docs/overview/what-is-agentobs.md" \
    "docs/overview/core-concepts.md" \
    "docs/overview/benefits-and-scenarios.md" \
    "docs/overview/console-guide.md" \
    "docs/overview/limits-and-quotas.md" \
    "docs/data-specs/trace-span-spec.md" \
    "docs/data-specs/trace-normalization.md" \
    "docs/data-specs/langfuse-field-spec.md" \
    "docs/data-specs/metrics.md" \
    "docs/getting-started/quickstart.md" \
    "docs/getting-started/auth-and-access.md" \
    "docs/integrations/onesuite-pilot.md" \
    "docs/integrations/onesuite-pilot-container.md" \
    "docs/integrations/onesuite-pilot-versions.md" \
    "docs/integrations/python-agent.md" \
    "docs/integrations/frameworks-sdk.md" \
    "docs/integrations/openai-agents-sdk.md" \
    "docs/integrations/langchain-sdk.md" \
    "docs/integrations/agentscope-sdk.md" \
    "docs/integrations/spring-ai-sdk.md" \
    "docs/integrations/eino-sdk.md" \
    "docs/integrations/trpc-agent-go.md" \
    "docs/integrations/langfuse-sdk.md" \
    "docs/integrations/deepseek-harness.md" \
    "docs/integrations/cloud-gateways.md" \
    "docs/integrations/agentobs-skill.md" \
    "docs/guides/query-and-analysis.md" \
    "docs/guides/datasets.md" \
    "docs/guides/ai-gateway-best-practice.md" \
    "docs/guides/clawpro-best-practice.md" \
    "docs/guides/ai-usage-map.md" \
    "docs/guides/ai-onboarding.md" \
    "docs/guides/troubleshooting.md" \
    "docs/api/README.md" \
    "docs/api/create-agent-application.md" \
    "docs/api/describe-agent-applications.md" \
    "docs/api/modify-agent-application.md" \
    "docs/api/delete-agent-application.md" \
    "docs/api/api-key.md" \
    "queries/README.md"; do
    echo
    echo "<!-- ===== $f ===== -->"
    echo
    cat "$f"
    echo
  done
} > "$out"

echo "generated $out: $(wc -l < "$out") lines"
