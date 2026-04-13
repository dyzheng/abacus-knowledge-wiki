# 参数-模块依赖关系图

> 基于 AST 提取的参数与模块关系（置信度: EXTRACTED, 1.0）

---

## 核心发现

从 AST 提取分析 module_parameter 的使用情况：

| 模块 | 导入次数 | 置信度 | 说明 |
|------|---------|--------|------|
| **module_elecstate** | 48 | EXTRACTED (1.0) | 电子态计算，频繁使用参数 |
| **module_cell** | 38 | EXTRACTED (1.0) | 晶胞处理，读取结构参数 |
| **module_hsolver** | 23 | EXTRACTED (1.0) | 哈密顿求解器 |
| **module_esolver** | 17 | EXTRACTED (1.0) | 电子求解器主控 |
| **module_parameter** | 4 | EXTRACTED (1.0) | 内部引用 |

---

## 模块依赖层次

```
                    main.cpp
                        ↓
                module_parameter
                        ↓
        ┌───────────────┼───────────────┐
        ↓               ↓               ↓
  module_esolver   module_cell   module_elecstate
        ↓               ↓               ↓
  module_hsolver   ┌───┴───┐    module_charge
        ↓          ↓       ↓         ↓
  ESolver_KS    klist   unitcell   Charge_Mixer
        ↓          ↓       ↓         ↓
    scf_nmax    kpoints  lattice   mixing_beta
```

---

## 参数定义位置（AST 提取）

| 参数 | 定义文件 | 模块 | 置信度 |
|------|---------|------|--------|
| **ecutwfc** | input_parameter.h | module_parameter | EXTRACTED (1.0) |
| **scf_nmax** | input_parameter.h | module_parameter | EXTRACTED (1.0) |
| **mixing_beta** | input_parameter.h | module_parameter | EXTRACTED (1.0) |
| **nspin** | input_parameter.h | module_parameter | EXTRACTED (1.0) |
| **kpoints** | klist.cpp | module_cell | EXTRACTED (1.0) |

---

## 高度节点分析

AST 提取的节点度数（连接数）揭示核心文件：

| 节点 | 度数 | 类型 | 模块 | 说明 |
|------|------|------|------|------|
| **parameter.cpp** | 126 | 源文件 | module_parameter | 参数处理核心 |
| **unitcell.cpp** | 72 | 源文件 | module_cell | 晶胞核心实现 |
| **klist.cpp** | 37 | 源文件 | module_cell | K 点列表处理 |
| **ESolver_KS** | 25+ | 类 | module_esolver | SCF 求解器主类 |

---

## 跨模块调用链（INFERRED）

基于 AST 提取的 calls 关系推断参数传递路径：

```
parameter.cpp:set_input_nbands()
    ↓ calls (INFERRED, 0.8)
ESolver_KS::init_after_vc()
    ↓ calls (INFERRED, 0.7)
hsolver::DiagoIter()
    ↓ calls (INFERRED, 0.6)
elecstate::Psi()
```

**置信度说明**：
- EXTRACTED (1.0): 确定性导入关系
- INFERRED (0.8): 合理推断的调用关系

---

## 模块边界（社区检测）

基于 AST 的 imports/contains 边密度，自动检测的模块边界：

| 社区 | 核心节点 | 凝聚度 | 说明 |
|------|---------|--------|------|
| **社区 0** | parameter.cpp, input_parameter.h | 高 | 参数定义层 |
| **社区 1** | unitcell.cpp, klist.cpp, symmetry.cpp | 中 | 晶胞处理层 |
| **社区 2** | ESolver_KS, hsolver.cpp | 中 | 求解器层 |
| **社区 3** | Charge, elecstate.cpp | 高 | 电子态层 |

---

## 数据来源

- **AST 提取**: `graphify-out/abacus_ast_v2.json`
- **提取时间**: 2026-04-09
- **Token 成本**: 0（AST = 免费）
- **覆盖模块**: 5 个核心模块

---

## 来源

> **置信度**: EXTRACTED (1.0)

---


*Created: 2026-04-09*
*Method: Graphify AST extraction + community detection*
*Confidence: 91.7% EXTRACTED, 8.3% INFERRED*