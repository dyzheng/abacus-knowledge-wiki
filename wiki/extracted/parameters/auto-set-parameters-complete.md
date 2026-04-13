# 参数自动设置逻辑汇总

> 完整提取所有影响参数默认值的条件

---

## 条件触发频率统计

| 条件 | 出现次数 | 文件 |
|------|---------|------|
| `basis_type == "pw"` | 7 | elec_stru.cpp |
| `basis_type == "lcao"` | 6 | elec_stru.cpp |
| `calculation == "md"` | 6 | system.cpp, md.cpp |
| `calculation == "get_wf"` | 5 | system.cpp |
| `calculation == "nscf"` | 4 | elec_stru.cpp, system.cpp |
| `calculation == "get_pchg"` | 4 | system.cpp |
| `nspin == 1/2/4` | 多处 | elec_stru.cpp |
| `esolver_type` | 多处 | system.cpp |

---

## 按触发条件分类

### 一、calculation 类型触发

| 参数 | SCF | MD | Relax | NSCF | Cell-relax |
|------|-----|-----|-------|------|-----------|
| symmetry | 1 | **0** | 1 | 0 | 1 |
| chg_extrap | atomic | **second-order** | first-order | atomic | first-order |
| cal_force | false | **true** | true | false | true |
| cal_stress | false | 取决于MD类型 | false | false | **true** |
| scf_nmax | 用户设置 | 用户设置 | 用户设置 | **1** | 用户设置 |
| init_vel | - | 取决于温度 | - | - | - |

---

### 二、basis_type 类型触发

| 参数 | PW | LCAO | LCAO_in_PW |
|------|-----|------|-----------|
| ks_solver | **cg** | genelpa/cusolver | lapack |
| gamma_only限制 | 禁止 | 允许 | 允许 |
| kpar | 无限制 | **警告>1** | 无限制 |
| out_dm | 不支持 | 支持 | 不支持 |

**ks_solver 详细逻辑**：
```cpp
if (ks_solver == "default") {
    if (basis_type == "pw") ks_solver = "cg";
    else if (basis_type == "lcao") {
        if (device == "gpu") ks_solver = "cusolver";
        else {
            #ifdef __ELPA
            ks_solver = "genelpa";
            #elif __MPI
            ks_solver = "scalapack_gvx";
            #else
            ks_solver = "lapack";
        }
    }
}
```

---

### 三、nspin 类型触发

| 参数 | nspin=1 | nspin=2 | nspin=4 |
|------|---------|---------|---------|
| mixing_beta (默认) | **0.8** | **0.4** | **0.4** |
| mixing_beta_mag | - | **1.6** | **1.6** |
| mixing_gg0_mag | - | **0.0** | **0.0** |
| gamma_only (LCAO) | 允许 | 允许 | **禁止** |

**mixing_beta 详细逻辑**：
```cpp
if (mixing_beta < 0.0) {
    if (nspin == 1) mixing_beta = 0.8;
    else if (nspin == 2) {
        mixing_beta = 0.4;
        mixing_beta_mag = 1.6;
        mixing_gg0_mag = 0.0;
    }
    else if (nspin == 4) {
        mixing_beta = 0.4;
        mixing_beta_mag = 1.6;
        mixing_gg0_mag = 0.0;
    }
}
```

---

### 四、esolver_type 类型触发

| 参数 | ks_solver | sdft | lr | lj/dp |
|------|----------|------|-----|-------|
| bndpar | 1 | 用户设置 | 1 | 1 |
| cal_stress (MD) | - | - | - | **true** |

---

### 五、其他条件触发

#### noncolin / lspinorb
```cpp
if (noncolin || lspinorb) nspin = 4;
if (lspinorb) symmetry = -1;
```

#### use_paw
```cpp
if (use_paw) {
    basis_type = "pw";  // 强制
    if (dft_functional == "default") dft_functional = "pbe";
}
```

#### efield_flag
```cpp
if (efield_flag) symmetry = 0;
```

#### berry_phase
```cpp
if (berry_phase) symmetry = -1;
```

#### towannier90
```cpp
if (towannier90 && basis_type == "lcao_in_pw") {
    basis_type = "lcao";
    ks_solver = "genelpa/scalapack_gvx/lapack";
}
```

#### qo_switch
```cpp
if (qo_switch) symmetry = -1;
```

---

## 高影响参数汇总（影响能量/力计算）

### 1. symmetry
- **触发条件**：calculation, efield_flag, lspinorb, berry_phase, qo_switch, nspin==4+EXX
- **影响**：rho_symmetry → E_xc 不同

### 2. chg_extrap
- **触发条件**：calculation
- **影响**：初始电荷密度 → SCF 收敛速度

### 3. mixing_beta
- **触发条件**：nspin
- **影响**：电荷混合速度 → SCF 收敛

### 4. cal_force / cal_stress
- **触发条件**：calculation
- **影响**：触发额外代码路径

---

## 对 SCF vs MD 比较的影响

| 参数 | SCF 默认 | MD 默认 | 是否需要显式设置 |
|------|---------|---------|-----------------|
| symmetry | 1 | 0 | **是** |
| chg_extrap | atomic | second-order | **是（多离子步）**|
| cal_force | false | true | 否（不影响能量）|
| cal_stress | false | 取决于类型 | 否（不影响能量）|
| mixing_beta | 0.8/0.4 | 0.8/0.4 | 否（相同逻辑）|

---

## 建议的 INPUT 模板

```python
# 确保 SCF 和 MD 结果一致
calculation = scf  # 或 md
symmetry = 0       # 必须显式设置
chg_extrap = atomic  # 必须显式设置（如果比较多离子步）
```

---

## 代码位置

| 参数 | 文件 | 行号范围 |
|------|------|---------|
| symmetry | read_input_item_system.cpp | 140-165 |
| chg_extrap | read_input_item_system.cpp | 560-582 |
| cal_force | read_input_item_system.cpp | 189-210 |
| cal_stress | read_input_item_system.cpp | 175-189 |
| ks_solver | read_input_item_elec_stru.cpp | 16-58 |
| mixing_beta | read_input_item_elec_stru.cpp | 426-450 |
| nspin | read_input_item_elec_stru.cpp | 309-340 |
| symmetry (二次修改) | input_conv.cpp | 430-452 |

---

## 来源

> **置信度**: INFERRED (0.7)
> **分类**: 参数说明

---


*Created: 2026-04-08*
*Purpose: Complete extraction of auto-set parameter logic*