# 源码分析索引

> ABACUS 模块级别的源码深度解析

---

## 一级模块

| 模块 | 文档 | 说明 |
|------|------|------|
| module_base | [[abacus-module-base]] | 基础工具（数学、并行、内存）|
| module_basis | [[abacus-module-basis]] | 基组（PW/AO/NAO）|
| module_cell | [[abacus-module-cell]] | 单胞管理 |
| module_parameter | [[abacus-module-parameter]] | 参数定义 |
| module_io | [[abacus-module-io]] | 输入输出 |
| module_relax | [[abacus-module-relax]] | 结构优化 |
| module_md | [[abacus-module-md]] | 分子动力学 |
| module_esolver | [[abacus-module-esolver-deep]] | 电子求解器 |
| module_hsolver | [[abacus-module-hsolver-deep]] | 哈密顿求解器 |
| module_elecstate | [[abacus-module-elecstate-deep]] | 电子态 |
| module_hamilt_lcao | [[abacus-module-hamilt-lcao-deep-v2]] | LCAO 哈密顿量 |
| module_hamilt_pw | [[abacus-module-hamilt-pw]] | PW 哈密顿量 |
| module_hamilt_general | [[abacus-module-hamilt-general]] | 通用哈密顿量 |
| module_gint | [[abacus-module-gint-deep]] | 网格积分 |
| module_hcontainer | [[abacus-module-hcontainer-deep]] | 矩阵存储 |
| module_nao | [[abacus-module-nao-deep]] | 数值原子轨道 |
| module_psi | [[abacus-module-psi]] | 波函数 |
| module_lr | [[abacus-module-lr]] | 线性响应 |
| module_ri | [[abacus-module-ri]] | 分辨率恒等近似 |

---

## 二级模块/子模块

| 子模块 | 文档 | 说明 |
|--------|------|------|
| elecstate/potentials | [[abacus-potential-xc-energy]] | Potential 与 XC 能量 |
| elecstate/module_charge | [[abacus-module-charge-extrap]] | 电荷外推 |

---

## 源码分析规范

### 文档模板

```markdown
# module_xxx

> 模块简介

## 基本信息

| 属性 | 值 |
|------|-----|
| 路径 | source/module_xxx/ |
| 功能 | ... |
| 重要性 | ⭐⭐⭐⭐ |

## 核心功能

## 关键函数

## 与其他模块的关系

## 调试建议
```

### 深度分析模板

```markdown
# module_xxx 深度解析

## 架构概览

## 核心数学公式

## 代码调用链

## 调试关键节点

## 测试指南
```

---

*Created: 2026-04-08*
*Purpose: Source analysis index*