# ABACUS 知识库完整导图

> 基于 ABACUS 源码的深度知识体系

---

## 知识链全景图

```
┌─────────────────────────────────────────────────────────────────────┐
│                        用户请求: LCAO 计算                            │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_parameter] 参数定义                                          │
│     ├── ecutwfc, scf_nmax, mixing_beta, nspin, ...                  │
│     └── 11 个核心参数已记录                                           │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_nao] 轨道基组 ✅                                              │
│     ├── TwoCenterBundle: overlap_orb, kinetic_orb, overlap_orb_beta  │
│     ├── 双中心积分: I(R) = Σ G·S_l(R)/R^l · R^lY_lm                 │
│     ├── Gaunt 系数: 选择定则 |l1-l2| ≤ l ≤ l1+l2                     │
│     └── 调试: orb_cutoff, nchi, lmax                                 │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_hcontainer] 矩阵存储 ✅                                       │
│     ├── HContainer<T>: 连续内存池，稀疏存储                           │
│     ├── AtomPair<T>: (I,J,R) 索引的矩阵块                            │
│     ├── 内存 = nnr × sizeof(T)                                       │
│     └── 调试: size_atom_pairs, get_nnr, NaN检查                      │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_hamilt_lcao] 哈密顿量 ✅                                      │
│     ├── HamiltLCAO: H(R), S(R), H(k), S(k)                           │
│     ├── Operator 链: Ekinetic, Nonlocal, Veff, DFTU, EXX             │
│     ├── H(k) = Σ_R H(R) · exp(ik·R·2π)                               │
│     └── 调试: hr_done, hRS2, current_spin                            │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_esolver] 主控循环 ✅                                          │
│     ├── ESolver_KS_LCAO: before_all_runners, iter_scf                │
│     ├── SCF 循环: H→ψ→ρ→mix→V→E                                      │
│     ├── 收敛: drho < scf_thr, |ΔE| < scf_ene_thr                     │
│     └── 调试: diag_ethr, conv_esolver, etot_delta                    │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_hsolver] 对角化 ✅                                            │
│     ├── HSolverLCAO: genelpa, scalapack, cusolver                    │
│     ├── 广义特征值: H(k)ψ = S(k)ψ·ε                                  │
│     ├── 求解器选择: 体系大小 → genelpa (快) / pexsi (大体系)          │
│     └── 调试: 特征值排序, 残差, 条件数                                │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_elecstate] 电子态 ✅                                          │
│     ├── ElecStateLCAO: charge, pot, DM, f_en                         │
│     ├── psiToRho: ψ → DM(k) → DM(R) → ρ(r)                           │
│     ├── 能量: E = E_kin + E_nl + E_H + E_xc + ...                    │
│     └── 调试: 电子数守恒, 负电荷, 费米能级                            │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│ [module_gint] 网格积分 ✅                                             │
│     ├── Gint: cal_gint (vlocal/rho/force/tau)                        │
│     ├── V_μν = ∫ φ_μ*(r) V_eff(r) φ_ν(r) dr                          │
│     ├── ρ(r) = Σ_μν D_μν(R) φ_μ(r) φ_ν*(r-R)                        │
│     └── 调试: max_atom, 电子数, hRGint                                │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         输出: 能量、力、电荷密度                        │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 核心数学公式汇总

| 公式 | 模块 | 用途 |
|------|------|------|
| $H(k) = \sum_R H(R) e^{i\mathbf{k}\cdot\mathbf{R}}$ | hamilt_lcao | 实空间到倒空间 |
| $I(R) = \sum_{lm} G \frac{S_l(R)}{R^l} R^l Y_{lm}$ | nao | 双中心积分 |
| $H\psi = S\psi\epsilon$ | hsolver | 广义特征值问题 |
| $\rho(\mathbf{r}) = \sum_{\mu\nu} D_{\mu\nu} \phi_\mu \phi_\nu^*$ | elecstate | 电荷密度 |
| $E = E_{kin} + E_{nl} + E_H + E_{xc} + ...$ | elecstate | 总能量 |
| $V_{\mu\nu} = \int \phi_\mu^* V_{eff} \phi_\nu$ | gint | 势矩阵元 |
| $\delta\rho = \frac{\int|\rho_{out}-\rho_{in}|^2}{\int\rho_{in}}$ | esolver | 收敛判据 |

---

## 调试检查清单

### SCF 不收敛

```cpp
// 1. 检查 hr_done
std::cout << "hr_done: " << hr_done << std::endl;

// 2. 检查 diag_ethr
std::cout << "diag_ethr: " << diag_ethr << std::endl;

// 3. 检查 mixing_beta
std::cout << "mixing_beta: " << mixing_beta << std::endl;

// 4. 检查电子数
std::cout << "Total electrons: " << total_charge << std::endl;
```

### 能量异常

```cpp
// 1. 检查各项能量
std::cout << "E_kin: " << f_en.eband * Ry_to_eV << " eV" << std::endl;
std::cout << "E_H: " << f_en.hartree_energy * Ry_to_eV << " eV" << std::endl;
std::cout << "E_xc: " << f_en.xc_energy * Ry_to_eV << " eV" << std::endl;

// 2. 检查能量差
std::cout << "Delta E: " << f_en.etot_delta * Ry_to_eV << " eV" << std::endl;
```

### 内存不足

```cpp
// 1. 检查 HContainer
std::cout << "HR memory: " << HR.get_memory_size() / 1024.0 / 1024.0 << " MB" << std::endl;

// 2. 检查网格积分
std::cout << "hRGint memory: " << hRGint->get_memory_size() / 1024.0 / 1024.0 << " MB" << std::endl;

// 3. 检查双中心表格
std::cout << "TwoCenterTable: " << table.memory() / 1024.0 / 1024.0 << " MB" << std::endl;
```

---

## 参数推荐速查

| 场景 | 关键参数 | 推荐值 |
|------|---------|--------|
| **SCF 不收敛** | mixing_beta | 0.1-0.3 |
| **金属体系** | smearing_method | mp |
| **磁性材料** | nspin | 2 |
| **大体系** | ks_solver | pexsi |
| **高精度** | ecutwfc | 80-100 Ry |
| **快速测试** | scf_nmax | 30-50 |

---

## 页面索引

### 深度分析页面（8个）

| 页面 | 大小 | 核心内容 |
|------|------|---------|
| [[abacus-module-hamilt-lcao-deep-v2]] | 6.7KB | 数学公式、调试节点 |
| [[abacus-module-nao-deep]] | 8.1KB | 双中心积分、Gaunt 系数 |
| [[abacus-module-esolver-deep]] | 7.7KB | SCF 循环、收敛检查 |
| [[abacus-module-hsolver-deep]] | 5.6KB | 特征值求解、求解器选择 |
| [[abacus-module-elecstate-deep]] | 7.7KB | 电荷密度、能量计算 |
| [[abacus-module-gint-deep]] | 8.2KB | 网格积分、势矩阵元 |
| [[abacus-module-hcontainer-deep]] | 7.3KB | 矩阵存储、内存管理 |
| [[abacus-module-hamilt-lcao-deep]] | 7.0KB | 架构概览（早期版本）|

### 调试指南（2个）

| 页面 | 内容 |
|------|------|
| [[debug-hamilt-lcao-checklist]] | 7阶段检查清单 |
| [[testing-hamilt-lcao]] | 测试场景和诊断代码 |

---

## 知识库统计

| 维度 | 数值 |
|------|------|
| **总页面** | 49 |
| **深度分析** | 8 |
| **数学公式** | 20+ |
| **调试节点** | 30+ |
| **参数定义** | 11 |

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-07*
*Purpose: Knowledge map overview*