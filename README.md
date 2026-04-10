# ABACUS Knowledge Wiki

> 基于 LLM Wiki 架构的 ABACUS 知识库

---

## 项目概述

本知识库采用 Karpathy 的 LLM Wiki 模式，从 ABACUS 源码和相关文档中提取、整合、维护 DFT 计算知识。

### 核心价值

| 传统方式 | LLM Wiki 方式 |
|---------|--------------|
| 硬编码规则，无来源 | 从源码提取，可追溯 |
| 无知识积累 | 知识编译一次，持续更新 |
| 无 Cross-references | 自动建立参数关联 |
| 无矛盾检测 | Lint 自动检测 |

---

## 三层架构

```
raw/           → Layer 1: ABACUS 源码、论文、案例（不可修改）
wiki/          → Layer 2: OpenClaw 维护的知识库
schema/        → Layer 3: 知识提取规范（AGENTS.md）
```

---

## 回答规范

> **精简 + 精确** — 这是知识库查询的核心要求

### 原则

1. **精简**：只回答用户问的内容，不扩展不堆砌
2. **精确**：引用知识库中的具体来源，确保可追溯
3. **聚焦**：一次回答解决一个核心问题

### 错误示范

```
用户问：串行版 MPI 宏兼容性检查点？

错误回答：
- 编译选项覆盖问题（表格）← 用户没问
- GPU 宏检查 ← 用户没问
- Check List（10条）← 太多
- CI 测试建议 ← 用户没问
```

### 正确示范

```
用户问：串行版 MPI 宏兼容性检查点？

正确回答：
1. MPI 调用是否有 #ifdef __MPI 保护
2. 无 MPI 时求解器是否正确 fallback 到 lapack
3. 并行数据分发逻辑是否一致

来源：wiki/synthesis/build-options-test-coverage.md
```

---

## 核心操作

### Ingest（摄入）

```bash
# 摄入 ABACUS 源码
「摄入 input_system.cpp」

# 摄入论文
「摄入 ecutwfc-choice.pdf」

# 摄入计算案例
# 自动从 abacus-skill-iteration 回流
```

### Query（查询）

```bash
# 查询参数规则
「查询 Fe 的 ecutwfc 推荐值」

# 查询失败诊断
「SCF 不收敛怎么办」
```

### Lint（健康检查）

```bash
# 每周执行
「Lint wiki」
```

---

## 知识统计

| 类别 | 数量 | 状态 |
|------|------|------|
| 参数定义 | 0 | ⏳ 待摄入 |
| 元素特性 | 0 | ⏳ 待摄入 |
| 最佳实践 | 0 | ⏳ 待摄入 |
| 失败模式 | 0 | ⏳ 待摄入 |

---

## 使用方式

### 与 abacus-skill-iteration 集成

```python
# skills/config-generator 使用知识库
from knowledge_wiki import WikiClient

wiki = WikiClient("/path/to/abacus-knowledge-wiki")
fe_params = wiki.query("entities/elements/Fe")
```

### 用 Obsidian 浏览

```bash
# 打开 wiki 目录
Open folder as vault → abacus-knowledge-wiki/wiki/
```

---

## 项目结构

```
abacus-knowledge-wiki/
├── raw/                    # 原始源文档
│   ├── abacus-source/      # ABACUS 源码 (git submodule)
│   ├── papers/             # 相关论文
│   ├── docs/               # ABACUS 文档
│   └── cases/              # 历史案例
├── wiki/                   # 知识库
│   ├── index.md            # 知识索引
│   ├── log.md              # 操作日志
│   ├── concepts/           # 概念页面
│   ├── entities/           # 实体页面
│   ├── synthesis/          # 最佳实践
│   ├── failures/           # 失败模式
│   └── sources/            # 来源摘要
├── schema/                 # 配置文件
│   └── AGENTS.md           # 知识提取规范
└── README.md               # 本文件
```

---

*Created: 2026-04-06*
*Architecture: LLM Wiki Pattern (Karpathy)*