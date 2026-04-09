# AST 提取数据摘要

> ABACUS 源码 AST（抽象语法树）确定性提取结果

---

## 提取统计

| 模块 | 文件数 | 节点数 | 边数 | Token 消耗 |
|------|--------|--------|------|-----------|
| **module_parameter** | 5 | 12 | 18 | 0 |
| **module_cell** | 86 | 523 | 1256 | 0 |
| **module_elecstate** | 96 | 507 | 1203 | 0 |
| **module_esolver** | 31 | 200 | 668 | 0 |
| **module_hsolver** | 93 | 526 | 1347 | 0 |
| **总计（v2）** | 311 | **1655** | **4492** | **0** |

**核心价值**：AST 提取零 LLM 成本，所有关系可追溯到源码。

---

## 置信度分布

| 置信度级别 | 边数 | 比例 | 说明 |
|-----------|------|------|------|
| **EXTRACTED** | 4121 | 91.7% | 从源码直接找到的显式关系（imports, contains） |
| **INFERRED** | 371 | 8.3% | 合理推断的关系（calls） |

---

## 边关系类型

| 关系类型 | 数量 | 说明 |
|---------|------|------|
| **contains** | 669 | 类/文件包含函数 |
| **imports** | 457 | 文件导入依赖 |
| **calls** | 146 | 函数调用关系 |

---

## 高度节点（核心文件）

| 节点 | 度数 | 类型 | 说明 |
|------|------|------|------|
| unitcell.cpp | 74 | 源文件 | 晶胞核心实现 |
| unitcell_test.cpp | 71 | 测试文件 | 晶胞测试 |
| klist.cpp | 37 | 源文件 | K 点列表 |
| parameter.cpp | 49 | 源文件 | 参数处理 |
| symmetry.cpp | 41 | 源文件 | 对称性分析 |

---

## 与 Wiki 的整合

### 置信度标签使用

在 Wiki 页面中，所有来自 AST 的关系应标注置信度：

```markdown
## 与其他模块的关系

- [[module_cell]] (EXTRACTED, 1.0) - 确定性导入关系
- [[unitcell]] (INFERRED, 0.8) - 推断的调用关系
```

### 来源追溯

每条关系可追溯到源码：

```markdown
## 来源

- **imports**: module_parameter/parameter.cpp:12 (EXTRACTED)
- **calls**: module_cell/unitcell.cpp:345 (INFERRED)
```

---

## 数据文件

- `graphify-out/abacus_ast_merged.json` - 合并的 AST 数据
- `graphify-out/module_parameter_ast.json` - 参数模块 AST
- `graphify-out/module_cell_ast.json` - 晶胞模块 AST

---

## 下一步

1. 提取更多核心模块（module_io, module_base）
2. 将 AST 关系整合到相应 Wiki 页面
3. 配置 Git Hooks 实现自动更新

---

*Created: 2026-04-09*
*Method: Graphify AST extraction (tree-sitter)*
*Token cost: 0*