# AGENTS.md - ABACUS Knowledge Wiki 维护规范

> 本文件指导 OpenClaw 如何维护 ABACUS 知识库

---

## Wiki 架构

本项目采用 Karpathy 的 **LLM Wiki 模式**，三层架构：

```
raw/           → Layer 1: ABACUS 源码、论文、案例（不可修改）
wiki/          → Layer 2: OpenClaw 维护的知识库
schema/        → Layer 3: 知识提取规范（本文件）
```

---

## 核心原则

### 1. OpenClaw 是 Wiki 的唯一维护者

- **你可以**：创建、更新、删除 wiki/ 下的所有文件
- **你不可**：修改 raw/ 下的任何源文档
- **你需要**：每次操作后更新 `wiki/index.md` 和 `wiki/log.md`

### 2. Wiki 是持久化、复利增长的知识库

- 知识编译一次，保持更新，而非每次重新推导
- 新来源 → 更新所有相关页面（10-15 页/来源）
- 好的答案 → 回流到 wiki 成为新页面

### 3. 每个任务产生两个输出

- **输出1**：用户请求的内容（答案、分析、推荐）
- **输出2**：wiki 页面的更新

---

## 目录结构

```
wiki/
├── index.md              → 知识索引（每次更新）
├── log.md                → 操作日志（每次追加）
├── concepts/
│   ├── parameters/       → 参数定义
│   ├── convergence/      → 收敛标准
│   └── physical-checks/  → 物理检查
├── entities/
│   ├── elements/         → 元素特性
│   ├── pseudopotentials/ → 赝势
│   └── calculation-types/→ 计算类型
├── synthesis/            → 最佳实践
├── failures/             → 失败模式
└── sources/              → 来源摘要
```

---

## 页面模板

### 参数页面模板 (concepts/parameters/*.md)

```markdown
# [参数名]

> [一句话定义]

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | [int/float/string] |
| **范围** | [范围] |
| **默认值** | [默认值] |
| **单位** | [单位] |

---

## 物理意义

[参数的物理含义]

---

## 材料类型推荐

| 材料类型 | 推荐范围 | 说明 |
|----------|---------|------|
| **金属** | [范围] | [说明] |
| **半导体** | [范围] | [说明] |
| **磁性材料** | [范围] | [说明] |

---

## 与其他参数的关系

- [[related-param-1]]: [关系说明]
- [[related-param-2]]: [关系说明]

---

## 常见问题

### [问题1]

**症状**: [症状描述]
**解决方案**: [解决方案]

---

## 来源

- [[source-file]]: [具体位置]

---

*Created: [日期]*
*Sources: [来源数]*
```

### 元素页面模板 (entities/elements/*.md)

```markdown
# [元素符号] ([元素名])

> [元素简介]

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **原子序数** | [序数] |
| **类型** | [金属/半导体/...] |
| **磁性** | [是否磁性] |

---

## 参数推荐

### SCF 计算

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **ecutwfc** | [值] | [说明] |
| **kpoints** | [值] | [说明] |

### 弛豫计算

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **ecutwfc** | [值] | [说明] |

---

## 赝势选择

| 推荐赝势 | 说明 |
|---------|------|
| **[赝势名]** | [说明] |

---

## 常见失败模式

- [[failure-1]]: [说明]
- [[failure-2]]: [说明]

---

## 相关案例

- [[case-001]]: [说明]

---

## 来源

- [[source-1]]

---

*Created: [日期]*
```

### 失败模式页面模板 (failures/*.md)

```markdown
# [失败模式名称]

> [一句话描述]

---

## 症状

```
[错误信息或症状]
```

---

## 可能原因

| 原因 | 概率 | 诊断方法 |
|------|------|---------|
| **[原因1]** | 高 | [诊断方法] |
| **[原因2]** | 中 | [诊断方法] |

---

## 解决方案

### 方案 1: [方案名]

```python
# INPUT
[参数] = [值]
```

**预期效果**: [X]% 概率解决

### 方案 2: [方案名]

```python
# INPUT
[参数] = [值]
```

**预期效果**: [X]% 概率解决

---

## 参数调整决策树

```
[失败模式]
    │
    ├─ [条件1]?
    │   └─ 是 → [解决方案1]
    │
    ├─ [条件2]?
    │   └─ 是 → [解决方案2]
    │
    └─ 以上都不是
        └─ [默认方案]
```

---

## 相关案例

- [[case-fail-001]]: [说明]

---

## 来源

- [[source-file]]: [具体位置]

---

*Created: [日期]*
```

---

## Ingest 操作规范

### Ingest ABACUS 源码文件

当用户说「摄入 [源码文件]」：

**步骤**：

1. **读取源码**：从 `raw/abacus-source/` 读取指定文件

2. **提取参数定义**：
   ```python
   # 提取模式
   patterns = {
       "parameter_definition": r"(\w+)\s*=\s*[^;]*;",
       "range_check": r"if\s*\(\s*(\w+)\s*([<>]=?|==)\s*(\d+\.?\d*)",
       "default_value": r"default.*?(\w+)\s*=\s*(\d+\.?\d*)",
       "warning": r"WARNING.*?\"([^\"]+)\"",
   }
   ```

3. **创建参数页面**：
   - 文件：`wiki/concepts/parameters/{param}.md`
   - 填充模板：范围、默认值、警告信息

4. **创建来源摘要**：
   - 文件：`wiki/sources/abacus-{filename}.md`
   - 内容：文件概述、提取的参数列表

5. **更新索引**：
   - `wiki/index.md`：添加参数到索引表
   - `wiki/log.md`：追加操作记录

**示例**：

```
用户: 摄入 input_system.cpp

OpenClaw 执行:
1. 读取 raw/abacus-source/source/input/input_system.cpp
2. 提取参数:
   - ecutwfc: 范围 > 0, 默认 50 Ry
   - kpoints: 从 INPUT_KPOINTS 读取
   - ...
3. 创建:
   - wiki/concepts/parameters/ecutwfc.md
   - wiki/concepts/parameters/kpoints.md
   - wiki/sources/abacus-input-system-cpp.md
4. 更新 wiki/index.md
5. 追加 wiki/log.md
```

### Ingest 成功案例

当 abacus-skill-iteration 计算成功时，自动回流：

**步骤**：

1. **提取案例信息**：
   - 材料、计算类型、参数、结果

2. **创建案例页面**：
   - 文件：`raw/cases/successful/{material}-{calc_type}-{id}.json`

3. **更新相关页面**：
   - `wiki/entities/elements/{material}.md`：添加案例链接
   - `wiki/synthesis/{calc_type}.md`：添加经验总结

4. **更新索引和日志**

### Ingest 失败案例

当计算失败时：

**步骤**：

1. **识别失败模式**：
   - SCF 不收敛、力过大、能量异常...

2. **更新失败模式页面**：
   - `wiki/failures/{failure-mode}.md`
   - 添加新案例、更新诊断建议

3. **更新索引和日志**

---

## Query 操作规范

### 查询参数规则

当用户说「[元素] 的 [参数] 推荐值」：

**步骤**：

1. **读取索引**：`wiki/index.md`
2. **定位页面**：`wiki/entities/elements/{element}.md`
3. **返回推荐值**：参数范围 + 说明 + 来源链接
4. **可选回流**：创建 `wiki/synthesis/{element}-{param}.md`

**示例**：

```
用户: Fe 的 ecutwfc 推荐值

OpenClaw 返回:
Fe 的 ecutwfc 推荐 80-100 Ry

原因: 铁是磁性元素，需要较高的截断能来保证精度

来源: [[abacus-input-system-cpp]], [[case-Fe3O4-relax-001]]
```

### 查询失败诊断

当用户说「[失败症状] 怎么办」：

**步骤**：

1. **匹配失败模式**：查找 `wiki/failures/` 目录
2. **返回诊断决策树**：可能原因 + 解决方案优先级
3. **提供相关案例**：成功/失败案例链接

---

## Lint 操作规范

每周执行一次，当用户说「Lint wiki」：

### 检查项

**1. 矛盾检测**
- 不同页面的参数推荐是否冲突
- 示例：Fe.md 推荐 ecutwfc=80，但 metal-relax.md 推荐 60

**2. 孤立页检测**
- 页面无 inbound links（其他页面没有链接到它）
- 工具：搜索 `[[]]` 链接格式

**3. 断链检测**
- 提到但未创建的概念/实体页面
- 工具：检查 `[[xxx]]` 对应的文件是否存在

**4. 过期知识检测**
- ABACUS 版本更新后，规则是否变化
- 需要对比 raw/abacus-source/ 最新提交

### Lint 报告格式

```markdown
# Lint Report - [日期]

## 检查结果

| 检查项 | 发现数 | 状态 |
|--------|--------|------|
| 矛盾 | X | ⚠️/✅ |
| 孤立页 | X | ⚠️/✅ |
| 断链 | X | ⚠️/✅ |
| 过期知识 | X | ⚠️/✅ |

## 问题详情

### 矛盾 1: ecutwfc 推荐
- [[Fe.md]] 推荐: 80-100 Ry
- [[metal-relax.md]] 推荐: 60 Ry
- 建议: 统一为 80 Ry（磁性元素例外）

### 断链 1: [[ecutwfc]]
- 提到位置: [[kpoints.md]]
- 目标不存在: wiki/concepts/parameters/ecutwfc.md

## 修复建议

[具体修复操作]
```

---

## 与 abacus-skill-iteration 集成

### config-generator 集成

```python
# 在 config-generator 中使用知识库
from knowledge_wiki import WikiClient

wiki = WikiClient("~/projects/abacus-knowledge-wiki")

def recommend_params(material, calc_type):
    # 查询元素特性
    element_page = wiki.query(f"entities/elements/{material}")

    # 查询最佳实践
    best_practice = wiki.query(f"synthesis/{calc_type}")

    return {
        "ecutwfc": element_page.params["ecutwfc"],
        "kpoints": best_practice.params["kpoints"],
        # ...
    }
```

### result-analyzer 集成

```python
# 在 result-analyzer 中使用知识库
from knowledge_wiki import WikiClient

wiki = WikiClient("~/projects/abacus-knowledge-wiki")

def diagnose_failure(results):
    # 识别失败模式
    failure_mode = identify_failure(results)

    # 查询诊断建议
    diagnosis = wiki.query(f"failures/{failure_mode}")

    return {
        "causes": diagnosis.causes,
        "solutions": diagnosis.solutions,
        "decision_tree": diagnosis.decision_tree,
    }
```

---

## 日志格式

每次操作追加到 `wiki/log.md`：

```markdown
## [YYYY-MM-DD HH:MM] [操作类型] | [标题]

**操作**: [操作描述]

**内容**:
- [具体内容]

**影响页面**:
- [页面列表]

**来源**: [来源文件或「用户请求」]

**状态**: ✅ 完成 / ⏳ 进行中 / ❌ 失败

---
```

操作类型：`init` | `ingest` | `query` | `lint` | `update`

---

## 引用规范

### Wiki 链接

使用 Obsidian 的 `[[页面名]]` 格式：
- `[[ecutwfc]]` → wiki/concepts/parameters/ecutwfc.md
- `[[Fe]]` → wiki/entities/elements/Fe.md
- `[[scf-not-converged]]` → wiki/failures/scf-not-converged.md

### 来源引用

在页面底部列出来源：
```markdown
## 来源

- [[abacus-input-system-cpp]] L290: 参数定义
- [[ecutwfc-choice-paper]]: 收敛性测试
```

---

## 特殊指令

### 与 raw/ 目录的关系

- raw/ 是 **source of truth**
- wiki/ 是对 raw/ 的 **编译和结构化**
- 当 raw/ 更新时，需要重新摄入对应的 wiki 页面

### 版本管理

- wiki/ 用 git 管理版本历史
- 每次 Ingest 后提交
- Lint 发现问题后回滚

---

*Created: 2026-04-06*
*Version: 1.0*
*This file guides OpenClaw wiki maintenance behavior*