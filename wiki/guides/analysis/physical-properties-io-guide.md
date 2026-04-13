# 物理性质计算完整指南

> ABACUS 所有可计算性质的公式、参数、输出和优化建议

---

## 性质索引

| 性质 | 计算类型 | 关键参数 | 输出文件 | 公式章节 |
|------|---------|---------|---------|---------|
| **总能量** | scf/relax | - | running_scf.log | [1](#1-总能量) |
| **原子力** | relax/cell-relax | force_thr | running_relax.log | [2](#2-原子力) |
| **晶胞应力** | cell-relax | stress_thr | running_relax.log | [3](#3-晶胞应力) |
| **电荷密度** | scf | out_chg | SPIN*_CHG.cube | [4](#4-电荷密度) |
| **有效势** | scf | out_pot | SPIN*_POT.cube | [5](#5-有效势) |
| **能带结构** | nscf | bands | BANDS_*.dat | [6](#6-能带结构) |
| **态密度** | nscf | dos_*, dos_nao_ | DOS_*.dat | [7](#7-态密度) |
| **波函数** | scf/nscf | out_wfc_lcao | WAVEFUNC*.txt | [8](#8-波函数) |
| **磁矩** | scf | nspin, out_mul | mulliken.txt | [9](#9-磁矩) |
| **Mulliken 电荷** | scf | out_mul | mulliken.txt | [10](#10-mulliken-电荷) |
| **投影电荷** | nscf | out_chg | *_ORB_*.cube | [11](#11-投影电荷) |
| **偶极矩** | scf | out_dipole | dipole.dat | [12](#12-偶极矩) |
| **Berry 相位** | nscf | berry_phase | berry.dat | [13](#13-berry-相位) |

---

## 1. 总能量

### 公式

**Kohn-Sham 总能量**:

$$E_{\text{tot}} = E_{\text{kin}} + E_{\text{nl}} + E_{\text{Hartree}} + E_{\text{xc}} + E_{\text{Ewald}} + E_{\text{ext}}$$

**各项定义**:

| 能量项 | 公式 | 物理意义 |
|--------|------|---------|
| $E_{\text{kin}}$ | $\sum_i f_i \epsilon_i - \int V_{\text{eff}} \rho d\mathbf{r}$ | 电子动能 |
| $E_{\text{nl}}$ | $\sum_I \sum_\beta D_\beta \langle\psi|\beta\rangle\langle\beta|\psi\rangle$ | 非局域赝势 |
| $E_{\text{Hartree}}$ | $\frac{1}{2}\iint \frac{\rho(\mathbf{r})\rho(\mathbf{r}')}{|\mathbf{r}-\mathbf{r}'|}d\mathbf{r}d\mathbf{r}'$ | 库仑排斥 |
| $E_{\text{xc}}$ | $\int \epsilon_{\text{xc}}(\mathbf{r}) \rho(\mathbf{r}) d\mathbf{r}$ | 交换相关 |
| $E_{\text{Ewald}}$ | 离子-离子相互作用 | Ewald 能量 |
| $E_{\text{ext}}$ | $\int V_{\text{ext}} \rho d\mathbf{r}$ | 外场能量 |

**Harris-Foulkes 能量**:

$$E_{\text{HF}} = E_{\text{band}}[\rho_{\text{in}}] + E_{\text{Hartree}}[\rho_{\text{in}}] + E_{\text{xc}}[\rho_{\text{in}}] - \int V_{\text{eff}}[\rho_{\text{in}}] \rho_{\text{out}} d\mathbf{r}$$

### 参数输入

```
# INPUT 文件
calculation       scf        # 计算类型
scf_nmax          100        # SCF 最大步数
scf_thr           1.0e-6     # 收敛阈值
```

### 结果输出

**文件**: `running_scf.log` 或 `OUT.ABACUS/running_scf.log`

```
=== Energy Terms ===
E_kinetic    = -xxx.xxx eV
E_nonlocal   = -xxx.xxx eV
E_Hartree    =  xxx.xxx eV
E_xc         = -xxx.xxx eV
E_Ewald      =  xxx.xxx eV
ETOT         = -xxx.xxx eV
```

**源码位置**: `module_elecstate/elecstate_energy.cpp`

### 优化建议

| 问题 | 诊断 | 解决方案 |
|------|------|---------|
| **能量震荡** | etot_delta 不收敛 | 减小 mixing_beta |
| **能量偏高** | 检查收敛性 | 增大 scf_nmax, scf_thr |
| **能量异常** | 检查各项贡献 | 打印详细能量分解 |

---

## 2. 原子力

### 公式

**Hellmann-Feynman 力**:

$$F_I^\alpha = -\frac{\partial E}{\partial R_I^\alpha} = -\left\langle \Psi \left| \frac{\partial H}{\partial R_I^\alpha} \right| \Psi \right\rangle$$

**各项分解**:

$$F_I^\alpha = F_I^{\text{loc},\alpha} + F_I^{\text{nl},\alpha} + F_I^{\text{nlcc},\alpha} + F_I^{\text{ewald},\alpha} + F_I^{\text{xc},\alpha} + \dots$$

### 参数输入

```
# INPUT 文件
calculation       relax      # 或 cell-relax
force_thr_ev      0.01       # 力收敛阈值 (eV/Å)
relax_nmax        50         # 最大弛豫步数
relax_method      cg         # 弛豫方法: cg, bfgs, sd
```

### 结果输出

**文件**: `OUT.ABACUS/running_relax.log`

```
TOTAL-FORCE (eV/Angstrom)
atom    x           y           z
   1   -0.001234    0.002345   -0.000567
   2    0.000000    0.000000    0.000000
...

MAX FORCE = 0.002345 eV/Angstrom
```

**源码位置**: 
- `module_hamilt_lcao/hamilt_lcaodft/FORCE_STRESS.cpp`
- `module_io/gint_force_cpu_interface.cpp`

### 优化建议

| 问题 | 诊断 | 解决方案 |
|------|------|---------|
| **力不收敛** | force > force_thr | 增大 relax_nmax |
| **力异常大** | 检查结构合理性 | 调整初始结构 |
| **力计算 NaN** | 检查电荷密度 | 检查 SCF 收敛 |

---

## 3. 晶胞应力

### 公式

**应力张量**:

$$\sigma_{\alpha\beta} = \frac{1}{\Omega} \frac{\partial E}{\partial \epsilon_{\alpha\beta}}$$

**各项分解**:

$$\sigma = \sigma^{\text{kin}} + \sigma^{\text{loc}} + \sigma^{\text{nl}} + \sigma^{\text{xc}} + \sigma^{\text{ewald}}$$

### 参数输入

```
# INPUT 文件
calculation       cell-relax
stress_thr        0.5        # 应力收敛阈值 (kBar)
relax_nmax        100        # 最大步数
```

### 结果输出

```
TOTAL-STRESS (KBAR)
   xx         yy         zz
   xy         yz         zx
 12.345     12.345     12.345
  0.000      0.000      0.000
```

### 优化建议

| 问题 | 诊断 | 解决方案 |
|------|------|---------|
| **应力不收敛** | stress > stress_thr | 增大 relax_nmax |
| **晶胞变形异常** | 检查应力分量 | 检查对称性设置 |

---

## 4. 电荷密度

### 公式

$$\rho(\mathbf{r}) = \sum_{k,n} f_{nk} |\psi_{nk}(\mathbf{r})|^2$$

**LCAO 表示**:

$$\rho(\mathbf{r}) = \sum_{\mu\nu} D_{\mu\nu}(R) \phi_\mu(\mathbf{r}) \phi_\nu^*(\mathbf{r}-\mathbf{R})$$

### 参数输入

```
# INPUT 文件
out_chg           1          # 输出电荷密度
```

### 结果输出

**文件**: `OUT.ABACUS/SPIN1_CHG.cube` (nspin=1 或 2)
         `OUT.ABACUS/SPIN2_CHG.cube` (nspin=2)

**Cube 格式**:
```
注释行1
注释行2
natom  origin_x origin_y origin_z
nx dx_x dx_y dx_z
ny dy_x dy_y dy_z
nz dz_x dz_y dz_z
atom_type charge x y z
...
rho[0] rho[1] ... rho[5]
...
```

**源码位置**: `module_io/write_cube.cpp`

### 优化建议

| 问题 | 诊断 | 解决方案 |
|------|------|---------|
| **负电荷** | 检查 cube 文件 | 可能是数值误差 |
| **电子数不对** | 积分检查 | 检查 nelec 参数 |
| **磁矩错误** | 检查两自旋差 | 检查 nspin 设置 |

---

## 5. 有效势

### 公式

$$V_{\text{eff}}(\mathbf{r}) = V_{\text{loc}}(\mathbf{r}) + V_{\text{H}}(\mathbf{r}) + V_{\text{xc}}(\mathbf{r})$$

### 参数输入

```
# INPUT 文件
out_pot           1          # 输出有效势
```

### 结果输出

**文件**: `OUT.ABACUS/SPIN1_POT.cube`

**源码位置**: `module_io/write_elecstat_pot.cpp`

---

## 6. 能带结构

### 公式

**本征能量**:

$$H(k) \psi_{nk} = \epsilon_{nk} \psi_{nk}$$

**k 路径**: 沿高对称点路径计算 $\epsilon_n(k)$

### 参数输入

```
# INPUT 文件
calculation       nscf
bands             1          # 输出能带
nspin             1          # 或 2

# KPT 文件 (能带路径)
K_POINTS
10
Line
0.0 0.0 0.0 1  Gamma
0.5 0.0 0.0 1  X
...
```

### 结果输出

**文件**: `OUT.ABACUS/BANDS_1.dat` (nspin=1)
         `OUT.ABACUS/BANDS_2.dat` (nspin=2, 自旋向下)

**格式**:
```
# k_index, k_distance, band_energy(eV)
1  0.000  -5.234
1  0.000  -3.456
...
```

**源码位置**: `module_io/nscf_band.cpp`

### 优化建议

| 问题 | 诊断 | 解决方案 |
|------|------|---------|
| **能带不连续** | k 点密度不够 | 增加 k 点数 |
| **带隙错误** | 检查 nbands | 确保 nbands 足够大 |

---

## 7. 态密度

### 公式

**总态密度**:

$$D(E) = \sum_{n,k} \delta(E - \epsilon_{nk})$$

**展宽处理** (Gaussian):

$$D(E) = \sum_{n,k} \frac{1}{\sqrt{2\pi}\sigma} e^{-(E-\epsilon_{nk})^2/2\sigma^2}$$

**投影态密度 (PDOS)**:

$$D_l(E) = \sum_{n,k} |\langle \phi_l | \psi_{nk} \rangle|^2 \delta(E - \epsilon_{nk})$$

### 参数输入

```
# INPUT 文件
dos_nao           1          # 输出 DOS
dos_emin_ev       -10        # 能量最小值 (eV)
dos_emax_ev       5          # 能量最大值 (eV)
dos_edelta_ev     0.01       # 能量间隔 (eV)
dos_scale         0.5        # 能量范围扩展
dos_sigma         0.1        # 展宽宽度 (eV)
```

### 结果输出

**文件**: 
- `OUT.ABACUS/DOS1_smearing.dat` - 总 DOS
- `OUT.ABACUS/PDOS_*.dat` - 投影 DOS

**格式**:
```
# Energy(eV)  DOS(1/eV)
-10.00  0.000
-9.99   0.001
...
```

**源码位置**: `module_io/write_dos_lcao.cpp`

### 优化建议

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **dos_edelta_ev** | 0.01 | 能量分辨率 |
| **dos_sigma** | 0.1-0.2 | 展宽，影响峰形 |
| **dos_scale** | 0.5 | 范围扩展 |

---

## 8. 波函数

### 公式

$$\psi_{nk}(\mathbf{r}) = \sum_\mu c_{\mu n}(k) \phi_\mu(\mathbf{r})$$

### 参数输入

```
# INPUT 文件
out_wfc_lcao      1          # 输出 LCAO 波函数
```

### 结果输出

**文件**: `OUT.ABACUS/WAVEFUNC1.txt` (nspin=1 或 k=1)

**格式**:
```
# k-point, band, coefficients
1 1
(0.123, 0.456)  (0.234, 0.567)  ...
...
```

**源码位置**: `module_io/write_wfc_nao.cpp`

---

## 9. 磁矩

### 公式

**总磁矩** (nspin=2):

$$M_z = \int (\rho_\uparrow(\mathbf{r}) - \rho_\downarrow(\mathbf{r})) d\mathbf{r}$$

**原子磁矩** (Mulliken):

$$M_I = \sum_{\mu \in I} (D_{\mu\mu}^\uparrow - D_{\mu\mu}^\downarrow)$$

### 参数输入

```
# INPUT 文件
nspin             2          # 自旋极化
out_mul           1          # 输出 Mulliken 分析
```

### 结果输出

**文件**: `OUT.ABACUS/mulliken.txt`

```
Total Magnetism (uB)
Element    Atom    Spin
Fe         1       2.345
Fe         2       2.345
...
Total:     4.690
```

**源码位置**: `module_io/output_mulliken.cpp`

---

## 10. Mulliken 电荷

### 公式

**原子电荷**:

$$q_I = Z_I - \sum_{\mu \in I} D_{\mu\mu} S_{\mu\mu}$$

其中 $Z_I$ 是价电子数，$D$ 是密度矩阵，$S$ 是重叠矩阵。

### 参数输入

```
# INPUT 文件
out_mul           1          # 输出 Mulliken 分析
```

### 结果输出

**文件**: `OUT.ABACUS/mulliken.txt`

```
Total Charge (e)
Element    Atom    Charge
Fe         1       0.123
O          2      -0.123
...
```

---

## 11. 投影电荷

### 公式

**轨道投影电荷密度**:

$$\rho_n(\mathbf{r}) = f_n |\psi_n(\mathbf{r})|^2$$

### 参数输入

```
# INPUT 文件
out_chg           1
```

### 结果输出

**文件**: `OUT.ABACUS/*_ORB_*.cube`

**源码位置**: `module_io/get_pchg_lcao.cpp`

---

## 12. 偶极矩

### 公式

**电偶极矩**:

$$\mathbf{p} = \int \mathbf{r} \rho(\mathbf{r}) d\mathbf{r}$$

### 参数输入

```
# INPUT 文件
out_dipole        1          # 输出偶极矩
```

### 结果输出

**文件**: `OUT.ABACUS/dipole.dat`

```
Dipole Moment (Debye)
x:  0.123
y:  0.456
z:  0.789
Total:  0.926
```

**源码位置**: `module_io/write_dipole.cpp`

---

## 13. Berry 相位

### 公式

**电极化**:

$$P_\alpha = -\frac{e}{2\pi} \text{Im} \sum_n \oint_k \langle u_{nk} | \partial_{k_\alpha} | u_{nk} \rangle dk$$

### 参数输入

```
# INPUT 文件
berry_phase       1          # 输出 Berry 相位
gdir              3          # 极化方向
```

### 结果输出

**文件**: `OUT.ABACUS/berry.dat`

**源码位置**: `module_io/berryphase.cpp`

---

## IO 函数索引

| 功能 | 源码文件 |
|------|---------|
| **输入读取** | `read_input.cpp`, `read_input_item_*.cpp` |
| **能量输出** | `elecstate_print.cpp` |
| **力输出** | `FORCE_STRESS.cpp` |
| **Cube 文件** | `cube_io.h`, `write_cube.cpp` |
| **能带输出** | `nscf_band.cpp` |
| **DOS 输出** | `write_dos_lcao.cpp`, `cal_dos.cpp` |
| **波函数** | `write_wfc_nao.cpp`, `write_wfc_pw.cpp` |
| **Mulliken** | `output_mulliken.cpp` |
| **Berry 相位** | `berryphase.cpp` |
| **HS 矩阵** | `write_HS.cpp`, `write_HS_R.cpp` |
| **DM 矩阵** | `io_dmk.cpp`, `write_dmr.cpp` |

---

## 输出控制参数汇总

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `out_chg` | 0 | 输出电荷密度 |
| `out_pot` | 0 | 输出有效势 |
| `out_wfc_lcao` | 0 | 输出 LCAO 波函数 |
| `out_wfc_pw` | 0 | 输出 PW 波函数 |
| `out_mul` | 0 | 输出 Mulliken 分析 |
| `out_dipole` | 0 | 输出偶极矩 |
| `out_band` | 0 | 输出能带 |
| `out_proj_band` | 0 | 输出投影能带 |
| `out_dos` | 0 | 输出 DOS |
| `out_hs` | 0 | 输出 H/S 矩阵 |
| `out_hs2` | 0 | 输出 H(k)/S(k) |
| `out_r_matrix` | 0 | 输出 R 矩阵 |
| `out_mat_hs` | 0 | 输出 H/S 稀疏矩阵 |
| `out_mat_t` | 0 | 输出动能矩阵 |
| `out_element_info` | 0 | 输出元素信息 |
| `out_app_flag` | 1 | 输出文件追加模式 |

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-07*
*Purpose: Complete IO guide for all physical properties*