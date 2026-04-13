# relax_nmax

> 最大离子弛豫步数（Maximum ion relaxation steps）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Integer |
| **默认值** | 50（relax/cell-relax）/ 1（scf 等） |
| **单位** | 无（迭代次数） |

> 源码位置：`module_io/read_input_item_relax.cpp` L44-58

---

## 默认值设置逻辑

源码 L46-56：

```cpp
const std::string& calculation = para.input.calculation;
const std::vector<std::string> singlelist
    = {"scf", "nscf", "get_S", "get_pchg", "get_wf", "test_memory", "test_neighbour", "gen_bessel"};
if (std::find(singlelist.begin(), singlelist.end(), calculation) != singlelist.end())
{
    if (para.input.relax_nmax != 0)
    {
        para.input.relax_nmax = 1;
    }
}
else if (calculation == "relax" || calculation == "cell-relax")
{
    if (para.input.relax_nmax < 0)
    {
        para.input.relax_nmax = 50;
    }
}
```

即：
- scf/nscf 等单点计算 → relax_nmax = 1
- relax/cell-relax → relax_nmax = 50（默认）

---

## 物理意义

- 定义离子步（原子位置更新）的最大次数
- 超过最大步数仍未收敛 → 弛豫失败
- 与 [[extracted/parameters/scf_nmax]]] 不同：这是离子迭代，不是电子迭代

---

## 推荐值

| 体系类型 | relax_nmax | 说明 |
|----------|------------|------|
| **简单体系** | 30-50 | 通常足够 |
| **复杂体系** | 100-200 | 可能需要更多 |
| **cell-relax** | 100-200 | 晶胞优化更难 |
| **磁性材料** | 100-150 | 磁矩弛豫慢 |

---

## 与其他参数的关系

- **[[extracted/parameters/force_thr]]]**: 阈值越严 → 需要更多步数
- **[[extracted/parameters/relax_method]]]**: bfgs 通常更快 → 可减少步数

---

## 常见问题

### 弛豫未收敛就停止

**症状**:
```
RELAX_IS_NOT_CONVERGED
```

**解决方案**:
```
relax_nmax        100
```

---

## 示例配置

### 标准弛豫

```
INPUT_PARAMETERS
calculation       relax
relax_nmax        50
force_thr_ev      0.01
```

### 复杂体系弛豫

```
INPUT_PARAMETERS
calculation       relax
relax_nmax        150
force_thr_ev      0.01
```

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **默认值设置**: `module_io/read_input_item_relax.cpp` L44-58（AST 提取）

### 文档来源

- [[abacus-source-read-input-item-relax]] - 参数定义



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Sources: ABACUS source code*