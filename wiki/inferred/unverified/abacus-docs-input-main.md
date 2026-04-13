# ABACUS 官方 INPUT 参数文档

> 来源类型: 文档
> 来源链接: https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html
> 来源日期: 2026-04-06

---

## 摘要

ABACUS 官方 INPUT 参数文档，包含所有 INPUT 文件参数的完整说明：
- 参数类型、范围、默认值
- 物理意义
- 使用注意事项

---

## 关键提取

### 参数分类

| 分类 | 参数数 | 主要参数 |
|------|--------|---------|
| **General** | ~10 | calculation, suffix, ntype |
| **Iteration** | ~10 | ecutwfc, scf_thr, scf_nmax |
| **Basis** | ~5 | basis_type |
| **Smearing** | ~5 | smearing_method, smearing_sigma |
| **Mixing** | ~10 | mixing_type, mixing_beta |
| **Magnetism** | ~5 | nspin, nupdown |

### 核心参数

| 参数 | 默认值 | 单位 | 说明 |
|------|--------|------|------|
| **ecutwfc** | 50 | Ry | 平面波截断能 |
| **scf_thr** | 1.0e-6 | eV | SCF 收敛阈值 |
| **scf_nmax** | 100 | - | SCF 最大迭代次数 |
| **mixing_beta** | 0.7 | - | 混合参数 |

---

## 对应 wiki 页面

| 参数 | wiki 页面 |
|------|----------|
| ecutwfc | [[extracted/parameters/ecutwfc]]] |
| scf_nmax | [[extracted/parameters/scf_nmax]]] |
| mixing_beta | [[extracted/parameters/mixing_beta]]] |

---

## 来源价值

- **权威性**: ABACUS 官方文档
- **完整性**: 覆盖所有 INPUT 参数
- **准确性**: 与源码定义一致

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*