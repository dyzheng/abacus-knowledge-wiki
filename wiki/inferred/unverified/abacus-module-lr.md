# module_lr

> ABACUS 线性响应模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_lr/ |
| **功能** | 线性响应 TDDFT |
| **重要性** | ⭐⭐⭐ |

---

## 核心功能

线性响应 TDDFT (LR-TDDFT) 用于计算激发态和光谱。

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **AX** | A*X 矩阵向量乘积 |
| **dm_trans** | 跃迁密度矩阵 |
| **operator_casida** | Casida 算符 |
| **potentials** | LR 势能 |
| **ri_benchmark** | RI 近似基准测试 |
| **utils** | 工具函数 |

---

## 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **lr_nstates** | 1 | 激发态数量 |
| **nocc** | -1 | 占据轨道数 |
| **nvirt** | 1 | 虚轨道数 |
| **xc_kernel** | LDA | XC 核 |
| **lr_solver** | dav | 求解器 |
| **lr_thr** | 1e-2 | 收敛阈值 |

---

## 激发态计算

```python
# INPUT
calculation = nscf
lr_nstates = 10
nocc = 10
nvirt = 20
xc_kernel = PBE
```

---

## 输出

| 文件 | 内容 |
|------|------|
| **Excitation_energies** | 激发能 |
| **Oscillator_strengths** | 振子强度 |
| **Absorption_spectrum** | 吸收光谱 |

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **lr_spectrum.cpp** | 光谱计算 |
| **lr_hamilt.cpp** | LR 哈密顿量 |
| **eigenvector.cpp** | 本征向量 |

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*