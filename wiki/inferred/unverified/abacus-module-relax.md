# module_relax

> ABACUS 结构优化模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_relax/ |
| **功能** | 离子位置和晶胞优化 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 优化方法

| 方法 | 参数值 | 特点 |
|------|--------|------|
| **CG** | "cg" | 共轭梯度法，稳健 |
| **BFGS** | "bfgs" | 拟牛顿法，快速收敛 |
| **SD** | "sd" | 最速下降法，简单 |

---

## 弛豫流程

```
1. 计算 SCF → 得到力和应力
2. 检查收敛:
   - max(force) < force_thr ?
   - max(stress) < stress_thr ?
3. 若未收敛:
   - 根据方法更新原子位置
   - 返回步骤1
4. 若收敛:
   - 输出最终结构
```

---

## 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **relax_method** | "cg" | 优化方法 |
| **relax_nmax** | -1 | 最大离子步数（-1=自动） |
| **force_thr** | -1 | 力阈值（Ry/Bohr） |
| **force_thr_ev** | -1 | 力阈值（eV/Å） |
| **stress_thr** | 0.5 | 应力阈值（kBar） |
| **relax_cg_thr** | 0.5 | CG→BFGS 切换阈值 |

---

## 阈值换算

```
1 eV/Å = 25.711 Ry/Bohr
1 kBar = 0.1 GPa
```

**常用力阈值**：
- 标准: 0.01 eV/Å = 0.257 Ry/Bohr
- 高精度: 0.001 eV/Å

---

## BFGS 参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **relax_bfgs_w1** | 0.01 | Wolfe 条件 1 |
| **relax_bfgs_w2** | 0.5 | Wolfe 条件 2 |
| **relax_bfgs_rmax** | 0.2 | 最大信任半径 |
| **relax_bfgs_rmin** | 1e-5 | 最小信任半径 |
| **relax_bfgs_init** | 0.5 | 初始步长 |

---

## 固定原子/晶轴

```python
# INPUT
fixed_axes = "None"     # 固定晶轴
fixed_ibrav = false     # 保持晶格类型
fixed_atoms = false     # 固定原子
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*
*Source: abacus-develop/source/module_relax/*