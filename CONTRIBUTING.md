# 贡献指南

欢迎参与 AgentObs 文档仓库的贡献。本仓库既服务人类读者，也服务 AI 工具，请遵循以下约定。

## 你可以贡献什么

- 修正文档错误、更新字段口径、补充接入示例。
- 新增/修正数据样例（`examples/traces/`）与 JSON Schema（`schemas/`）。
- 提 issue：文档错误、字段缺失、接入问题、产品建议。

## 提交前自检

1. 文档结论先行，正文使用中文；文件名/目录用英文小写 + 连字符。
2. 凭证一律用 `<SecretId>`、`<SecretKey>`、`<UIN>`、`<TopicId>` 占位，不得写入真实密钥。
3. 改字段后同步更新 `schemas/trace-span.schema.json` 与 `examples/traces/`。
4. 新增/移动文档后更新 `docs/index.md` 与 `llms.txt`。
5. 运行以下检查：

```bash
bash scripts/build-llms.sh      # 重建 llms-full.txt
python scripts/check-links.py   # 检查内部链接（可选：pip install jsonschema）
python scripts/validate-samples.py
```

## 提交规范

- 分支从 `master` 拉出，提交信息用 `docs:` / `fix:` / `feat:` 前缀。
- 通过 Pull Request 合入，至少需要一次 review。

## 许可证

在正式对外发布前，请勿将本仓库内容用于对外传播。
