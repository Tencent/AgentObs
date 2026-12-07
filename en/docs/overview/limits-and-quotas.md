# Limits and Quotas

> Rate, pagination, size and retention limits you will hit while onboarding or querying, with each number labeled as a server-side limit, an API parameter bound, or a client default.

## How to read this page

Three kinds of numbers mean very different things. Mixing them up leads to wrong capacity estimates:

| Kind | Meaning | Enforced by |
|---|---|---|
| Server-side limit | Exceeding it returns an error, throttles, or drops data | Service |
| API parameter bound | Valid range for a single call | Service-side validation |
| Client default | Truncation or buffer setting in an SDK or plugin, changeable | Your code |

This page only lists figures that have a source. **Items without a source are collected in the last section as "Unverified" — do not quote a specific number to a customer from them.**

## 1. API rate

| Target | Limit | Source |
|---|---|---|
| Agent application management API (Create / Describe / Modify / Delete) | 20 calls/sec by default | [`docs/api/README.md`](../api/README.md) |

Exceeding the rate returns a throttling error. Budget bulk application management at 20 calls/sec and retry with backoff.

## 2. API parameter bounds

### DescribeAgentApplications

| Parameter | Bound | Source |
|---|---|---|
| `Limit` | Default 20, maximum 100 | [`docs/api/describe-agent-applications.md`](../api/describe-agent-applications.md) |
| `Filters.N` | Up to 10 filters | Same |
| `Filters.N.Values.N` | Up to 10 values per filter | Same |

Paginate with `Offset + Limit` and keep `Limit` at or below 100. If you have more than 10 filters or 10 values, split the work into several calls — raising `Limit` does not work around it.

## 3. Payload size and fields

The server-side byte limit for a single log is not recorded in this repository; see "Unverified". The values below are **client defaults** — exceeding them truncates or skips data:

| Integration | Parameter | Default | Meaning | Source |
|---|---|---|---|---|
| Eino SDK | `MaxAttributeValueLength` | 256 KiB | Maximum length of one attribute value | [`docs/integrations/eino-sdk.md`](../integrations/eino-sdk.md) |
| Eino SDK | `MaxSpanAttributeBytes` | 1,000,000 bytes | Total attributes on one span | Same |
| Eino SDK | Either set to a negative value | Unlimited | Truncation disabled | Same |
| DeepSeek Harness plugin | `contentMaxChars` | 128000 | Maximum characters for one content attribute | [`docs/integrations/deepseek-harness.md`](../integrations/deepseek-harness.md) |

Prompts and tool results are the fields most likely to hit these caps. Raise the parameters when you need full text; keep the defaults when you only need metrics, since truncation does not affect token or latency fields.

## 4. Data retention

Trace data lives in the log topic bound to your application, and **retention follows the logset configuration of that topic**. It is not set separately on the Agent observability side.

- Where to view or change it: the configuration page of the corresponding logset in the console.
- After you stop delivery from a source, no new data is written and historical data is kept for its existing retention period. See [`docs/integrations/cloud-gateways.md`](../integrations/cloud-gateways.md).

This repository does not record a maximum number of days; see "Unverified".

## 5. Permissions

Writing requires only `cls:pushLog` on the target log topic. Create a separate CAM sub-account key scoped to that topic for each integration; do not reuse the root account key. See [`docs/getting-started/auth-and-access.md`](../getting-started/auth-and-access.md).

## 6. What happens when you exceed a limit

| Scenario | Symptom | What to do |
|---|---|---|
| Management API rate exceeded | Throttling error | Retry with backoff, lower concurrency |
| Application or resource quota exceeded | `LimitExceeded` | Remove unused applications, or raise the quota as the console indicates |
| Attribute value exceeds the client default | Field is truncated | Raise the SDK parameter |
| Field too long or wrong type | Write fails or field is missing | Validate the structure with `scripts/validate-trace.py` first |

## 7. Unverified (do not quote as fact)

The following have no citable source yet. When a customer asks, say "confirm against the console or a real test", or open a ticket:

- Byte limit for a single log record.
- Write QPS limit per application or per account.
- Maximum number of Agent applications per account.
- Maximum number of spans in one trace.
- Indexed field count and custom field count limits.
- Configurable range of logset retention.
- Capacity limits for datasets and evaluations.

When any of these becomes known, update this page and the quick-facts block in [`llms.txt`](../../llms.txt) together so the two stay consistent.
