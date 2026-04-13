# module_cell

> ABACUS 晶胞模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_cell/ |
| **功能** | 晶胞和原子结构处理 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 核心功能

| 功能 | 文件 | 说明 |
|------|------|------|
| **单元胞** | unitcell.cpp | 晶胞定义 |
| **原子位置** | atom_arrange.cpp | 原子排列 |
| **对称性** | symmetry.cpp | 对称性分析 |
| **K 点** | klist.cpp | K 点列表 |

---

## STRU 文件处理

STRU 文件包含：
- 晶格向量
- 原子类型和位置
- 初始磁矩（可选）
- 原子速度（MD）

### STRU 文件格式

```
ATOMIC_SPECIES
Fe 55.845 Fe.upf
O  15.999 O.upf

LATTICE_CONSTANT
10.0

LATTICE_VECTORS
1.0 0.0 0.0
0.0 1.0 0.0
0.0 0.0 1.0

ATOMIC_POSITIONS
Direct
Fe
0.0 0.0 0.0 mag 2.0
O
0.5 0.5 0.5
```

---

## 对称性分析

| symmetry 参数值 | 行为 |
|----------------|------|
| **-1** | 不使用对称性 |
| **0** | 仅时间反演 |
| **1** | 点群对称性 |

---

## K 点模块

### KPT 文件格式

```
K_POINTS
0
Gamma
4 4 4 0 0 0
```

- **MP 方法**: Monkhorst-Pack 网格
- **Gamma**: 是否包含 Gamma 点

### kspacing 参数

当不使用 KPT 文件时，可通过 `kspacing` 自动生成：

```python
# INPUT
kspacing = 0.5  # Å^-1
```

K 点网格 = 2π / (kspacing × 晶格常数)

---

## 晶格参数

| 参数 | 说明 |
|------|------|
| **latname** | 晶格名称（如 "bcc", "fcc"） |
| **lattice_constant** | 晶格常数 |
| **lattice_vector** | 晶格矢量 |

---

## 来源

### 源码位置

- 主目录: `source/module_cell/`
- 关键文件:
  - `unitcell.h/cpp` - 晶胞定义
  - `atom_arrange.h/cpp` - 原子排列
  - `symmetry.h/cpp` - 对称性分析
  - `klist.h/cpp` - K 点列表

### AST 数据

- `graphify-out/module_cell_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*
*Source: abacus-develop/source/module_cell/*