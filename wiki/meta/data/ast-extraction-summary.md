# ABACUS 源码 AST 完整提取报告

> 提取时间: 2026-04-09
> 方法: Graphify AST (tree-sitter)
> Token 成本: **零**

---

## 提取统计

| 模块 | 文件数 | 节点数 | 边数 |
|------|--------|--------|------|
| **module_parameter** | 5 | 12 | 18 |
| **module_cell** | 86 | 523 | 1256 |
| **module_elecstate** | 96 | 507 | 1203 |
| **module_esolver** | 31 | 200 | 668 |
| **module_hsolver** | 93 | 526 | 1347 |
| **module_io** | 168 | 612 | 1693 |
| **module_base** | 192 | 801 | 1704 |
| **总计** | **581** | **2903** | **7889** |

---

## 置信度分布

| 级别 | 边数 | 比例 | 说明 |
|------|------|------|------|
| **EXTRACTED** | 7162 | 90.8% | 确定性关系（imports, contains） |
| **INFERRED** | 727 | 9.2% | 推断关系（calls） |

---

## 边类型分布

| 类型 | 数量 | 说明 |
|------|------|------|
| **imports** | 3766 | 文件导入依赖 |
| **contains** | 3372 | 类/文件包含函数 |
| **calls** | 727 | 函数调用关系 |
| **method** | 24 | 类方法定义 |

---

## 高度节点（核心文件）

| 节点 | 度数 | 模块 | 说明 |
|------|------|------|------|
| **parameter.cpp** | 190 | module_parameter | 参数处理核心，最被依赖 |
| **global_function.cpp** | 132 | module_base | 全局工具函数 |
| **timer.cpp** | 115 | module_base | 计时工具 |
| **global_variable.cpp** | 114 | module_base | 全局变量 |
| **unitcell.cpp** | 112 | module_cell | 晶胞核心实现 |
| **esolver_ks_lcao.cpp** | 83 | module_esolver | LCAO 求解器 |
| **matrix.cpp** | 79 | module_base | 矩阵运算 |
| **parallel_reduce.cpp** | 78 | module_base | 并行规约 |
| **esolver_ks_pw.cpp** | 76 | module_esolver | PW 求解器 |
| **klist.cpp** | 74 | module_cell | K 点列表 |

---

## 模块依赖关系（跨模块导入）

| 源模块 | 目标模块 | 导入数 | 说明 |
|--------|---------|--------|------|
| **io** | base | 321 | IO 依赖基础工具 |
| **hsolver** | base | 176 | 求解器依赖基础库 |
| **elecstate** | base | 139 | 电子态依赖基础库 |
| **esolver** | io | 128 | 求解器依赖 IO |
| **cell** | base | 118 | 晶胞依赖基础库 |
| **io** | cell | 74 | IO 依赖晶胞 |
| **io** | parameter | 52 | IO 依赖参数 |
| **esolver** | base | 51 | 求解器依赖基础库 |
| **elecstate** | parameter | 48 | 电子态依赖参数 |
| **esolver** | elecstate | 46 | 求解器依赖电子态 |

### 模块层次图

```
                module_parameter (参数定义)
                        ↓
                module_base (基础工具层)
                        ↓
        ┌───────────────┼───────────────┐
        ↓               ↓               ↓
  module_cell      module_io     module_elecstate
        ↓               ↓               ↓
        └───────────────┼───────────────┘
                        ↓
                module_hsolver (求解器)
                        ↓
                module_esolver (主控)
```

---

## 核心发现

### 1. module_base 是底层基础设施

- 被 5 个模块依赖（io, hsolver, elecstate, cell, esolver）
- 提供：全局函数、计时、矩阵、并行、内存管理
- 度数最高的节点大多来自此模块

### 2. module_parameter 是顶层参数定义

- 被下游模块依赖（io, elecstate, esolver）
- parameter.cpp 是整个代码库最被依赖的文件（degree 190）

### 3. module_io 是输入输出枢纽

- 依赖 base（321 imports）、cell（74）、parameter（52）
- 被 esolver 依赖（128 imports）
- 连接参数层和数据层

### 4. 两个求解器分支

- **PW 求解器**: esolver_ks_pw.cpp（degree 76）
- **LCAO 求解器**: esolver_ks_lcao.cpp（degree 83）

---

## 数据文件

- `graphify-out/abacus_ast_v3.json` - 完整 AST 数据（2903 nodes）
- `graphify-out/module_*_ast.json` - 各模块 AST 数据

---

## 与 Wiki 的整合

### 置信度标签使用

所有来自 AST 的关系标注置信度：

```markdown
## 来源

### AST 源码追溯（EXTRACTED, 1.0）
- **参数定义**: module_parameter/input_parameter.h
- **参数使用**: module_io (52 imports), module_elecstate (48 imports)
```

### 模块依赖图

- `wiki/data/parameter-module-dependency.md` - 参数-模块关系



> **置信度**: EXTRACTED (1.0)---

## 提取技术

- **工具**: Graphify (tree-sitter AST 分析)
- **支持语言**: C++ (tree-sitter-cpp)
- **Token 成本**: 0（AST = 完全免费）
- **递归限制**: 5000（处理大模块）
- **排除**: test 目录（减少噪音）

---

## 下一步

1. 整合更多参数页面的 AST 关系
2. 分析函数调用链（INFERRED 边）
3. 生成交互式可视化（graph.html）

---

*Created: 2026-04-09*
*Version: v3*
*Nodes: 2903*
*Edges: 7889*
*Confidence: 90.8% EXTRACTED*