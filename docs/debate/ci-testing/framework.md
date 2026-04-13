# CI 测试方案多角色辩论框架

## 辩题：LLM Wiki CI 测试架构分层

| 方案 | 描述 |
|------|------|
| S1 | 三层：Structure + Consistency + Quality |
| S2 | 五层：Structure + Consistency + Drift + Traceability + Quality |
| S3 | 七层：更细粒度 |

## 角色

| 角色 | 核心关注 | 搜索关键词 |
|------|---------|-----------|
| A: CI/CD 工程师 | 维护成本、CI 时间 | pipeline maintenance overhead |
| B: ABACUS 开发者 | 知识不被误导 | code documentation drift detection |
| C: 知识维护者 | 日常操作流畅 | wiki maintenance workflow |
| D: 可扩展架构师 | 未来加测试不痛苦 | test framework extensibility patterns |
| E: LLM 成本审查 | token 消耗可控 | LLM API evaluation cost |

## 研究文件

- A → ci-testing-research-A-ci-engineer.md
- B → ci-testing-research-B-abacus-dev.md
- C → ci-testing-research-C-wiki-maintainer.md
- D → ci-testing-research-D-architect.md
- E → ci-testing-research-E-llm-cost.md
