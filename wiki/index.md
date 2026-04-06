# ABACUS Knowledge Wiki 索引

> 知识库导航中心

---

## 快速导航

### 按类别浏览

| 类别 | 路径 | 说明 | 数量 |
|------|------|------|------|
| **参数定义** | [[concepts/parameters/]] | INPUT 参数规则 | 6 |
| **收敛标准** | [[concepts/convergence/]] | SCF/力收敛标准 | 0 |
| **物理检查** | [[concepts/physical-checks/]] | 能量/力范围检查 | 0 |
| **元素特性** | [[entities/elements/]] | 各元素参数推荐 | 4 |
| **赝势** | [[entities/pseudopotentials/]] | 赝势选择指南 | 0 |
| **计算类型** | [[entities/calculation-types/]] | SCF/relax/band 等 | 0 |
| **最佳实践** | [[synthesis/]] | 材料计算最佳实践 | 2 |
| **失败模式** | [[failures/]] | 常见失败及解决方案 | 2 |
| **来源摘要** | [[sources/]] | 源码/论文摘要 | 8 |

---

## 参数索引

### INPUT 参数

| 参数 | 类型 | 范围 | 默认值 | 来源 |
|------|------|------|--------|------|
| [[ecutwfc]] | Real | > 0 | 0 (必设) | [[abacus-module-parameter]] |
| [[scf_nmax]] | Integer | 1-1000+ | 100 | [[abacus-module-parameter]] |
| [[mixing_beta]] | Real | 0-1 | -1 (自动) | [[abacus-module-parameter]] |
| [[kpoints]] | Grid | - | 自动 | [[abacus-module-cell]] |
| [[smearing]] | Real | 0-0.1 | 0.015 | [[abacus-module-parameter]] |
| [[nspin]] | Integer | 1,2,4 | 1 | [[abacus-module-parameter]] |

### STRU 参数

| 参数 | 说明 | 来源 |
|------|------|------|
| lattice_constant | 晶格常数 | [[abacus-module-cell]] |
| atomic_positions | 原子位置 | [[abacus-module-cell]] |
| mag | 原子磁矩 | [[nspin]] |

---

## 元素索引

| 元素 | 类型 | 推荐参数 | 案例 |
|------|------|---------|------|
| [[Fe]] | 磁性金属 | ecutwfc: 80-100 Ry, nspin=2 | [[case-Fe2O3-relax-001]] |
| [[Si]] | 半导体 | ecutwfc: 60-80 Ry | - |
| [[Cu]] | 金属 | ecutwfc: 50-70 Ry, smearing | - |
| [[O]] | 阴离子 | 配合金属元素 | [[case-Fe2O3-relax-001]] |

---

## 计算类型索引

| 类型 | 说明 | 求解器 |
|------|------|--------|
| **scf** | 自洽场计算 | ESolver_KS |
| **relax** | 结构优化 | ESolver_KS + Relax |
| **cell-relax** | 晶胞优化 | ESolver_KS + Relax |
| **nscf** | 非自洽计算 | ESolver_KS |
| **md** | 分子动力学 | ESolver_KS + MD |

---

## 最佳实践索引

| 主题 | 说明 |
|------|------|
| [[metal-relax]] | 金属体系结构优化 |
| [[magnetic-materials]] | 磁性材料计算 |

---

## 失败模式索引

| 失败模式 | 症状 | 常见原因 |
|---------|------|---------|
| [[scf-not-converged]] | SCF 迭代未收敛 | ecutwfc太低/mixing_beta太大 |
| [[force-not-converged]] | 力未达收敛标准 | 结构不合理/阈值太严 |

---

## 来源索引

### ABACUS 源码模块

| 模块 | 功能 | 页面 |
|------|------|------|
| **module_parameter** | 参数定义 | [[abacus-module-parameter]] |
| **module_io** | 输入输出 | [[abacus-module-io]] |
| **module_cell** | 晶胞处理 | [[abacus-module-cell]] |
| **module_esolver** | 电子求解 | [[abacus-module-esolver]] |
| **module_relax** | 结构优化 | [[abacus-module-relax]] |

### 文档

| 文档 | 主题 | 页面 |
|------|------|------|
| ABACUS 官方文档 | INPUT 参数 | [[abacus-docs-input-main]] |
| ABACUS 源码概览 | 模块结构 | [[abacus-source-modules]] |

---

## 统计

```
总页面数: 24
参数定义: 6
元素特性: 4
最佳实践: 2
失败模式: 2
源码模块: 6
```

---

*Created: 2026-04-06*
*Last updated: 2026-04-06*