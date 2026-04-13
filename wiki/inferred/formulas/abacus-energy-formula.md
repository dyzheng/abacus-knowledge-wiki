# 能量计算公式详解

> ABACUS esolver 中各项能量的计算公式和依赖关系

---

## 总能量公式

```cpp
// fp_energy.cpp:22-27
etot = eband + deband + (etxc - etxcc) + ewald_energy + hartree_energy + demet + descf + exx + ...
```

---

## 各项能量定义

### E_band

**公式**：
$$E_{band} = \sum_{k,n} w_{k,n} \times \epsilon_{k,n}$$

**计算位置**：`elecstate.cpp:179-202` (`calEBand()`)

**计算时机**：`psiToRho()` 之前（`hsolver_lcao.cpp:78-82`）

**依赖**：波函数 ψ、本征值 ε、占据数 w

**特点**：不依赖电荷密度 ρ

---

### deband（带隙能修正）

**公式**：
$$deband = -\int \rho_{final}(r) \times (V_{eff}(r) - V_{fixed}(r)) dr$$

**计算位置**：`elecstate_energy.cpp:93-207` (`cal_delta_eband()`)

**计算时机**：`Symmetry_rho` 之后（`esolver_ks_lcao.cpp:782`）

**关键代码**：
```cpp
// elecstate_energy.cpp:149-151
for (int ir = 0; ir < nrxx; ir++) {
    deband_aux -= charge->rho[0][ir] * (v_eff[ir] - v_fixed[ir]);
}
```

**依赖**：
- `charge->rho`：**经过 Symmetry_rho 处理后的 rho_final**
- `v_eff`：当前势能

**重要**：`deband` 使用的是 Symmetry_rho **之后**的电荷密度！

---

### E_xc（交换关联能）

**输出值**：`etxc - etxcc`

**实际值**：`etxc`（因为 `etxcc = 0`）

**代码证据**：
```cpp
// elecstate_print.cpp:338-339
titles.push_back("E_xc");
energies_Ry.push_back(this->f_en.etxc - this->f_en.etxcc);

// fp_energy.h:24
double etxcc = 0.0;  ///< the nlcc exchange and correlation

// charge_init.cpp:362 注释
// calculate core_only exch-corr energy etxcc=E_xc[rho_core] if required
// The term was present in previous versions of the code but it shouldn't
```

**结论**：etxcc 初始化为 0 且从未被赋值，所以 **输出的 E_xc = etxc**。

**公式**：
$$E_{xc} = \int \rho(r) \epsilon_{xc}(\rho(r)) dr$$

**计算位置**：`pot_xc.cpp:38-42` (`PotXC::cal_v_eff()`)

**计算时机**：`update_pot()` 中（`iter_finish()` 内）

**关键代码**：
```cpp
// pot_xc.cpp:38-42
auto [etxc, vtxc, v_xc] = XC_Functional::v_xc(nrxx, chg, ucell);
*(this->etxc_) = etxc;
```

**依赖**：`charge->rho`（传入 `update_from_charge()` 的电荷密度）

**重要**：`etxc` 从**当前的** `charge->rho` 计算！

---

### E_hartree（Hartree 能）

**公式**：
$$E_H = \frac{1}{2} \sum_G \frac{4\pi |\rho(G)|^2}{G^2}$$

**计算位置**：`H_Hartree_pw.cpp:64` (`v_hartree()`)

**计算时机**：`update_pot()` 中

**依赖**：`charge->rho`

---

### descf（SCF 修正能）

**公式**：
$$descf = -\int (\rho_{mix} - \rho_{save}) \times (V_{eff} - V_{fixed}) dr$$

**计算位置**：`elecstate_energy.cpp:217-252` (`cal_delta_escf()`)

**计算时机**：`update_pot()` 中

**关键代码**：
```cpp
// elecstate_energy.cpp:218-225
for (int ir = 0; ir < nrxx; ir++) {
    descf -= (charge->rho[ir] - charge->rho_save[ir]) * (v_eff[ir] - v_fixed[ir]);
}
```

**依赖**：
- `charge->rho`：混合后的电荷
- `charge->rho_save`：`save_rho_before_sum_band()` 保存的电荷

---

## 电荷密度状态追踪

```
iter_init():
    save_rho_before_sum_band()
    → rho_save = rho_in

hamilt2density_single():
    psiToRho(ψ) → rho = rho_out
    Symmetry_rho::begin():
        if (symm_flag == 1): rho = rho_symm
        else: rho = rho_out
    cal_delta_eband() → deband = f(rho_final)

iter_finish():
    mix_rho():
        rho = rho_mix
        rho_save = rho_out
    update_pot():
        update_from_charge(rho)
        → PotHartree::cal_v_eff(rho) → E_hartree
        → PotXC::cal_v_eff(rho) → E_xc
```

---

## 关键发现

### deband 与 rho_final

`deband` 使用的是 `Symmetry_rho` **之后**的电荷密度：

```cpp
// esolver_ks_lcao.cpp:774-782
Symmetry_rho srho;
for (int is = 0; is < nspin; is++) {
    srho.begin(is, *(pelec->charge), pw_rho, ucell.symm);
}
// Symmetry_rho 可能修改 charge->rho

pelec->f_en.deband = pelec->cal_delta_eband(ucell);
// cal_delta_eband 使用的是修改后的 charge->rho
```

### 能量依赖汇总

| 能量项 | 使用的 rho |
|--------|-----------|
| E_band | 无依赖（波函数）|
| deband | rho_final（Symmetry_rho 后）|
| E_xc | rho_final（update_pot 时）|
| E_hartree | rho_final（update_pot 时）|
| descf | rho_mix - rho_save |

---

## 与 SCF vs MD 差异的关联

**关键点**：
1. `Symmetry_rho` 修改 `rho_out` → `rho_final`
2. `deband`、`E_xc`、`E_hartree` 都使用 `rho_final`
3. SCF 和 MD 的 `Symmetry_rho` 行为不同 → `rho_final` 不同 → 能量不同

---

## 待补充

1. `deband_harris` 与 `deband` 的区别
2. `v_fixed` 的定义和来源
3. PAW 模式下的能量计算差异

---

## 来源

### 源码位置

> 本文是综合分析文档，整合多个模块的能量计算公式

- 相关模块:
  - `source/module_esolver/` - 能量计算入口
  - `source/module_elecstate/` - 电荷密度和能量计算
  - `source/source_hamilt/` - 哈密顿量相关

- 关键文件:
  - `fp_energy.cpp` - 能量公式汇总
  - `elecstate_energy.cpp` - deband 计算
  - `pot_xc.cpp` - E_xc 计算

### 推断依据

- 源码位置标注来自代码注释和函数定义 (INFERRED, 0.9)



> **置信度**: INFERRED (0.9)---

*Created: 2026-04-08*
*Purpose: Document energy calculation formulas discovered during debugging*
*Key finding: deband uses rho after Symmetry_rho, not rho_out*