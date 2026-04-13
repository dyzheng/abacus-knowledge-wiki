# relax_method

> 结构优化方法（Relaxation method）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | String |
| **可选值** | cg, bfgs, sd, cg_bfgs, bfgs_trad |
| **默认值** | cg |

> 源码位置：`module_io/read_input_item_relax.cpp` L12-24

---

## 优化方法说明

| 方法 | 名称 | 特点 | 适用场景 |
|------|------|------|---------|
| **cg** | 共轭梯度 | 稳定、通用 | 通用弛豫 |
| **bfgs** | BFGS | 快速、需要 Hessian | 小体系、接近极小 |
| **sd** | 最速下降 | 简单但慢 | 大体系、远离极小 |
| **cg_bfgs** | CG→BFGS | 混合 | 先粗后精 |
| **bfgs_trad** | 传统 BFGS | 经典算法 | 特定需求 |

---

## relax_new 参数

源码 L26-34：

```cpp
item.reset_value = [](const Input_Item& item, Parameter& para) {
    if (para.input.relax_new && para.input.relax_method != "cg")
    {
        para.input.relax_new = false;
    }
};
```

- `relax_new = true` 只适用于 `relax_method = cg`
- 其他方法会自动设置 `relax_new = false`

---

## 推荐选择

| 体系类型 | relax_method | 说明 |
|----------|-------------|------|
| **大体系** | cg | 稳定可靠 |
| **小体系** | bfgs | 快速收敛 |
| **表面/界面** | cg | 复杂势能面 |
| **磁性材料** | cg | 需要稳定优化 |
| **接近极小** | bfgs | 利用 Hessian 信息 |

---

## 与其他参数的关系

- **[[relax_cg_thr]]**: cg_bfgs 模式切换阈值
  - 力 < relax_cg_thr → 切换到 bfgs
  
- **[[extracted/parameters/relax_nmax]]]**: 最大迭代次数
  - bfgs 通常需要更少迭代

---

## 示例配置

### 通用弛豫（推荐）

```
INPUT_PARAMETERS
relax_method      cg
relax_new         true
force_thr_ev      0.01
```

### 小体系快速弛豫

```
INPUT_PARAMETERS
relax_method      bfgs
force_thr_ev      0.01
```

### 混合模式

```
INPUT_PARAMETERS
relax_method      cg_bfgs
relax_cg_thr      0.5
force_thr_ev      0.01
```

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数解析**: `module_io/read_input_item_relax.cpp` L12-24（AST 提取）

### 文档来源

- [[abacus-source-read-input-item-relax]] - 参数定义



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Sources: ABACUS source code*