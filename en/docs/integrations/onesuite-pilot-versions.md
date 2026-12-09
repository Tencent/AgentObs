# Onesuite-Pilot version notes

> Onesuite-Pilot version history. The current data model is identified by `cls.schema.version` (since v1.0.0).

## v1.2.x

| Version | Type | Description |
|---|---|---|
| v1.2.12 | Current, feature | Adds API Key reporting: install argument `--cls-api-key` / `-ClsApiKey`, config field `flushers.cls.apiKey`, precedence API Key > SecretId/SecretKey > UIN; refreshing the installer upgrades to this version |
| v1.2.11 | Feature, fix | Fixed DeepSeek Harness 0.2.x capture; added failed attempts, retries, whole-round failure, tool errors, latency, and TTFT; Spans add `cls.schema.version=v1.0.0` |
| v1.2.10 | Feature, optimization | Added OpenCode v2; optimized flush logic, fixed some child Span association mismatches |
| v1.2.9 | Fix | Fixed OpenClaw Span assembly and session Hook capture |
| v1.2.8 | Feature, optimization | Extended configurable masking with per-type rules; improved collector availability |
| v1.2.7 | Feature, fix | Added `agentAlias` config; Windows installer adds `-UserName`, `-AutoUpdate`; auto-completes missing `config.json` items; fixed `--mirror` and macOS status-bar startup |
| v1.2.4 | Fix | Fixed installer occasionally exiting on error when no npm mirror specified |
| v1.2.3 | Feature, fix | Installer adds `--mirror`; per-agent capture toggles; adds `debug.dumpClsSpans`; WorkBuddy adds error and intermediate-step messages; macOS status bar adds daily/weekly reports; fixed OpenCode, MiMo Code missing `span_id` and silent exit on credential validation failure |
| v1.2.2 | Feature, optimization | Added TClaude, TCodex; installer adds `--uin`; strips runtime context from input before reporting |

## v1.2.0 and earlier

| Version | Type | Description |
|---|---|---|
| v1.2.0 | Feature | Added DeepSeek Harness, Claude Code, Codex, MiMo Code, OpenClaw, Pi Coding Agent, Hermes Agent |
| v1.1.0 | Initial | First release, supports WorkBuddy, CodeBuddy; normalizes different agent native data into a unified GenAI event structure |

## Key notes

- `agentAlias`: once configured, `service.name`, `gen_ai.agent.type`, and other agent fields use this value uniformly, hiding the agent product identity.
- `debug.dumpClsSpans`: dumps reported Spans locally for troubleshooting.
- For routine config changes, edit the config file and run `onesuite-pilot restart`; do not reinstall, as reinstallation overwrites existing config.
