# module_esolver

> ABACUS 电子结构求解器模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_esolver/ |
| **功能** | 电子结构求解器框架 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 核心求解器

| 求解器 | 类型 | 功能 |
|--------|------|------|
| **esolver_ks.cpp** | KSDFT | Kohn-Sham DFT |
| **esolver_of.cpp** | OFDFT | 轨道自由 DFT |
| **esolver_sdft.cpp** | SDFT | 随机 DFT |
| **esolver_lj.cpp** | LJ | Lennard-Jones |
| **esolver_dp.cpp** | DP | DeePMD |

---

## ESolver_KS 结构

Kohn-Sham DFT 求解器的核心流程：

```
Init()          # 初始化
    ↓
Run()           # SCF 循环
    ↓
PostProcess()   # 后处理
    ↓
Write_Output()  # 输出结果
```

---

## SCF 循环流程

```
1. 初始化电荷密度 ρ
2. 计算哈密顿量 H[ρ]
3. 求解 Hψ = εψ
4. 更新电荷密度 ρ_new
5. 混合: ρ = β·ρ_new + (1-β)·ρ_old
6. 检查收敛: |Δρ| < scf_thr ?
   - 是 → 收敛，退出
   - 否 → 返回步骤2
```

---

## 与其他模块的关系

```
module_esolver
    ├── module_parameter (读取参数)
    ├── module_hsolver (求解哈密顿量)
    ├── module_elecstate (管理电子态)
    ├── module_hamilt_pw (PW 哈密顿量)
    └── module_hamilt_lcao (LCAO 哈密顿量)
```

---

## 关键参数

| 参数 | 作用 |
|------|------|
| **scf_nmax** | 最大 SCF 迭代次数 |
| **scf_thr** | SCF 收敛阈值 |
| **mixing_beta** | 电荷混合参数 |
| **mixing_mode** | 混合方法 |

---

## 计算类型

| calculation | 求解器方法 |
|-------------|----------|
| **scf** | 单点 SCF |
| **relax** | SCF + 离子弛豫 |
| **cell-relax** | SCF + 晶胞优化 |
| **nscf** | 非自洽计算 |
| **md** | SCF + 分子动力学 |

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_esolver` 对应源码 `source_esolver`

- 主目录: `source/source_esolver/` 或 `source/module_esolver/`
- 关键文件:
  - `esolver_ks.h/cpp` - Kohn-Sham DFT 求解器
  - `esolver_of.h/cpp` - OFDFT 求解器

### AST 数据

- `graphify-out/source_esolver_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*
*Source: abacus-develop/source/module_esolver/*