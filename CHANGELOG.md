# CHANGELOG

本文件记录文档仓库的变更。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)。

## [Unreleased]

### Added
- 新增 `MIGRATION.md`（内部迁移映射与对外边界说明）。
- `trace-span-spec.md` 增加「数据样例与 Schema」交叉引用。
- 新增 `schemas/trace-span.schema.json`（字段规范 JSON Schema）与 `examples/traces/` 脱敏数据样例。
- 新增 `examples/python/langchain/` 可运行接入示例。
- 新增 `scripts/validate-samples.py`、`scripts/check-links.py` 与 `.github/workflows/ci.yml`。
- 新增 `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md` 与 issue 模板。
- 初始化仓库骨架：`README.md`、`AGENTS.md`、`llms.txt`、`llms-full.txt`、`docs/index.md`。
- 新增产品总览、核心概念、控制台指南。
- 新增 Trace/Span 字段规范、指标口径与计算规则。
- 新增快速接入、鉴权与权限、各接入方式指南。
- 新增查询分析与问题排查指南。
