# module_hsolver

> ABACUS 哈密顿求解器模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hsolver/ |
| **功能** | 哈密顿量对角化求解 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 核心求解器

| 求解器 | 文件 | 功能 |
|--------|------|------|
| **diago_cg** | diago_cg.cpp | 共轭梯度法 |
| **diago_david** | diago_david.cpp | Davidson 方法 |
| **diago_dav_subspace** | diago_dav_subspace.cpp | 子空间 Davidson |
| **diago_bpcg** | diago_bpcg.cpp | 块预条件 CG |
| **diago_elpa** | diago_elpa.cpp | ELPA 库接口 |
| **diago_scalapack** | diago_scalapack.cpp | ScaLAPACK 接口 |
| **diago_lapack** | diago_lapack.cpp | LAPACK 接口 |
| **diago_cusolver** | diago_cusolver.cpp | CUDA cuSOLVER |

---

## 求解器选择

| ks_solver 参数 | 求解器 | 适用场景 |
|---------------|--------|---------|
| **cg** | CG | PW 基组默认 |
| **dav** | Davidson | 大体系 |
| **dav_subspace** | 子空间Dav | 中等体系 |
| **bpcg** | 块预条件CG | GPU 加速 |
| **genelpa** | ELPA | LCAO 默认 |
| **scalapack** | ScaLAPACK | LCAO |
| **cusolver** | cuSOLVER | GPU |

---

## hsolver_pw.cpp

PW 基组求解主流程：

```
1. 初始化波函数 ψ
2. 循环：
   a. 计算 Hψ
   b. 对角化
   c. 更新 ψ
   d. 检查收敛
3. 返回本征值和本征态
```

---

## hsolver_lcao.cpp

LCAO 基组求解：
- 构建哈密顿矩阵 H 和重叠矩阵 S
- 求解广义本征值问题：Hψ = εSψ
- 使用 ELPA/ScaLAPACK 对角化

---

## 关键参数

| 参数 | 说明 |
|------|------|
| **ks_solver** | 求解器类型 |
| **pw_diag_nmax** | PW 对角化最大迭代 |
| **pw_diag_thr** | PW 对角化阈值 |
| **pw_diag_ndim** | Davidson 维度 |
| **diago_cg_prec** | CG 预条件 |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **module_pexsi** | PEXSI 方法 |
| **genelpa** | ELPA 生成 |
| **kernels** | GPU 内核 |

---

## 性能优化

### GPU 加速

```python
# INPUT
device = gpu
ks_solver = cusolver  # 或 bpcg
```

### 并行对角化

```python
# INPUT
kpar = 4  # K 点并行
diago_proc = 16  # 对角化进程数
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*