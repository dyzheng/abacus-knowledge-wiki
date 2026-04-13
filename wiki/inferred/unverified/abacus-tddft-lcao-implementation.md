# rt-TDDFT 实现详解（LCAO 版本）

> 实时含时密度泛函理论的算法细节和工程实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_lcao/module_tddft/ |
| **核心文件** | evolve_elec.*, propagator.*, evolve_psi.* |
| **ESolver** | ESolver_KS_LCAO_TDDFT |

---

## 物理原理

### 含时 Schrödinger 方程

$$i\hbar \frac{\partial \psi(t)}{\partial t} = \hat{H}(t) \psi(t)$$

### 时间演化

$$\psi(t+dt) = \hat{U}(t, t+dt) \psi(t)$$

其中传播子 $\hat{U}$ 由哈密顿量 $\hat{H}$ 决定。

### 核心挑战

1. **时间依赖的哈密顿量**：$\hat{H}(t)$ 随时间变化（外场、电子密度变化）
2. **数值稳定性**：长时间演化需要稳定的算法
3. **能量守恒**：保持总能量守恒

---

## 核心文件结构

```
module_tddft/
├── evolve_elec.h/cpp      # 电子时间演化主控制
├── evolve_psi.h/cpp       # 波函数演化
├── propagator.h/cpp       # 传播子计算
├── middle_hamilt.h/cpp    # 中间哈密顿量
├── upsi.h/cpp             # U 算符作用
├── norm_psi.h/cpp         # 波函数归一化
├── bandenergy.h/cpp       # 能带能量
├── td_velocity.h/cpp      # 速度算符（电流）
├── td_current.h/cpp       # 电流计算
└── snap_psibeta_half_tddft.cpp  # TDDFT 特殊积分
```

---

## ESolver_KS_LCAO_TDDFT 类

### 继承关系

```cpp
class ESolver_KS_LCAO_TDDFT : public ESolver_KS_LCAO<std::complex<double>, double>
```

### 关键成员变量

```cpp
// 上一步的波函数
psi::Psi<std::complex<double>>* psi_laststep = nullptr;

// 上一步的哈密顿量 H(k)
std::complex<double>** Hk_laststep = nullptr;

// 上一步的重叠矩阵 S(k)
std::complex<double>** Sk_laststep = nullptr;

// 哈密顿量类型
int td_htype = 1;  // 0: 使用当前 H, 1: 使用 H(t) 和 H(t+dt)
```

### 核心方法

#### hamilt2density_single()

```cpp
void ESolver_KS_LCAO_TDDFT::hamilt2density_single(...) {
    if (istep >= 2) {  // 从第 2 步开始时间演化
        module_tddft::Evolve_elec::solve_psi(
            istep, nbands, nlocal, p_hamilt, pv,
            psi, psi_laststep, Hk_laststep, Sk_laststep,
            ekb, td_htype, propagator, nks);
        this->weight_dm_rho();  // 从 ψ 计算密度矩阵和 ρ
    }
    else {
        // 第 0-1 步：常规 SCF 计算
        hsolver_lcao_obj.solve(p_hamilt, psi[0], pelec, skip_charge);
    }
}
```

#### update_pot()

```cpp
void ESolver_KS_LCAO_TDDFT::update_pot(...) {
    // 1. 更新势能
    this->pelec->pot->update_from_charge(charge, &ucell);

    // 2. 保存当前 ψ 和 H(k), S(k) 到 laststep
    for (int ik = 0; ik < nks; ik++) {
        // 保存波函数
        psi_laststep->copy(psi);

        // 保存哈密顿量和重叠矩阵
        if (td_htype == 1) {
            p_hamilt->updateHk(ik);
            hamilt::MatrixBlock<complex<double>> h_mat, s_mat;
            p_hamilt->matrix(h_mat, s_mat);
            BlasConnector::copy(nloc, h_mat.p, 1, Hk_laststep[ik], 1);
            BlasConnector::copy(nloc, s_mat.p, 1, Sk_laststep[ik], 1);
        }
    }

    // 3. 计算能量密度矩阵（EDM）
    if (istep >= 2) {
        elecstate::cal_edm_tddft(pv, pelec, kv, p_hamilt);
    }
}
```

---

## Evolve_elec 类

### solve_psi()

```cpp
void Evolve_elec::solve_psi(...) {
    for (int ik = 0; ik < nks; ik++) {
        phm->updateHk(ik);  // 更新 H(k)

        psi->fix_k(ik);
        psi_laststep->fix_k(ik);

        // 调用波函数演化
        evolve_psi(nband, nlocal, &para_orb, phm,
                   psi[0].get_pointer(),
                   psi_laststep[0].get_pointer(),
                   Hk_laststep[ik], Sk_laststep[ik],
                   &(ekb(ik, 0)), htype, propagator);
    }
}
```

---

## Propagator 类

### 传播子类型

| 类型 | 方法 | 特点 |
|------|------|------|
| 0 | Crank-Nicolson | 二阶精度，能量守恒 |
| 1 | 4th Taylor | 四阶精度，需要小时间步 |
| 2 | ETRS | Enforced Time-Reversal Symmetry |

### Crank-Nicolson 传播子

$$\hat{U}_{CN} = \frac{1 - \frac{i\Delta t}{2\hbar}\hat{H}}{1 + \frac{i\Delta t}{2\hbar}\hat{H}}$$

**实现要点**：
- 需要求解线性方程组
- 能量严格守恒
- 二阶精度

### 4th Taylor 传播子

$$\hat{U}_{Taylor} = \sum_{n=0}^{4} \frac{(-i\Delta t/\hbar)^n}{n!} \hat{H}^n$$

**实现要点**：
- 四阶精度
- 不需要求解线性方程组
- 需要小时间步长
- 哈密顿量幂次计算

### ETRS 传播子

**Enforced Time-Reversal Symmetry**：

$$\psi(t+dt) = \hat{U}[H(t+dt/2)] \hat{U}[H(t+dt/2)] \psi(t)$$

**实现要点**：
- 需要中间哈密顿量 H(t+dt/2)
- 自适应时间步长
- 能量守恒好

---

## 关键参数

### INPUT 参数

```python
# 时间步长
td_force_dt = 0.02  # fs

# 外场
td_vext = false
td_vext_dire = "1"  # 方向

# 输出
td_print_eij = -1.0  # Eij 输出阈值
td_edm = 0           # EDM 方法

# 传播子类型
propagator = 0       # 0:CN, 1:Taylor, 2:ETRS

# 时间范围
td_tstart = 1
td_tend = 1000

# 外场波形（Gauss, Trapezoid, Trigo, Heaviside）
td_stype = 0         # 0:length gauge, 1:velocity gauge
td_ttype = "0"       # 时间域类型
```

---

## 算法流程

### 整体流程

```
istep = 0: SCF 计算基态
    ↓
istep = 1: 保存 ψ(0), H(0), S(0)
    ↓
istep ≥ 2:
    1. 计算 H(t+dt/2) 或 H(t+dt)
    2. 计算传播子 U
    3. 演化 ψ(t+dt) = U × ψ(t)
    4. 从 ψ 计算 ρ
    5. 更新势能
    6. 重复
```

### 时间演化公式

**htype = 0**（简单方法）：
$$\psi(t+dt) = \exp\left(-\frac{i\Delta t}{\hbar} H(t)\right) \psi(t)$$

**htype = 1**（ETRS）：
$$\psi(t+dt) = \exp\left(-\frac{i\Delta t}{2\hbar} H(t+dt/2)\right) \exp\left(-\frac{i\Delta t}{2\hbar} H(t+dt/2)\right) \psi(t)$$

---

## 电流和偶极矩计算

### td_velocity.h/cpp

**速度算符**：
$$\hat{v} = \frac{i}{\hbar} [\hat{H}, \hat{r}]$$

**电流计算**：
$$\mathbf{J}(t) = \sum_n f_n \langle \psi_n | \hat{v} | \psi_n \rangle$$

### td_current.h/cpp

**电流输出**：
```cpp
void write_current(ucell, gd, istep, psi, pelec, kv, ...);
```

---

## 调试建议

### 检查点

1. **时间步长**：`td_force_dt` 不能太大（建议 0.02 fs）
2. **能量守恒**：监控总能量是否守恒
3. **传播子选择**：CN 稳定，Taylor 精度高
4. **波函数归一化**：检查 `<ψ|S|ψ>` 是否为 1

### 验证代码

```cpp
// 在 evolve_psi 后检查归一化
double norm = 0;
for (int i = 0; i < nbasis; i++) {
    for (int j = 0; j < nbasis; j++) {
        norm += conj(psi[i]) * S[i][j] * psi[j];
    }
}
std::cout << "norm = " << norm << std::endl;
```

---

## 相关文档

- [[abacus-pw-operator-velocity|PW Velocity 算子详解]]
- [[abacus-esolver-ks-lcao|ESolver_KS_LCAO 基础]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Issue: rt-TDDFT LCAO Implementation*