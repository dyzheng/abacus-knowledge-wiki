# magnetic-moment-unstable

> 磁矩不稳定问题

---

## 问题描述

磁性材料计算时，磁矩数值不稳定或收敛困难。

---

## 厸见原因

1. **初始磁矩设置不当**
2. **nspin 参数设置错误**
3. **混合参数不合适**

---

## 解决方案

1. 使用合理的初始磁矩
2. 设置 `nspin=2`
3. 减小 `mixing_beta`

---

## 相关文档

- [[Fe]] - 铁磁矩推荐
- [[extracted/parameters/nspin]]] - 自旋参数
- [[cases/failures/scf-not-converged]]] - SCF 不收敛

---

## 来源

- 来自磁性材料计算经验（INFERRED, 0.8）



> **置信度**: INFERRED (0.8)---

*Created: 2026-04-13*