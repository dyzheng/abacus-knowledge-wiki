# Wiki 目录重构方案：按可信度分层

> 目标：让用户一眼看出知识可信度，按置信度组织目录

---

## 设计原则

1. **可信度优先**：顶层目录体现 EXTRACTED / INFERRED / GUIDES
2. **功能归类**：同一类型内容放同一子目录
3. **向后兼容**：保留旧链接别名

---

## 新目录结构

```
wiki/
├── extracted/           # AST 提取、源码确定 (置信度 1.0)
│   ├── modules/         # 模块结构（module_base, module_cell...）
│   ├── parameters/      # 参数定义（AST 提取）
│   └── relations/       # 模块依赖、参数-模块关系
│
├── inferred/            # 分析推断 (置信度 0.7-0.9)
│   ├── deep-analysis/   # 深度分析（hamilt-lcao-deep, esolver-deep...）
│   ├── formulas/        # 数学公式推导
│   ├── debugging/       # 调试分析
│   └── dfpt/            # DFPT 理论推断
│
├── guides/              # 用户指南（实用性，非严格验证）
│   ├── user/            # 用户操作指南（calculation, modeling, md...）
│   ├── dev/             # 开发者指南（compile, code-check, standards...）
│   ├── best-practices/  # 最佳实践（metal-relax, magnetic-materials...）
│   └── troubleshooting/ # 问题排查（scf-not-converged, force-not-converged...）
│
├── cases/               # 计算案例
│   ├── examples/        # 成功案例
│   ├── failures/        # 失败案例分析
│   └── debugging/       # 调试案例
│
├── entities/            # 实体数据（元素、赝势）
│   ├── elements/
│   └── pseudopotentials/
│
├── meta/                # 元数据（不入 CI 测试）
│   ├── index.md         # 主索引
│   ├── log.md           # 维护日志
│   ├── knowledge-map.md # 知识导图
│   └── data/            # 统计数据
│   └── schema/          # 配置规范
│   └── tools/           # 工具文档
│
└── .file_index.json     # 链接索引
```

---

## 迁移映射

### sources/ → extracted/ + inferred/

| 原路径 | 新路径 | 置信度 |
|--------|--------|--------|
| `sources/abacus-module-*.md` | `extracted/modules/` | EXTRACTED |
| `sources/abacus-*-deep.md` | `inferred/deep-analysis/` | INFERRED |
| `sources/abacus-energy-formula.md` | `inferred/formulas/` | INFERRED |
| `sources/abacus-source-*.md` | `extracted/source-refs/` | EXTRACTED |

### synthesis/ → guides/

| 原路径 | 新路径 |
|--------|--------|
| `synthesis/*-guide-*.md` | `guides/user/` |
| `synthesis/compile-*.md` | `guides/dev/` |
| `synthesis/code-*.md` | `guides/dev/` |
| `synthesis/metal-relax.md` | `guides/best-practices/` |
| `synthesis/debug-*.md` | `guides/dev/checklists/` |

### debugging/ → guides/troubleshooting/

| 原路径 | 新路径 |
|--------|--------|
| `debugging/*.md` | `guides/troubleshooting/` |

### failures/ → cases/failures/

| 原路径 | 新路径 |
|--------|--------|
| `failures/*.md` | `cases/failures/` |

### development/, validation/ → guides/dev/

| 原路径 | 新路径 |
|--------|--------|
| `development/*.md` | `guides/dev/` |
| `validation/*.md` | `guides/dev/validation/` |

### parameters/ → extracted/parameters/

| 原路径 | 新路径 |
|--------|--------|
| `parameters/*.md` | `extracted/parameters/` |

### concepts/ → 按置信度拆分

| 原路径 | 新路径 | 判断标准 |
|--------|--------|----------|
| `concepts/parameters/*.md` | `extracted/parameters/` | 有 AST 来源 → EXTRACTED |
| `concepts/parameters/*.md` | `inferred/parameters/` | 无 AST → INFERRED |

---

## 置信度判断标准

| 置信度 | 来源 | 目录归属 |
|--------|------|----------|
| **EXTRACTED (1.0)** | AST 提取、源码直接定义 | `extracted/` |
| **INFERRED (0.7-0.9)** | 源码分析推断、公式推导 | `inferred/` |
| **GUIDES** | 用户经验、最佳实践 | `guides/` |

判断依据：
- 页面是否有 `## 来源` → `### AST 源码追溯（EXTRACTED）` 段落
- 页面是否标注 `(EXTRACTED, 1.0)` 或 `(INFERRED, 0.x)`

---

## 实施步骤

1. **分析现有页面置信度** - 自动分类脚本
2. **创建新目录结构** - mkdir
3. **移动文件** - git mv
4. **更新 .file_index.json** - 重建索引
5. **更新别名映射** - wiki_index.py ALIASES
6. **更新内部链接** - 批量替换
7. **验证 CI 测试** - pytest

---

## 预期效果

- 用户访问 `extracted/modules/module_cell.md` → 知道置信度 1.0
- 用户访问 `inferred/deep-analysis/hamilt-lcao-deep.md` → 知道是推断分析
- 用户访问 `guides/user/calculation.md` → 知道是操作指南

---

*Created: 2026-04-13*
*Status: 设计方案*