# 金属弛豫最佳实践

> 金属体系的结构优化指南

---

## 金属计算特点

1. **K 点密集**：金属需要密集 K 点网格
2. **展宽必需**：必须使用 smearing
3. **容易收敛**：通常收敛快（非磁性）

---

## 推荐参数

```python
# INPUT - 金属弛豫
calculation = relax

# 基础参数
ecutwfc = 60          # 金属可用中等精度
basis_type = pw

# K 点和展宽
# 通过 KPT 文件设置 [8,8,8] 或更高
smearing_method = gauss
smearing_sigma = 0.015

# 弛豫参数
relax_method = cg
force_thr_ev = 0.01
relax_nmax = 100

# SCF 参数
scf_nmax = 100
mixing_beta = 0.4
mixing_type = broyden
```

---

## KPT 文件

```
K_POINTS
0
Gamma
8 8 8 0 0 0
```

---

## 注意事项

### 1. K 点密度

| 体系大小 | 推荐网格 |
|---------|---------|
| **小晶胞** | [10,10,10] - [12,12,12] |
| **中等** | [8,8,8] |
| **大超胞** | [4,4,4] - [6,6,6] |

### 2. 展宽方法

| 方法 | 适用 |
|------|------|
| **gauss** | 通用 |
| **mp** | 精确积分 |

### 3. 收敛性

金属通常比磁性体系更容易收敛。

---

## 常见金属

| 金属 | 结构 | 特殊注意 |
|------|------|---------|
| **Cu** | FCC | 良导体，密集 K |
| **Al** | FCC | 简单金属 |
| **Fe** | BCC | 磁性！需 nspin=2 |
| **Ni** | FCC | 磁性！需 nspin=2 |

**注意**：Fe、Ni、Co 是磁性金属，需设置 nspin=2

---

## 来源

- [[Cu]]: 铜元素参数
- [[cases/failures/scf-not-converged]]]: SCF 不收敛解决方案
- 实际计算经验

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*