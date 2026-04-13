# relax_cg_thr

> CG 结构优化收敛阈值

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **范围** | 0.001 - 1.0 |
| **默认值** | 0.1 |
| **单位** | eV/Angstrom |

> 源码位置：待确认

---

## 物理意义

共轭梯度(CG)方法的结构优化力阈值。

---

## 相关参数

- [[extracted/parameters/force_thr]]] - 力收敛阈值
- [[extracted/parameters/relax_method]]] - 结构优化方法
- [[extracted/parameters/relax_nmax]]] - 最大优化步数

---

## 来源

### 推断依据

- 参数含义来自 relax_method CG 选项（INFERRED, 0.8）



> **置信度**: INFERRED (0.8)---

*Created: 2026-04-13*