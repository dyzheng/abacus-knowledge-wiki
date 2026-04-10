# ABACUS 知识库索引

> 知识库导航中心

---

## 快速导航

### 按类别浏览

| 类别 | 路径 | 说明 | 数量 |
|------|------|------|------|
| **参数定义** | [[concepts/parameters/]] | INPUT 参数规则 | 11 |
| **收敛标准** | [[concepts/convergence/]] | SCF/力收敛标准 | 0 |
| **物理量状态** | [[concepts/physical-quantities/]] | 电荷密度等物理量的多态表示 | 1 |
| **元素特性** | [[entities/elements/]] | 各元素参数推荐 | 4 |
| **赝势** | [[entities/pseudopotentials/]] | 赝势选择指南 | 0 |
| **计算类型** | [[entities/calculation-types/]] | SCF/relax/band 等 | 0 |
| **最佳实践** | [[synthesis/]] | 材料计算最佳实践 | 11 |
| **失败模式** | [[failures/]] | 常见失败及解决方案 | 2 |
| **调试指南** | [[debugging/]] | MPI/GPU/段错误调试 | 2 |
| **验证方案** | [[validation/]] | 数值正确性验证 | 1 |
| **开发规范** | [[development/]] | 代码风格/测试/性能/P0实施 | 8 |
| **LLM Wiki 合规** | [[synthesis/]] | LLM Wiki 架构分析 | 1 |
| **源码模块** | [[sources/]] | 源码/论文摘要 | 27 |
| **数据文件** | [[data/]] | 结构化数据（含 AST 提取） | 3 |
| **Schema** | [[schema/]] | AGENTS.md + 模板 | 4 |
| **Tools** | [[tools/]] | 编译/索引/Lint | 3 |

---

## 源码模块索引

### 一级模块

| 模块 | 功能 | 页面 |
|------|------|------|
| **module_parameter** | 参数定义 | [[abacus-module-parameter]] |
| **module_io** | 输入输出 | [[abacus-module-io]] |
| **module_base** | 基础工具 | [[abacus-module-base]] |
| **module_basis** | 基组 | [[abacus-module-basis]] |
| **module_cell** | 晶胞处理 | [[abacus-module-cell]] |
| **module_elecstate** | 电子态 | [[abacus-module-elecstate]] |
| **module_esolver** | 电子求解器 | [[abacus-module-esolver]] |
| **module_hamilt_general** | 通用哈密顿量 | [[abacus-module-hamilt-general]] |
| **module_hamilt_pw** | PW 哈密顿量 | [[abacus-module-hamilt-pw]] |
| **module_hamilt_lcao** | LCAO 哈密顿量 | [[abacus-module-hamilt-lcao]] |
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
| [[ecutwfc]] | Real | > 0 | 50(PW)/100(LCAO) | module_parameter |
| [[scf_nmax]] | Integer | 1-1000+ | 100 | module_parameter |
| [[mixing_beta]] | Real | 0-1 | 自动(见页面) | module_parameter |
| [[nspin]] | Integer | 1,2,4 | 1 | module_parameter |
| [[smearing_method]] | String | gauss/mp/mv/fd | gauss | module_parameter |
| [[smearing_sigma]] | Real | 0.001-0.1 | 0.015 | module_parameter |
| [[kpoints]] | Grid | - | 自动 | module_cell |
| [[force_thr]] | Real | > 0 | 0.0257 eV/Å | module_parameter |
| [[relax_method]] | String | cg/bfgs/sd | cg | module_parameter |
| [[relax_nmax]] | Integer | > 0 | 50 | module_parameter |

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
| [[scf-not-converged]] | SCF 迭代未收敛 | ecutwfc太低/mixing_beta太大 |
| [[force-not-converged]] | 力未达收敛标准 | 结构不合理/阈值太严 |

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
总页面数: 35
参数定义: 6
元素特性: 4
最佳实践: 2
失败模式: 2
源码模块: 16
来源摘要: 3
案例文档: 2
```

---

*Created: 2026-04-06*
*Last updated: 2026-04-06*
---

## 案例分析

- [GaAs 5×5×5 超胞受力异常 - FFT 网格问题](cases/force-anomaly-gaas-supercell-fft-grid.md) ✅


### DFT+U 相关

- [DFT+U 常见问题](synthesis/dftu-faq.md) ✅

