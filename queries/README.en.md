# SQL templates

> Paste-ready analysis statements for the console **Search & Analysis** page. Each file answers one question; the header comment states its purpose, metric definition, and required fields.

## Question → file

| I want to know | File |
|---|---|
| Whether data is flowing in | [`01-latest-traces.sql`](01-latest-traces.sql) |
| How many requests there were in a period | [`02-request-count.sql`](02-request-count.sql) |
| Which requests failed | [`03-error-requests.sql`](03-error-requests.sql) |
| The raw Root Spans | [`04-root-spans.sql`](04-root-spans.sql) |
| Which sessions exist and how long each lasted | [`05-session-list.sql`](05-session-list.sql) |
| How the total Token usage breaks down | [`06-token-breakdown.sql`](06-token-breakdown.sql) |
| Which model consumes the most Tokens | [`07-tokens-by-model.sql`](07-tokens-by-model.sql) |
| How much it cost | [`08-cost-by-model.sql`](08-cost-by-model.sql) |
| Time to first token (TTFT) | [`09-ttft-by-model.sql`](09-ttft-by-model.sql) |
| Which step is erroring | [`10-errors-by-span.sql`](10-errors-by-span.sql) |
| Calls that "look successful" but actually failed | [`11-model-errors-finish-reasons.sql`](11-model-errors-finish-reasons.sql) |
| Which tool is the least stable | [`12-tool-calls.sql`](12-tool-calls.sql) |
| Which conversation got stuck in a loop | [`13-react-rounds.sql`](13-react-rounds.sql) |
| How to read a value out of `attribute` | [`14-attribute-decode.sql`](14-attribute-decode.sql) |

The full metric definitions live in [`docs/data-specs/metrics.md`](../docs/data-specs/metrics.md) and [`docs/guides/query-and-analysis.md`](../docs/guides/query-and-analysis.md). This directory only holds executable statements.

## Prerequisites

- Run statements in the console **Search & Analysis** page. Leave the search box empty or set it to `*`, and paste the part after `|` into the analysis box.
- Field names are case-sensitive. `traceID`, `spanID`, `parentSpanID`, `duration`, and `statusCode` are top-level; business semantics live inside `attribute`.
- With a JSON sub-field index, use the quoted form such as `"attribute.gen_ai.span.kind"`; without one, use the `json_extract_scalar` approach from [`14-attribute-decode.sql`](14-attribute-decode.sql).
- Numeric fields may be empty or of the wrong type; wrap them with `try(CAST(... AS bigint))` so a single bad value does not fail the whole statement.
- Unit prices in the cost query are examples; replace them with your real prices from console **System settings → Cost estimation** before production use.

## Three rules when editing statements

1. **Request metrics use only Root Spans**: `WHERE "parentSpanID" = ''`, then `COUNT(DISTINCT traceID)`.
2. **Token metrics count only chat Spans and dedupe by `spanID`**: the `usage` on an agent Span is an aggregate; adding it to chat doubles the count.
3. **Error detection has two tracks**: `statusCode IN ('ERROR','2')`, or `finish_reasons` containing `error` / `aborted`. `length` means truncation and is not an error.

## Validation

After adding or editing a statement, run the structure and link checks:

```bash
python scripts/check-links.py
```
