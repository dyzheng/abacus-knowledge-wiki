# ABACUS 知识库索引

> 知识库导航中心 - 按可信度分层组织

---

## 目录结构（按可信度）

| 层级 | 目录 | 置信度 | 说明 | 数量 |
|------|------|--------|------|------|
| **EXTRACTED** | [[extracted/]] | 1.0 | AST 提取、源码确定 | 28 |
| └── 模块 | [[extracted/modules/]] | 1.0 | 模块结构（module_cell 等） | 7 |
| └── 参数 | [[extracted/parameters/]] | 1.0 | 参数定义（AST 提取） | 13 |
| └── 源码引用 | [[extracted/source-refs/]] | 1.0 | 源码位置标注 | 8 |
| **INFERRED** | [[inferred/]] | 0.7-0.9 | 推断分析、理论推导 | 59 |
| └── DFPT 理论 | [[inferred/dfpt/]] | 0.8 | DFPT 理论推导 | 23 |
| └── 公式推导 | [[inferred/formulas/]] | 0.9 | 能量公式等 | 1 |
| └── 参数推断 | [[inferred/parameters/]] | 0.7 | 无 AST 的参数说明 | 3 |
| └ 未验证 | [[inferred/unverified/]] | - | 待标注置信度 | 30 |
| **GUIDES** | [[guides/]] | - | 用户指南、最佳实践 | 49 |
| └── 用户指南 | [[guides/user/]] | - | 计算/建模/MD 指南 | 15 |
| └── 开发指南 | [[guides/dev/]] | - | 编译/代码/测试规范 | 19 |
| └── 分析指南 | [[guides/analysis/]] | - | 架构分析/FAQ | 12 |
| └── 问题排查 | [[guides/troubleshooting/]] | - | SCF/力/MPI 调试 | 3 |
| **CASES** | [[cases/]] | - | 计算案例、失败分析 | 13 |
| └── 失败案例 | [[cases/failures/]] | - | SCF/力不收敛 | 3 |
| **ENTITIES** | [[entities/]] | - | 实体数据 | 6 |
| └── 元素 | [[entities/elements/]] | - | Fe/Cu/Si/O 参数推荐 | 4 |
| **META** | [[meta/]] | - | 元数据 | 5 |
| └── 数据 | [[meta/data/]] | - | AST 统计、依赖关系 | 3 |

---

## 核心参数（EXTRACTED）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| [[extracted/parameters/ecutwfc]] | 50 Ry | 截断能 |
| [[extracted/parameters/scf_nmax]] | 100 | SCF 最大迭代 |
| [[extracted/parameters/mixing_beta]] | 0.7 | 混合参数 |
| [[extracted/parameters/nspin]] | 1 | 自旋 |
| [[extracted/parameters/kpoints]] | - | K 点网格 |

---

## 核心模块（EXTRACTED）

| 模块 | 说明 |
|------|------|
| [[extracted/modules/abacus-module-cell]] | 晶胞处理 |
| [[extracted/modules/abacus-module-esolver]] | 电子求解器 |
| [[extracted/modules/abacus-module-hamilt-lcao]] | LCAO 哈密顿量 |

---

## 常见问题（GUIDES）

| 问题 | 解决方案 |
|------|----------|
| SCF 不收敛 | [[cases/failures/scf-not-converged]] |
| 力不收敛 | [[cases/failures/force-not-converged]] |
| MPI 调试 | [[guides/troubleshooting/mpi-debugging]] |

---

*Updated: 2026-04-13 - 目录重构：按可信度分层*
| [[abacus-developer-guide-v02-overview]] | 文档概览、单位换算、基组选择、常见问题速查 |

### 编译指南
| 页面 | 内容 |
|------|------|
| [[compile-guide-developer-v02]] | GCC/Intel/Nvidia/超算/DCU编译方式汇总 |

### 建模与DFT
| 页面 | 内容 |
|------|------|
| [[modeling-guide-developer-v02]] | 赝势/STRU/晶胞优化/数值原子轨道 |
| [[dft-calculation-guide-developer-v02]] | 平面波计算/杂化泛函/收敛性问题解决 |

### 动力学与AI
| 页面 | 内容 |
|------|------|
| [[molecular-dynamics-guide-developer-v02]] | NVT/NPT MD/DeePMD-kit/DPA-3 |
| [[ai-assisted-guide-developer-v02]] | DPGEN/DeePKS-ES/案例教程 |

### 特色功能与后处理
| 页面 | 内容 |
|------|------|
| [[special-features-guide-developer-v02]] | 随机波函数/TDDFT/OFDFT/隐式溶剂 |
| [[post-processing-guide-developer-v02]] | DOS/ELF/Bader/声子/热导/Wannier/Candela |

### 案例与测试
| 页面 | 内容 |
|------|------|
| [[surface-calculation-guide-developer-v02]] | 表面计算:功函数/偶极修正/吸附能/电场 |
| [[test-examples-pw-developer-v02]] | 10个平面波典型算例 |

### 开发规范与模块
| 页面 | 内容 |
|------|------|
| [[development-standards-developer-v02]] | C++规范/Doxygen/格式化/异构计算 |
| [[module-guide-developer-v02]] | ESolver/HSolver/FFT/Pyabacus模块介绍 |

---

## 源码模块索引

### 一级模块

| 模块 | 功能 | 页面 |
|------|------|------|
| **module_parameter** | 参数定义 | [[abacus-module-parameter]] |
| **module_io** | 输入输出 | [[abacus-module-io]] |
| **module_base** | 基础工具 | [[extracted/modules/abacus-module-base]]] |
| **module_basis** | 基组 | [[extracted/modules/abacus-module-basis]]] |
| **module_cell** | 晶胞处理 | [[extracted/modules/abacus-module-cell]]] |
| **module_elecstate** | 电子态 | [[extracted/modules/abacus-module-elecstate]]] |
| **module_esolver** | 电子求解器 | [[extracted/modules/abacus-module-esolver]]] |
| **module_hamilt_general** | 通用哈密顿量 | [[extracted/modules/abacus-module-hamilt-general]]] |
| **module_hamilt_pw** | PW 哈密顿量 | [[abacus-module-hamilt-pw]] |
| **module_hamilt_lcao** | LCAO 哈密顿量 | [[extracted/modules/abacus-module-hamilt-lcao]]] |
| **module_hsolver** | 哈密顿求解器 | [[abacus-module-hsolver]] |
| **module_relax** | 结构优化 | [[abacus-module-relax]] |
| **module_md** | 分子动力学 | [[abacus-module-md]] |
| **module_lr** | 线性响应 | [[abacus-module-lr]] |
| **module_psi** | 波函数 | [[abacus-module-psi]] |
| **module_ri** | 分辨率恒等 | [[abacus-module-ri]] |

### 二级子模块

| 父模块 | 子模块 | 功能 |
|--------|--------|------|
| module_base | module_mixing | 电荷混合算法 |
| module_base | module_device | 设备管理 |
| module_basis | module_pw | 平面波基组 |
| module_basis | module_ao | 原子轨道基组 |
| module_basis | module_nao | 数值原子轨道 |
| module_cell | module_symmetry | 对称性分析 |
| module_elecstate | module_charge | 电荷密度 |
| module_elecstate | module_dm | 密度矩阵 |
| module_hamilt_general | module_xc | 交换相关泛函 |
| module_hamilt_general | module_vdw | 范德华修正 |
| module_hamilt_general | module_ewald | Ewald 求和 |
| module_hamilt_lcao | module_deepks | DeePKS |
| module_hamilt_lcao | module_dftu | DFT+U |
| module_hamilt_lcao | module_gint | 网格积分 |
| module_hamilt_pw | hamilt_pwdft | PW DFT |
| module_hamilt_pw | hamilt_ofdft | OFDFT |
| module_hamilt_pw | hamilt_stodft | 随机DFT |

---

## 参数索引

### INPUT 参数

| 参数 | 类型 | 范围 | 默认值 | 模块来源 |
|------|------|------|--------|---------|
| [[extracted/parameters/ecutwfc]]] | Real | > 0 | 50(PW)/100(LCAO) | module_parameter |
| [[extracted/parameters/scf_nmax]]] | Integer | 1-1000+ | 100 | module_parameter |
| [[extracted/parameters/mixing_beta]]] | Real | 0-1 | 自动(见页面) | module_parameter |
| [[extracted/parameters/nspin]]] | Integer | 1,2,4 | 1 | module_parameter |
| [[smearing_method]] | String | gauss/mp/mv/fd | gauss | module_parameter |
| [[smearing_sigma]] | Real | 0.001-0.1 | 0.015 | module_parameter |
| [[extracted/parameters/kpoints]]] | Grid | - | 自动 | module_cell |
| [[extracted/parameters/force_thr]]] | Real | > 0 | 0.0257 eV/Å | module_parameter |
| [[extracted/parameters/relax_method]]] | String | cg/bfgs/sd | cg | module_parameter |
| [[extracted/parameters/relax_nmax]]] | Integer | > 0 | 50 | module_parameter |

---

## 元素索引

| 元素 | 类型 | 推荐参数 | 案例 |
|------|------|---------|------|
| [[Fe]] | 磁性金属 | ecutwfc: 80-100 Ry, nspin=2 | [[case-Fe2O3-relax-001]] |
| [[Si]] | 半导体 | ecutwfc: 60-80 Ry | - |
| [[Cu]] | 金属 | ecutwfc: 50-70 Ry, smearing | - |
| [[O]] | 阴离子 | 配合金属元素 | [[case-Fe2O3-relax-001]] |

---

## 最佳实践索引

| 主题 | 说明 | 置信度 |
|------|------|--------|
| [[ci-workflow-compile-overview]] | **CI 编译配置概览（开发前必读）** | P0 |
| [[compile-branch-mpi]] | MPI 编译分支详情 | P1 |
| [[compile-branch-gpu]] | GPU 编译分支详情 | P1 |
| [[compile-branch-domestic]] | 国产硬件编译分支详情 | P1 |
| [[compile-branch-libxc]] | LibXC 编译分支详情 | P1 |
| [[compile-branch-libri]] | LibRI 编译分支详情 | P1 |
| [[code-check-mpi]] | MPI 代码检查清单 | P2 |
| [[code-check-gpu]] | GPU 代码检查清单 | P2 |
| [[code-check-libxc]] | LibXC 代码检查清单 | P2 |
| [[code-check-libri]] | LibRI 代码检查清单 | P2 |
| [[code-style-guide]] | **代码规范与范例（统一风格）** | P2 |
| [[build-options-test-coverage]] | 编译选项与测试覆盖分析 | P1 参考 |
| [[metal-relax]] | 金属体系结构优化 | P1 |
| [[magnetic-materials]] | 磁性材料计算 | P1 |

---

## 失败模式索引

| 失败模式 | 症状 | 常见原因 |
|---------|------|---------|
| [[cases/failures/scf-not-converged]]] | SCF 迭代未收敛 | ecutwfc太低/mixing_beta太大 |
| [[cases/failures/force-not-converged]]] | 力未达收敛标准 | 结构不合理/阈值太严 |

---

## 模块依赖图

```
main.cpp
    ↓
driver.cpp
    ↓
module_parameter (参数)
    ↓
module_io (读取 INPUT)
    ↓
module_cell (结构)
    ↓
module_basis (基组)
    ↓
module_elecstate (电子态)
    ↓
module_hamilt_* (哈密顿量)
    ├── module_hamilt_general (XC, vdw, Ewald)
    ├── module_hamilt_pw (PW)
    └── module_hamilt_lcao (LCAO)
    ↓
module_hsolver (求解器)
    ↓
module_esolver (SCF)
    ├── relax → module_relax
    └── md → module_md
```

---

## 统计

```
总页面数: 160
参数定义: 11
元素特性: 4
最佳实践: 23
失败模式: 2
源码模块: 28
来源摘要: 28
案例文档: 8
开发者手册V0.2提取: 12页 (23.4KB)
```

---

*Created: 2026-04-06*
*Last updated: 2026-04-13*
---

## 案例分析

- [GaAs 5×5×5 超胞受力异常 - FFT 网格问题](cases/force-anomaly-gaas-supercell-fft-grid.md) ✅


### DFT+U 相关

- [DFT+U 常见问题](synthesis/dftu-faq.md) ✅

