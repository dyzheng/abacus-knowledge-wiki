# CI 测试方案辩论记录

> 本文档记录辩论过程，仅供参考
> 辩论结论已整合到 ci-testing-design.md v2.0

---

## 辩题

LLM Wiki CI 测试架构分层方案：
- S1: 三层（Structure + Consistency + Quality）
- S2: 五层（Structure + Consistency + Drift + Traceability + Quality）
- S3: 七层（更细粒度）

---

## 角色

| 角色 | 核心关注 | 搜索关键词 |
|------|---------|-----------|
| A: CI/CD 工程师 | 维护成本、CI 时间 | pipeline maintenance overhead |
| B: ABACUS 开发者 | 知识不被误导 | code-doc drift detection |
| C: 知识维护者 | 日常操作流畅 | wiki ops workflow |
| D: 可扩展架构师 | 未来加测试不痛苦 | test framework extensibility |
| E: LLM 成本审查 | token 消耗可控 | LLM evaluation cost |

---

## R1 评分汇总

| 角色 | S1 | S2 | S3 | 核心立场 |
|------|----|----|----|---------|
| A: CI/CD 工程师 | 8/10 | 5/10 | 2/10 | 分层太多 = 维护成本高 |
| B: ABACUS 开发者 | 4/10 | 9/10 | 7/10 | Drift/Traceability 必须独立 |
| C: 知识维护者 | 6/10 | 8/10 | 5/10 | 五层但需明确触发时机 |
| D: 可扩展架构师 | 5/10 | 9/10 | 6/10 | 五层但需定义清晰协议 |
| E: LLM 成本审查 | 7/10 | 8/10 | 4/10 | L5 成本可控但需严格控制 |
| **平均** | **6.0/10** | **7.8/10** | **4.8/10** | |

---

## R2 质疑与共识

| 质疑者 | 被质疑者 | 质疑核心 | 回应核心 | 共识 |
|--------|---------|---------|---------|------|
| A → B | Drift+Traceability 能否合并？ | 方向不同，不应合并 | ✓ Drift 和 Traceability 方向不同 |
| D → E | L5 成本控制配置增加复杂性？ | 配置层独立，不增加复杂性 | ✓ 成本控制应该是配置 |
| C → A | 三层如何平衡快速反馈和漂移检测？ | L3 只在 Raw 更新时触发 | ✓ 触发时机设计是关键 |
| B → D | 五层协议增加扩展成本？ | 协议清晰反而降低扩展成本 | ✓ 协议清晰降低扩展成本 |

---

## R3 最终评分

| 角色 | S1 R1→R3 | S2 R1→R3 | S3 R1→R3 |
|------|---------|---------|---------|
| A | 8→6 ↓ | 5→7 ↑ | 2→3 ↑ |
| B | 4→3 ↓ | 9→9 → | 7→6 ↓ |
| C | 6→5 ↓ | 8→9 ↑ | 5→4 ↓ |
| D | 5→4 ↓ | 9→10 ↑ | 6→5 ↓ |
| E | 7→6 ↓ | 8→9 ↑ | 4→3 ↓ |
| **平均** | **6.0→5.6** ↓ | **7.8→8.6** ↑ | **4.8→4.2** ↓ |

**结论**：S2（五层）获得压倒性支持

---

## 最终共识

S2（五层）获胜，但每个角色有附加条件：

| 角色 | 附加条件 |
|------|---------|
| A | 触发时机表明确、每层独立仓库、配置文件化 |
| B | Drift 和 Traceability 必须独立存在 |
| C | 触发时机表明确，避免阻塞日常操作 |
| D | 协议清晰，每层实现 TestLayer 接口 |
| E | L5 成本配置明确，触发时机每周/Release |

---

## 研究文件

- ci-testing-research-A-ci-engineer.md
- ci-testing-research-B-abacus-dev.md
- ci-testing-research-C-wiki-maintainer.md
- ci-testing-research-D-architect.md
- ci-testing-research-E-llm-cost.md