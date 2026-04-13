# Potential 与 XC 能量计算

> 势能模块的更新机制与E_xc计算详解

---

## 核心概念

### E_xc 的定义

交换关联能量 $E_{xc}[\rho]$ 由电荷密度决定：

$$E_{xc} = \int \rho(\mathbf{r}) \epsilon_{xc}(\rho) d\mathbf{r}$$

**关键**：E_xc 是电荷密度的**泛函**，ρ变化 → E_xc变化。

---

## Potential 更新流程

### 完整调用链

```
iter_finish() [esolver_ks.cpp]
    ↓
p_chgmix->mix_rho(pelec->charge)  // 电荷混合
    ↓ charge->rho 已更新
update_pot() [esolver_ks_lcao.cpp:786-802]
    ↓
if (!conv_esolver) {
    pot->update_from_charge(chg, ucell)
}
    ↓
cal_v_eff(chg, ucell, v_eff)  [potential_new.cpp]
    ↓
for (component in components) {
    component->cal_v_eff(chg, ucell, v_eff)
}
    ↓
PotXC::cal_v_eff(chg, ucell, v_eff)  [pot_xc.cpp]
    ↓
XC_Functional::v_xc(nrxx, chg, ucell)
    ↓ 返回 (etxc, vtxc, v_xc)
*(this->etxc_) = etxc  // 存储交换关联能量
v_eff += v_xc          // 更新势能
```

---

## 关键源码分析

### update_pot() [esolver_ks_lcao.cpp:786-802]

```cpp
void ESolver_KS_LCAO::update_pot(UnitCell& ucell, const int istep, const int iter)
{
    if (!this->conv_esolver)
    {
        elecstate::cal_ux(ucell);
        // 关键：从 charge 计算 V_eff
        this->pelec->pot->update_from_charge(this->pelec->charge, &ucell);
        // 计算外场修正
        this->pelec->f_en.descf = this->pelec->cal_delta_escf();
    }
    else
    {
        // 收敛后使用 cal_converged()
        this->pelec->cal_converged();
    }
}
```

**注意**：势能是从 `pelec->charge`（当前电荷密度）计算的。

### PotXC::cal_v_eff() [pot_xc.cpp]

```cpp
void PotXC::cal_v_eff(const Charge*const chg, const UnitCell*const ucell, 
                      ModuleBase::matrix& v_eff)
{
    // 根据 XC 泛函类型选择计算方法
    if (XC_Functional::get_func_type() == 3 || 5) {  // meta-GGA
        auto [etxc, vtxc, v_xc, vofk] = 
            XC_Functional_Libxc::v_xc_meta(..., chg);
        *(this->etxc_) = etxc;  // 存储 E_xc
        v_eff += v_xc;
    }
    else {  // LDA/GGA
        auto [etxc, vtxc, v_xc] = XC_Functional::v_xc(nrxx, chg, ucell);
        *(this->etxc_) = etxc;  // 存储 E_xc
        v_eff += v_xc;
    }
}
```

**关键**：etxc 从 `chg`（电荷密度）计算。

---

## iter_finish() 中的能量计算

### 流程顺序

```cpp
// esolver_ks.cpp:iter_finish()

// 1. 电荷混合
if (!conv_esolver) {
    p_chgmix->mix_rho(pelec->charge);  // charge->rho 被修改
}

// 2. 更新势能
this->update_pot(ucell, istep, iter);  // etxc 被计算

// 3. 计算能量
this->pelec->cal_energies(1);  // Harris-Foulkes
this->pelec->cal_energies(2);  // Kohn-Sham
```

### 能量公式 [fp_energy.cpp]

```cpp
// Kohn-Sham 能量
etot = eband + deband + (etxc - etxcc) + ewald_energy 
       + hartree_energy + demet + descf + exx + ...

// Harris-Foulkes 能量
etot_harris = eband + deband_harris + (etxc - etxcc) + ...
```

**etxc = E_xc**（交换关联能量）

---

## charge->rho 的状态变化

### 在一个 SCF 循环中

| 时间点 | charge->rho 状态 | 说明 |
|--------|-----------------|------|
| iter_init() | ρ_in (输入密度) | 被保存到 rho_save |
| hamilt2density() | ρ_out (输出密度) | 从波函数计算 |
| iter_finish() | ρ_mix (混合密度) | ρ_out 与 ρ_in 混合 |

### 关键观察

**update_pot() 使用的是 ρ_mix**：
```cpp
p_chgmix->mix_rho(pelec->charge);  // ρ_in → ρ_mix
update_pot();                       // V(ρ_mix) → E_xc(ρ_mix)
```

**这解释了为什么 E_xc 在第二个电子步可能不同**：
- 如果 ρ_mix 不同，E_xc 自然不同

---

## MD vs SCF 的电荷差异

### 可能的差异来源

1. **电荷外推**：
   - MD step ≥ 1：电荷被外推
   - 纯 SCF：电荷不被外推

2. **初始电荷**：
   - MD step = 0：与纯 SCF 相同（原子叠加）
   - MD step ≥ 1：上一步收敛电荷 + 外推

3. **电荷混合**：
   - 应该相同，除非参数不同

### 验证方法

```cpp
// 在 iter_finish() 的 mix_rho() 前后添加
std::cout << "Before mix: rho_sum = " << 
    accumulate(pelec->charge->rho[0], nrxx) << std::endl;
std::cout << "rho_save_sum = " << 
    accumulate(pelec->charge->rho_save[0], nrxx) << std::endl;

p_chgmix->mix_rho(pelec->charge);

std::cout << "After mix: rho_sum = " << 
    accumulate(pelec->charge->rho[0], nrxx) << std::endl;

// 在 update_pot() 后
std::cout << "etxc = " << *(pelec->pot->etxc_) * Ry_to_eV << " eV" << std::endl;
```

---

## 调试检查清单

### 第一个电子步 (iter=1)

```cpp
□ init_rho 是原子叠加吗？
□ pot->init_pot() 正确计算了 V(ρ_initial) 吗？
□ hamilt2density() 得到的 ρ_out 正确吗？
□ etxc 值合理吗？
```

### 第二个电子步 (iter=2)

```cpp
□ ρ_in = 上一步的 ρ_mix 吗？
□ 检查 charge->rho 和 charge->rho_save 的差异
□ mix_rho() 是否正确执行？
□ 检查 mixing_beta 参数
□ update_pot() 是否正确更新了 etxc？
```

### MD vs SCF 比较

```cpp
□ ionic_position_updated 状态相同吗？
□ 电荷外推是否被执行？
□ 初始电荷相同吗？
□ 检查 before_scf() 的完整流程
```

---

## 相关文件索引

| 文件 | 功能 |
|------|------|
| `esolver_ks.cpp` | iter_finish(), 能量计算流程 |
| `esolver_ks_lcao.cpp` | update_pot() |
| `potential_new.cpp` | update_from_charge(), cal_v_eff() |
| `pot_xc.cpp` | XC 势能计算 |
| `fp_energy.cpp` | 能量公式 |
| `elecstate_energy.cpp` | cal_energies() |

---

## 常见问题

### Q1: E_xc 为什么在第二个电子步不同？

**回答**：
- E_xc 依赖于电荷密度
- 第二个电子步的电荷密度是混合后的
- 如果混合前电荷状态不同，E_xc 不同

### Q2: E_band 和 E_hartree 为什么相同？

**回答**：
- E_band = Σ f_n ε_n（从波函数本征值）
- E_hartree = ∫∫ ρ(r)ρ(r')/|r-r'| dr dr'（从电荷密度）

如果 MD 和 SCF 的波函数和电荷密度相同，这些能量相同。

但 E_xc 的计算更敏感于电荷密度的细节分布。

### Q3: 如何确认问题根源？

**回答**：
1. 添加调试代码输出 charge->rho 的状态
2. 比较 MD 和 SCF 的 charge->rho 在每一步的值
3. 检查 ionic_position_updated 和电荷外推状态

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Issue: MD vs SCF E_xc difference analysis*
*Sources: ABACUS source code*