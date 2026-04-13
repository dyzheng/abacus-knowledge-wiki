# 磁性材料计算最佳实践

> 磁性体系的 DFT 计算指南

---

## 磁性计算特点

1. **自旋极化**：必须设置 nspin = 2
2. **初始磁矩**：需要设置合理的初始磁矩
3. **收敛困难**：比非磁性体系难收敛

---

## 推荐参数

```python
# INPUT - 磁性材料
calculation = relax

# 基础参数
ecutwfc = 80-100      # 磁性体系需高精度
basis_type = pw

# 自旋设置
nspin = 2
nupdown = 2.0         # 初始磁矩

# K 点
# 通过 KPT 文件设置 [6,6,6]

# 弛豫参数
relax_method = cg
force_thr_ev = 0.01
relax_nmax = 100

# SCF 参数 - 磁性体系特殊
scf_nmax = 200        # 更多迭代
scf_thr = 1.0e-6
mixing_beta = 0.2     # 较小 mixing
mixing_type = pulay   # 或 broyden
```

---

## 初始磁矩设置

### 方式 1：nupdown

```python
nupdown = 2.0  # 总磁矩
```

### 方式 2：STRU 文件

```
ATOMIC_POSITIONS
Direct
Fe
0.0 0.0 0.0 mag 2.0  # 每个原子
```

### 常见磁矩参考

| 元素 | 磁矩 (μB) |
|------|----------|
| **Fe** | 2.0-2.5 |
| **Co** | 1.5-2.0 |
| **Ni** | 0.5-0.7 |
| **Mn** | 3.0-5.0 |

---

## 收敛技巧

### 1. 混合参数

```python
mixing_beta = 0.2     # 小 beta 更稳定
mixing_type = pulay   # 或 broyden
```

### 2. 迭代次数

```python
scf_nmax = 200        # 更多次数
```

### 3. 收敛阈值

```python
scf_thr = 1.0e-6      # 标准阈值
```

---

## 反铁磁计算

需要在 STRU 中设置相反方向磁矩：

```
Fe
0.0 0.0 0.0 mag 2.0
Fe
0.5 0.5 0.5 mag -2.0  # 反向
```

---

## 常见问题

### SCF 震荡

**解决方案**:
```python
mixing_beta = 0.1
mixing_type = pulay
scf_nmax = 300
```

### 磁矩不稳定

**解决方案**:
- 检查初始磁矩是否合理
- 尝试不同的 nupdown 值
- 检查结构是否合理

---

## 来源

- [[Fe]]: 铁元素参数
- [[extracted/parameters/nspin]]]: 自旋设置
- [[cases/failures/scf-not-converged]]]: SCF 不收敛
- 实际计算经验

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*