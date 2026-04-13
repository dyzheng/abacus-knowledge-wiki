# module_ri

> ABACUS 分辨率恒等模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_ri/ |
| **功能** | 分辨率恒等近似 |
| **重要性** | ⭐⭐⭐ |

---

## 核心功能

RI (Resolution of Identity) 用于加速多电子积分计算：

```
(v|w) ≈ Σ_B (v|B)(B|w)
```

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **module_exx_symmetry** | 精确交换对称性 |

---

## 应用场景

### 精确交换 (Hybrid 泛函)

```python
# INPUT
dft_functional = hse06
```

### LR-TDDFT

RI 近似加速 Casida 方程求解。

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **ri_benchmark.cpp** | RI 基准测试 |
| **exx_abfs.cpp** | ABF 基组 |

---

## 优势

- 加速 O(N⁴) → O(N³) 积分
- 适合大体系
- 支持 LCAO 基组

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*