# ABACUS 源码目录

> 来源类型: 源码
> 来源路径: abacus-skill-iteration/refs/abacus-develop/source/
> 版本: develop 分支

---

## 目录结构

ABACUS 源码按模块组织，每个 module_* 目录对应一个功能模块：

```
source/
├── main.cpp              # 主程序入口
├── driver.cpp            # 驱动程序
├── module_base/          # 基础工具模块
├── module_basis/         # 基组模块
├── module_cell/          # 晶胞模块
├── module_elecstate/     # 电子态模块
├── module_esolver/       # 能量求解器模块
├── module_hamilt_general/# 通用哈密顿量模块
├── module_hamilt_lcao/   # LCAO 哈密顿量模块
├── module_hamilt_pw/     # PW 哈密顿量模块
├── module_hsolver/       # 哈密顿求解器模块
├── module_io/            # 输入输出模块
├── module_lr/            # 线性响应模块
├── module_md/            # 分子动力学模块
├── module_parameter/     # 参数模块
├── module_psi/           # 波函数模块
├── module_rdmft/         # RDMFT 模块
├── module_relax/         # 结构优化模块
└── module_ri/            # 分辨率恒等模块
```

---

## 模块分类

### 核心模块

| 模块 | 功能 | 重要性 |
|------|------|--------|
| **module_parameter** | 参数定义和读取 | ⭐⭐⭐⭐⭐ |
| **module_io** | 输入输出 | ⭐⭐⭐⭐⭐ |
| **module_cell** | 晶胞/结构处理 | ⭐⭐⭐⭐ |
| **module_esolver** | 电子结构求解 | ⭐⭐⭐⭐⭐ |
| **module_relax** | 结构优化 | ⭐⭐⭐⭐ |
| **module_md** | 分子动力学 | ⭐⭐⭐ |

### 计算模块

| 模块 | 功能 |
|------|------|
| **module_hamilt_pw** | 平面波哈密顿量 |
| **module_hamilt_lcao** | 局域轨道哈密顿量 |
| **module_hsolver** | 哈密顿量求解器 |
| **module_elecstate** | 电子态管理 |

### 基础模块

| 模块 | 功能 |
|------|------|
| **module_base** | 基础工具（数学、并行、文件等） |
| **module_basis** | 基组定义 |
| **module_psi** | 波函数操作 |

---

## 关键文件

| 文件 | 模块 | 功能 |
|------|------|------|
| **input_parameter.h** | module_parameter | INPUT 参数结构定义 |
| **parameter.h** | module_parameter | 参数类定义 |
| **input_conv.cpp** | module_io | INPUT 文件读取 |
| **driver.cpp** | source | 主驱动程序 |

---

## 对应 wiki 页面

| 模块 | wiki 页面 |
|------|----------|
| module_parameter | [[abacus-module-parameter]] |
| module_io | [[abacus-module-io]] |
| module_cell | [[extracted/modules/abacus-module-cell]]] |
| module_esolver | [[extracted/modules/abacus-module-esolver]]] |
| module_relax | [[abacus-module-relax]] |

---

## 从源码提取的知识

### 参数定义（input_parameter.h）

| 参数分类 | 参数数 | 关键参数 |
|---------|--------|---------|
| **System** | ~30 | ecutwfc, ntype, calculation |
| **Electronic** | ~40 | scf_nmax, mixing_beta, nspin |
| **Relaxation** | ~15 | force_thr, stress_thr, relax_nmax |
| **MD** | ~20 | 见 md_parameter.h |
| **Output** | ~20 | out_chg, out_band, out_dos |

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*
*Sources: ABACUS source code*