# 电荷密度的状态

> SCF 迭代中电荷密度的多态表示

---

## 概述

在 SCF（自洽场）迭代中，电荷密度（ρ）经历多个状态转换。这些状态**不是不同的电荷密度**，而是**同一物理量在不同迭代阶段的表现**。

---

## 状态定义

| 状态 | 属性 stage | 说明 | 置信度 | 来源 |
|------|-----------|------|--------|------|
| **rho_in** | in | 输入电荷密度，当前迭代的初始值 | EXTRACTED (1.0) | AST 提取 |
| **rho_out** | out | 输出电荷密度，KS 求解后的结果 | EXTRACTED (1.0) | AST 提取 |
| **rho_mix** | mix | 混合电荷密度，rho_in 和 rho_out 的混合 | INFERRED (0.7) | 依赖 mixing_beta |
| **rho_symm** | symm | 对称化电荷密度，应用晶体对称性后的结果 | EXTRACTED (1.0) | AST 提取 |

---

## 状态转换关系

```
rho_in ──solves_to(EXTRACTED)──> rho_out
                                        │
                                        ├──mixed_to(INFERRED)──> rho_mix
                                        │                              │
                                        │                              └──symmetrized_to(EXTRACTED)──> rho_symm
                                        │
                                        └──symmetrized_to(EXTRACTED)──> rho_symm (if no mixing)
```

### 转换详情

| 转换 | 源 → 目标 | 函数 | 置信度 | 条件 |
|------|----------|------|--------|------|
| **solves_to** | in → out | `hamilt2density()` | EXTRACTED | 无 |
| **mixed_to** | out → mix | `mix_rho()` | INFERRED | mixing_beta > 0 |
| **symmetrized_to** | mix → symm | `Symmetry_rho::begin()` | EXTRACTED | symmetry = 1 |

---

## 物理意义

### rho_in → rho_out（求解）

**物理过程**：
1. 从 rho_in 构建有效势 V_eff
2. 求解 Kohn-Sham 方程：H|ψ⟩ = ε|ψ⟩
3. 从波函数计算 rho_out：ρ_out = Σ|ψ|²

**数学表达**：
```
rho_out = F[rho_in]
```
其中 F 是 KS 映射。

**源码位置**：
- `module_esolver/esolver_ks.cpp`
- `module_hsolver/hsolver_pw.cpp`
- `module_hsolver/hsolver_lcao.cpp`

### rho_out → rho_mix（混合）

**物理意义**：混合输入和输出电荷密度，稳定 SCF 收敛

**数学表达**（简单混合）：
```
rho_mix = (1-β) * rho_in + β * rho_out
```
或更复杂的 Broyden/Pulay 混合。

**关键参数**：
| 参数 | 说明 | 默认值 |
|------|------|--------|
| mixing_beta | 混合参数 | 自动选择 |
| mixing_type | 混合方法 | broyden |

**源码位置**：
- `module_base/module_mixing/mixing.cpp`

**注意**：置信度为 INFERRED，因为混合参数影响结果。

### rho_mix → rho_symm（对称化）

**物理意义**：应用晶体对称性，确保电荷密度符合晶格对称性

**处理步骤**：
1. FFT：ρ(r) → ρ(G)（实空间 → 倒空间）
2. 对称化：ρ(G) → ρ_symm(G)
3. IFFT：ρ_symm(G) → ρ_symm(r)

**关键参数**：
| 参数值 | 效果 |
|--------|------|
| symmetry = 1 | 执行对称化（SCF 默认） |
| symmetry = 0 | 不执行对称化（MD 强制） |

**源码位置**：
- `module_cell/module_symmetry/symmetry_rho.cpp`

**重要影响**：
- rho_symm 的局域分布与 rho_mix 不同
- E_xc 和 E_hartree 使用 rho_symm 计算

**⚠️ FFT 网格要求**：
对称化要求 FFT 网格与点群对称性兼容：

| 点群 | FFT 网格要求 | 常见问题 |
|------|------------|---------|
| 立方 (T_d, O_h) | **4 的倍数** | 5×5×5 超胞可能产生 243 网格 |
| 六角 (C_6v) | 6 的倍数 | - |
| 四方 (C_4v) | 4 的倍数 | - |

**案例**：GaAs 5×5×5 超胞，FFT 网格 243×243×243（不是 4 的倍数），导致 Ga 原子受力非零。

详见：`wiki/cases/force-anomaly-gaas-supercell-fft-grid.md`

---

## 与能量计算的关系

| 能量项 | 使用的状态 | 原因 |
|--------|-----------|------|
| **E_band** | rho_in | 波函数能量 |
| **E_hartree** | rho_symm | 依赖局域分布 |
| **E_xc** | rho_symm | 依赖局域分布 |
| **deband** | rho_symm | 能量修正项 |

**关键洞察**：E_xc 和 E_hartree 使用 rho_symm 而非 rho_out，因为对称化改变了局域分布。

---

## 状态机视角

SCF 迭代可以看作状态机：

```
┌─────────────────────────────────────────────────────────────┐
│                     SCF Iteration State Machine             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────┐   solve    ┌─────────┐   mix     ┌─────────┐  │
│  │ rho_in  │──────────>│ rho_out │──────────>│ rho_mix │  │
│  └─────────┘           └─────────┘           └─────────┘  │
│       ↑                      │                     │      │
│       │                      │ symmetrize          │      │
│       │                      ↓                     ↓      │
│       │               ┌───────────┐         ┌───────────┐ │
│       │               │ rho_symm  │────────>│ rho_in    │ │
│       │               └───────────┘ next    │ (next)    │ │
│       │                            iteration└───────────┘ │
│       │                                         │         │
│       └─────────────────────────────────────────┘         │
│                        (if not converged)                  │
│                                                            │
└─────────────────────────────────────────────────────────────┘
```

### 状态图数据

**数据文件**: `graphify-out/state_graph.json`

**生成命令**:
```bash
python3 tools/generate_state_graph.py
```

**当前数据**:
- 节点数: 12（3 次迭代 × 4 个状态）
- 边数: 11（转换边 + 迭代边）
- 置信度: 3 EXTRACTED, 1 INFERRED per iteration

---

## 常见问题

### Q1: 为什么 E_xc 使用 rho_symm 而非 rho_out？

**A**: E_xc = ∫ρ(r)ε_xc(r)dr 依赖局域电荷分布。Symmetry_rho 操作改变了 rho 的局域分布，使其符合晶体对称性。因此 E_xc 必须使用 rho_symm。

### Q2: MD 计算中为什么 symmetry = 0？

**A**: 在 MD 中，原子移动破坏了晶格对称性，因此不能应用对称性操作。强制 symmetry = 0。

### Q3: 如何判断 rho_in 和 rho_out 的收敛程度？

**A**: 计算残差 R = |rho_out - rho_in|，当 R < scf_thr 时认为收敛。

---

## 配置文件

状态转换的完整定义见：
- `schema/transformation_config.yaml`

---

## 来源

- **配置定义**: `schema/transformation_config.yaml` (EXTRACTED)
- **源码分析**: AST 提取 (EXTRACTED)
- **物理意义**: SCF 理论 (EXTRACTED)
- **混合关系**: 依赖参数 (INFERRED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-09*
*Version: 1.0*
*Based on: R1-R4 辩论结论*