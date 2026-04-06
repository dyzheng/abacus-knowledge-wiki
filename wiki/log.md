# ABACUS Knowledge Wiki 操作日志

> 所有 Ingest、Query、Lint 操作的记录

---

## [2026-04-06 22:00] init | 项目初始化

**操作**: 创建知识库骨架

**内容**:
- 创建三层目录结构
- 创建 wiki/index.md 索引
- 创建本日志文件
- 创建 schema/AGENTS.md 配置
- 创建 knowledge_wiki.py 客户端库

**影响页面**:
- README.md (新建)
- QUICKSTART.md (新建)
- wiki/index.md (新建)
- wiki/log.md (新建)
- schema/AGENTS.md (新建)
- schema/parameter-template.md (新建)
- schema/element-template.md (新建)
- schema/failure-template.md (新建)
- knowledge_wiki.py (新建)

**来源**: 无

**状态**: ✅ 完成

---

## [2026-04-06 22:10] ingest | ABACUS 官方 INPUT 参数文档

**操作**: 摄入 ABACUS 官方 INPUT 参数文档（通过网络搜索）

**内容**:
- 从 abacus.deepmodeling.com 获取参数说明
- 提取核心参数：ecutwfc, scf_nmax, mixing_beta

**影响页面**:
- wiki/sources/abacus-docs-input-main.md (新建)
- wiki/concepts/parameters/ecutwfc.md (新建)
- wiki/concepts/parameters/scf_nmax.md (新建)
- wiki/concepts/parameters/mixing_beta.md (新建)

**来源**: Tavily 搜索结果

**状态**: ✅ 完成

---

## [2026-04-06 22:15] ingest | Fe 元素特性

**操作**: 摄入铁元素的参数推荐

**内容**:
- SCF/弛豫参数推荐
- 磁性设置
- 赝势选择

**影响页面**:
- wiki/entities/elements/Fe.md (新建)

**来源**: ABACUS 文档 + 实际案例

**状态**: ✅ 完成

---

## [2026-04-06 22:18] ingest | SCF 不收敛失败模式

**操作**: 摄入常见失败模式：SCF 不收敛

**内容**:
- 症状描述
- 可能原因
- 解决方案（4种）
- 参数调整决策树

**影响页面**:
- wiki/failures/scf-not-converged.md (新建)

**来源**: ABACUS 文档 + 实际经验

**状态**: ✅ 完成

---

## [2026-04-06 22:20] ingest | Fe₂O₃ 弛豫案例

**操作**: 摄入 Fe₂O₃ 弛豫计算案例

**内容**:
- 完整 INPUT 文件
- 参数分析
- 经验总结

**影响页面**:
- raw/cases/successful/case-Fe2O3-relax-001.md (新建)

**来源**: abacus-skill-iteration/demo-case/

**状态**: ✅ 完成

---

## [2026-04-06 22:22] update | 更新索引

**操作**: 更新 wiki/index.md 索引

**内容**:
- 更新参数索引（3个参数）
- 更新元素索引（Fe）
- 更新失败模式索引（scf-not-converged）
- 更新统计信息

**影响页面**:
- wiki/index.md (更新)

**来源**: 本次摄入操作

**状态**: ✅ 完成

---

## 统计

| 类别 | 数量 |
|------|------|
| **Ingest 操作** | 5 |
| **Update 操作** | 1 |
| **创建页面** | 7 |
| **来源文档** | 1 |

---

## 待完成

| 操作 | 优先级 | 状态 |
|------|--------|------|
| 添加 ABACUS 源码 submodule | P0 | ⏳ 网络受限 |
| 摄入 Si 元素特性 | P1 | ⏳ 待执行 |
| 摄入 Cu 元素特性 | P1 | ⏳ 待执行 |
| 摄入更多参数（kpoints 等） | P1 | ⏳ 待执行 |
| 执行 Lint 检查 | P2 | ⏳ 每周执行 |

---

*Last updated: 2026-04-06 22:22*