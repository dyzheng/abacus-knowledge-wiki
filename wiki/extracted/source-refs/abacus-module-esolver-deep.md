# module_esolver 深度解析

> 电子求解器 - DFT 计算的主控模块

---

## SCF 循环核心流程

### 整体架构

```
ESolver_KS_LCAO (LCAO 电子求解器)
    │
    ├── before_all_runners()  ← 初始化（只执行一次）
    │       ├── 初始化 ElecState
    │       ├── init_basis_lcao()  ← 轨道基组
    │       ├── 初始化密度矩阵
    │       ├── 初始化 HamiltLCAO
    │       └── 初始化电荷密度
    │
    ├── runner()  ← 主循环
    │       └── before_scf() → iter_scf() → after_scf()
    │
    └── iter_scf()  ← SCF 迭代
            ├── iter_init()      ← 每步初始化
            ├── hamilt2density() ← H → ρ
            ├── iter_finish()    ← 混合、收敛检查
            └── 循环直到收敛
```

### SCF 迭代详解

```cpp
// esolver_ks.cpp 中的核心逻辑

void iter_scf() {
    for (int iter = 1; iter <= maxniter; iter++) {
        // 1. 初始化本步迭代
        iter_init(ucell, istep, iter);
            ↓
        diag_ethr = set_diagethr(...)  // 设置对角化阈值

        // 2. H → ψ → ρ (核心计算)
        hamilt2density(ucell, istep, iter, diag_ethr);
            ↓
        hamilt2density_single()  // 调用 hsolver
            ↓
        // 3. 计算收敛性
        drho = p_chgmix->get_drho(pelec->charge, nelec);
        conv_esolver = (drho < scf_thr);

        // 4. 电荷混合
        if (!conv_esolver) {
            p_chgmix->mix_rho(pelec->charge);  // 更新 ρ
        }

        // 5. 更新势能
        update_pot(ucell, istep, iter);

        // 6. 检查收敛
        if (conv_esolver) break;
    }
}
```

---

## 核心数学公式

### 1. Kohn-Sham 方程

$$\hat{H}[\rho] \psi_i = \epsilon_i \psi_i$$

**求解流程**:

```
H(ρ_in) → 对角化 → {ψ_i, ε_i} → 构造 ρ_out → 混合 → ρ_in_new
```

### 2. 电荷密度构造

$$\rho(\mathbf{r}) = \sum_i f_i |\psi_i(\mathbf{r})|^2$$

**LCAO 实现**（`cal_dm_psi.cpp`）:

```cpp
// 密度矩阵: DM(k) = ψ(k) × f(k) × ψ†(k)
// 电荷密度: ρ(r) = Σ_k DM(k) × φ(r) × φ*(r)
```

### 3. 收敛判据

**密度收敛**:

$$\delta\rho = \frac{\int |\rho_{\text{out}} - \rho_{\text{in}}|^2 d\mathbf{r}}{\int \rho_{\text{in}} d\mathbf{r}} < \text{scf\_thr}$$

**能量收敛**（可选）:

$$|\Delta E| < \text{scf\_ene\_thr}$$

### 4. 电荷混合

**简单混合**:

$$\rho_{\text{new}} = \beta \rho_{\text{out}} + (1-\beta) \rho_{\text{in}}$$

**Pulay 混合**:

```cpp
// 使用历史残差加速收敛
// p_chgmix->mix_rho() 实现
```

---

## 关键函数详解

### before_scf()

**职责**: 初始化 SCF 循环前的状态

```cpp
void ESolver_KS_LCAO::before_scf(UnitCell& ucell, int istep) {
    // 1. 调用父类方法
    ESolver_KS<TK>::before_scf(ucell, istep);

    // 2. 搜索邻近原子
    atom_arrange::search(search_pbc, gd, ucell, search_radius);

    // 3. 初始化网格
    GridT.set_pbc_grid(...);

    // 4. 初始化 psi（波函数）
    if (psi == nullptr) {
        psi = new Psi<TK>(nsk, ncol, nrow);
    }

    // 5. 准备网格积分
    LCAO_domain::grid_prepare(GridT, GG, GK, ...);

    // 6. 初始化哈密顿量
    p_hamilt = new HamiltLCAO<TK, TR>(...);
}
```

### hamilt2density()

**职责**: 从哈密顿量得到电荷密度

```cpp
void ESolver_KS::hamilt2density(ucell, istep, iter, ethr) {
    // 1. 对角化 H(k) → ψ(k), ε(k)
    hamilt2density_single(ucell, istep, iter, diag_ethr);

    // 2. 计算收敛指标
    drho = p_chgmix->get_drho(pelec->charge, nelec);

    // 3. 如果误差太大，重新对角化
    if (hsolver_error > drho) {
        diag_ethr = reset_diag_ethr(...);
        hamilt2density_single(...);  // 重新计算
    }
}
```

### iter_finish()

**职责**: 完成本步迭代，混合电荷

```cpp
void ESolver_KS::iter_finish(ucell, istep, iter) {
    // 1. 计算磁化强度（nspin=2）
    ucell.magnet.compute_magnetization(...);

    // 2. 检查收敛
    conv_esolver = (drho < scf_thr);

    // 3. 电荷混合
    if (!conv_esolver) {
        p_chgmix->mix_rho(pelec->charge);
    }

    // 4. 更新势能
    update_pot(ucell, istep, iter);

    // 5. 计算能量
    pelec->cal_energies(1);  // Harris-Foulkes
    pelec->cal_energies(2);  // Kohn-Sham

    // 6. 输出信息
    pelec->print_etot(...);
}
```

---

## 关键问题与解答

### Q1: 对角化阈值 diag_ethr 如何动态调整？

**源码逻辑**（`esolver_ks.cpp:490-540`）:

```cpp
// 初始阈值设置
if (iter == 1) {
    diag_ethr = 0.1 * scf_thr / nelec;
}

// 如果 hsolver_error > drho，提高精度
if (hsolver_error > drho) {
    diag_ethr = reset_diag_ethr(..., drho);
    // 重新对角化
}
```

**物理意义**:
- 对角化误差应该小于 SCF 收敛阈值
- 否则对角化误差会掩盖真实的收敛

### Q2: 电荷混合何时触发？

**判断条件**:

```cpp
// 不混合的情况
if (drho < hsolver_error) {
    // 对角化误差主导，不混合
}
else if (conv_esolver) {
    // 已收敛，不混合
}
else if (mixing_restart_step && iter == mixing_restart_step - 1) {
    // 重启步骤，不混合
}
else {
    // 正常混合
    p_chgmix->mix_rho(pelec->charge);
}
```

### Q3: 如何判断 SCF 收敛？

**收敛条件**:

```cpp
conv_esolver = (drho < scf_thr);

// 可选的能量阈值
if (scf_ene_thr > 0.0) {
    conv_esolver &= (|etot_delta| < scf_ene_thr);
}

// DFT+U 需要额外检查 U 收敛
if (dft_plus_u) {
    conv_esolver &= dftu.u_converged();
}
```

### Q4: before_scf 和 runner 的调用时机？

```
主程序:
    before_all_runners()  ← 只执行一次
    for (istep = 0; istep < nstep; istep++) {
        runner(istep)
            ↓
        before_scf(istep)
        iter_scf(istep)  ← SCF 循环
        after_scf(istep)
    }
    after_all_runners()
```

---

## 调试关键节点

### 1. 初始化阶段

```cpp
// 检查位置: before_all_runners() 之后

□ psi 分配正确吗？
    - nsk = nspin (gamma) 或 nks (multi-k)
    - ncol = nbands 或 pv.ncol
    - nrow = pv.nrow

□ p_hamilt 初始化成功吗？

□ 电荷密度初始化正确吗？
```

**诊断代码**:

```cpp
std::cout << "=== Init Status ===" << std::endl;
std::cout << "psi size: " << psi->size() << std::endl;
std::cout << "nsk: " << psi->get_nk() << std::endl;
std::cout << "nbands: " << psi->get_nbands() << std::endl;
std::cout << "nrow: " << psi->get_nbands() << std::endl;
std::cout << "nelec: " << pelec->nelec << std::endl;
```

### 2. SCF 迭代阶段

```cpp
// 每步迭代检查

□ diag_ethr 合理吗？
    - 初始: ~0.1 * scf_thr / nelec
    - 后续: 动态调整

□ drho 变化趋势？
    - 应该单调下降或震荡下降

□ 混合是否正确？
    - rho 变化是否合理
```

**诊断代码**:

```cpp
// 在 iter_finish() 中添加
std::cout << "=== SCF iter " << iter << " ===" << std::endl;
std::cout << "diag_ethr: " << diag_ethr << std::endl;
std::cout << "drho: " << drho << std::endl;
std::cout << "etot: " << pelec->f_en.etot * Ry_to_eV << " eV" << std::endl;
std::cout << "etot_delta: " << pelec->f_en.etot_delta * Ry_to_eV << " eV" << std::endl;
std::cout << "conv_esolver: " << conv_esolver << std::endl;
```

### 3. 收敛问题诊断

```cpp
// SCF 不收敛时检查

□ drho 震荡？
    - mixing_beta 太大
    - 尝试减小 mixing_beta

□ drho 不下降？
    - 结构问题
    - 检查初始电荷

□ 能量震荡？
    - mixing 问题
    - 检查 mixing_type
```

**诊断代码**:

```cpp
// 记录历史
static std::vector<double> drho_history;
drho_history.push_back(drho);

if (drho_history.size() > 10) {
    // 检查是否震荡
    int n_osc = 0;
    for (int i = 1; i < drho_history.size(); i++) {
        if (drho_history[i] > drho_history[i-1]) n_osc++;
    }
    if (n_osc > drho_history.size() / 2) {
        std::cout << "WARNING: drho oscillating!" << std::endl;
    }
}
```

### 4. 内存问题

```cpp
// 内存估算

□ psi 大小: nsk × nbands × nrow × sizeof(TK)
□ charge 大小: nspin × nrxx × sizeof(double)
□ H(k) 大小: nrow × ncol × sizeof(TK)
```

---

## 与其他模块的关系

### 依赖关系

```
module_parameter (参数)
    ↓
module_esolver
    ↓
├── module_nao (轨道基组) → before_all_runners
├── module_hamilt_lcao (哈密顿量) → before_scf, update_pot
├── module_hsolver (对角化) → hamilt2density
├── module_elecstate (电子态) → 电荷密度、能量
└── module_io (输入输出) → 结果输出
```

### 核心数据流

```
参数输入
    ↓
ESolver_KS_LCAO::before_all_runners()
    ├── 初始化 ElecState
    ├── 初始化 HamiltLCAO
    └── 初始化电荷密度
    ↓
ESolver_KS::runner()
    ↓
iter_scf 循环:
    ├── HamiltLCAO::updateHk() → H(k), S(k)
    ├── HSolverLCAO::solve() → ψ(k), ε(k)
    ├── ElecState::psiToRho() → ρ
    ├── Charge_Mixing::mix_rho() → ρ_new
    └── Potential::update_from_charge() → V_new
    ↓
ESolver_KS::after_scf()
    └── 输出结果
```

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `esolver_ks.h` | KS 求解器基类 |
| `esolver_ks.cpp` | SCF 循环实现 |
| `esolver_ks_lcao.h` | LCAO 求解器 |
| `esolver_ks_lcao.cpp` | LCAO 初始化 |
| `lcao_before_scf.cpp` | before_scf 实现 |
| `lcao_others.cpp` | 其他方法 |

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_esolver` 对应源码 `source_esolver`

- 主目录: `source/source_esolver/` 或 `source/module_esolver/`
- 关键文件:
  - `esolver_ks.h/cpp` - KS 求解器基类和 SCF 循环
  - `esolver_ks_lcao.h/cpp` - LCAO 求解器
  - `lcao_before_scf.cpp` - before_scf 实现

### AST 数据

- `graphify-out/source_esolver_ast.json` (EXTRACTED)

### 推断依据

- 流程图和公式来自源码注释 (INFERRED, 0.9)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Depth: SCF loop analysis*
*Sources: ABACUS source code*