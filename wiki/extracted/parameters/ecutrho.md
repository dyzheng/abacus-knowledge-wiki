# ecutrho

> 电荷密度截断能

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **范围** | ecutwfc * 4 |
| **默认值** | ecutwfc * 4 |
| **单位** | Ry |

> 源码位置：自动计算，不直接输入

---

## 物理意义

电荷密度截断能通常是能量截断能的 4 倍：

$$E_{\text{cut}}^{\rho} = 4 \times E_{\text{cut}}^{\psi}$$

这是因为电荷密度包含波函数的平方。

---

## 相关参数

- [[extracted/parameters/ecutwfc]]] - 波函数截断能

---

## 来源

- 自动从 [[extracted/parameters/ecutwfc]]] 计算（EXTRACTED, 1.0）



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-13*