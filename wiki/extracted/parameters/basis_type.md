# basis_type

> 基组类型选择

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | String |
| **可选值** | pw, lcao |
| **默认值** | "pw" |

> 源码位置：`module_parameter/input_parameter.h`（AST 提取）

---

## 基组类型

| 类型 | 说明 | 适用场景 |
|------|------|---------|
| **pw** | 平面波 | 通用，金属 |
| **lcao** | 数值原子轨道 | 大体系，局域性 |

---

## 相关参数

- [[extracted/parameters/ecutwfc]]] - PW 截断能
- [[lcao-params]] - LCAO 参数组

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数检查**: `module_io/read_input_item_elec_stru.cpp`（AST 提取）



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-13*