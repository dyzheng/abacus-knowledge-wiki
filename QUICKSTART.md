# 快速启动指南

> 开始使用 abacus-knowledge-wiki

---

## 已完成的骨架

### 文件结构

```
abacus-knowledge-wiki/
├── README.md                    ✅ 项目说明
├── knowledge_wiki.py            ✅ 客户端库
├── raw/                         ✅ 源文档目录（待添加内容）
│   ├── abacus-source/           ⏳ 待添加 git submodule
│   ├── papers/
│   ├── docs/
│   └── cases/
├── wiki/                        ✅ 知识库目录
│   ├── index.md                 ✅ 知识索引
│   ├── log.md                   ✅ 操作日志
│   ├── concepts/
│   ├── entities/
│   ├── synthesis/
│   ├── failures/
│   └── sources/
└── schema/                      ✅ 配置文件
    ├── AGENTS.md                ✅ 知识提取规范
    ├── parameter-template.md    ✅ 参数页面模板
    ├── element-template.md      ✅ 元素页面模板
    └── failure-template.md      ✅ 失败模式模板
```

---

## 下一步操作

### Step 1: 添加 ABACUS 源码

```bash
cd ~/projects/abacus-knowledge-wiki/raw
git submodule add https://github.com/deepmodeling/abacus.git abacus-source
```

### Step 2: 摄入第一个参数

在 OpenClaw 中说：

```
摄入 abacus-source/source/input/input_system.cpp
```

OpenClaw 会：
1. 读取源码
2. 提取参数定义（ecutwfc, kpoints...）
3. 创建参数页面
4. 更新索引

### Step 3: 摄入第一个元素

```
摄入 Fe 元素的参数推荐
```

### Step 4: 测试查询

```bash
# 使用客户端库
cd ~/projects/abacus-knowledge-wiki
python knowledge_wiki.py . list elements
python knowledge_wiki.py . element Fe
```

### Step 5: 集成到 abacus-skill-iteration

在 `config-generator` 中：

```python
from knowledge_wiki import KnowledgeWiki

wiki = KnowledgeWiki("~/projects/abacus-knowledge-wiki")
fe_params = wiki.get_element_params("Fe")
```

---

## 在 OpenClaw 中使用

### Ingest 命令

```
摄入 abacus-source/source/input/input_system.cpp
摄入 papers/ecutwfc-choice.pdf
摄入元素 Fe 的特性
```

### Query 命令

```
查询 Fe 的 ecutwfc 推荐值
查询 SCF 不收敛的解决方案
查询金属弛豫的最佳实践
```

### Lint 命令

```
每周执行：Lint wiki
```

---

## 与 abacus-skill-iteration 集成点

### 1. config-generator

```python
# 替换硬编码规则
def recommend_params(material, calc_type):
    wiki = KnowledgeWiki("~/projects/abacus-knowledge-wiki")
    return wiki.get_element_params(material)
```

### 2. result-analyzer

```python
# 智能诊断
def diagnose_failure(results):
    wiki = KnowledgeWiki("~/projects/abacus-knowledge-wiki")
    failure_mode = identify_failure(results)
    return wiki.get_failure_diagnosis(failure_mode)
```

### 3. 案例回流

每次计算完成后：
```python
# 成功案例
wiki.store_case(successful_case)

# 失败案例
wiki.store_case(failed_case)
```

---

## 目标知识覆盖

### 第一阶段（本周）

| 知识类别 | 目标 | 状态 |
|---------|------|------|
| 核心参数 | 20 个 | ⏳ |
| 常用元素 | 5 个 | ⏳ |
| 失败模式 | 5 个 | ⏳ |

### 第二阶段（下周）

| 知识类别 | 目标 | 状态 |
|---------|------|------|
| 所有参数 | 100 个 | ⏳ |
| 常用元素 | 30 个 | ⏳ |
| 最佳实践 | 10 个 | ⏳ |

### 第三阶段（持续）

- 历史案例回流
- 知识库 Lint
- ABACUS 版本同步

---

*Created: 2026-04-06*