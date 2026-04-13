# PW DeltaSpin 实现详解

> 约束磁化（Spin-Constrained DFT）的平面波实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_lcao/module_deltaspin/ |
| **PW 实现** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/onsite_proj_pw.* |
| **计算类型** | pw_onsite |

---

## 物理原理

### 约束磁化 DFT

在研究磁性材料时，可能需要约束某些原子的磁矩。方法是在能量泛函中添加约束项：

$$E_{sc} = E_{DFT} + \sum_i \boldsymbol{\lambda}_i \cdot (\mathbf{M}_i - \mathbf{M}_i^{target})$$

其中：
- $\boldsymbol{\lambda}_i$：Lagrange 乘子
- $\mathbf{M}_i$：原子 i 的磁矩
- $\mathbf{M}_i^{target}$：目标磁矩

### 哈密顿量修正

约束项对哈密顿量的修正：

$$\Delta \hat{H} = -\sum_i \boldsymbol{\lambda}_i \cdot \hat{\mathbf{M}}_i$$

---

## PW 实现架构

### OnsiteProj 算子

```cpp
// onsite_proj_pw.h
template<typename T, typename Device>
class OnsiteProj<OperatorPW<T, Device>> : public OperatorPW<T, Device>
{
private:
    bool has_delta_spin = false;  // 是否启用约束磁化

    // DeltaSpin 数据
    mutable int* ip_iat = nullptr;        // 投影函数对应的原子
    mutable T* lambda_coeff = nullptr;    // λ 系数（转换为 Pauli 矩阵形式）

    // 计算 λ × <α|ψ>
    void cal_ps_delta_spin(const int npol, const int m) const;
};
```

---

## 计算流程

### act() 方法

```cpp
// onsite_proj_pw.cpp:269-278
void OnsiteProj::act(...) {
    // Step 1: 计算 <α|ψ>
    this->update_becp(tmpsi_in, npol, nbands);

    // Step 2: 计算 λ × <α|ψ>（DeltaSpin）
    this->cal_ps_delta_spin(npol, nbands);

    // Step 3: 计算 V_U × <α|ψ>（DFT+U，可选）
    this->cal_ps_dftu(npol, nbands);

    // Step 4: 累加到 hpsi
    this->add_onsite_proj(tmhpsi, npol, nbands);
}
```

### cal_ps_delta_spin()

```cpp
// onsite_proj_pw.cpp:154-171
void OnsiteProj::cal_ps_delta_spin(const int npol, const int m) const {
    if (!has_delta_spin) return;

    auto* onsite_p = projectors::OnsiteProjector<double, Device>::get_instance();
    const std::complex<double>* becp = onsite_p->get_becp();

    // 获取 SpinConstrain 实例
    spinconstrain::SpinConstrain<std::complex<double>>& sc =
        spinconstrain::SpinConstrain<std::complex<double>>::getScInstance();
    auto& constrain = sc.get_constrain();  // 目标磁矩
    auto& lambda = sc.get_sc_lambda();      // λ 参数

    // 初始化索引数据
    if (!init_delta_spin) {
        init_delta_spin = true;
        resmem_int_op()(ctx, ip_iat, onsite_p->get_tot_nproj());
        resmem_complex_op()(ctx, lambda_coeff, ucell->nat * 4);
        // ...
    }

    // 准备 λ 系数（转换为 Pauli 矩阵形式）
    std::vector<std::complex<double>> tmp_lambda_coeff(ucell->nat * 4);
    for (int iat = 0; iat < ucell->nat; iat++) {
        tmp_lambda_coeff[iat * 4]     = std::complex<double>(lambda[iat][2], 0.0);
        tmp_lambda_coeff[iat * 4 + 1] = std::complex<double>(lambda[iat][0], lambda[iat][1]);
        tmp_lambda_coeff[iat * 4 + 2] = std::complex<double>(lambda[iat][0], -lambda[iat][1]);
        tmp_lambda_coeff[iat * 4 + 3] = std::complex<double>(-lambda[iat][2], 0.0);
    }

    // 调用 kernel
    hamilt::onsite_ps_op<Real, Device>()(
        ctx, m, npol, ip_iat, tnp, lambda_coeff, ps, becp);
}
```

---

## SpinConstrain 类

### 核心数据结构

```cpp
// spin_constrain.h
template <typename FPTYPE>
class SpinConstrain {
    // 目标磁矩
    std::vector<ModuleBase::Vector3<double>> constrain;

    // λ 参数
    std::vector<ModuleBase::Vector3<double>> lambda;

    // 当前磁矩
    std::vector<ModuleBase::Vector3<double>> mi;

    // 收敛参数
    double sc_thr;      // 收敛阈值
    int nsc;            // 最大迭代次数
    double alpha_trial; // 步长
};
```

### 关键方法

```cpp
// 初始化
void init_sc(double sc_thr, int nsc, ...);

// 计算磁矩
void cal_mi_pw();  // PW 版本

// λ 循环
void run_lambda_loop(int outer_step, bool rerun = true);

// 从 λ 计算磁矩
void cal_mw_from_lambda(int i_step, ...);

// 更新波函数和电荷
void update_psi_charge(const ModuleBase::Vector3<double>* delta_lambda, bool pw_solve = true);
```

---

## λ 系数的 Pauli 矩阵形式

### 非共线自旋的哈密顿量修正

$$\Delta \hat{H} = -\boldsymbol{\lambda} \cdot \boldsymbol{\sigma} = -(\lambda_x \sigma_x + \lambda_y \sigma_y + \lambda_z \sigma_z)$$

### 矩阵形式

$$-\boldsymbol{\lambda} \cdot \boldsymbol{\sigma} = \begin{pmatrix} -\lambda_z & -\lambda_x + i\lambda_y \\ -\lambda_x - i\lambda_y & \lambda_z \end{pmatrix}$$

### 代码实现

```cpp
// λ = (λx, λy, λz) 转换为 4 个系数
tmp_lambda_coeff[iat * 4]     = λz           // σ_z ↑↑
tmp_lambda_coeff[iat * 4 + 1] = λx + iλy     // σ_x - iσ_y
tmp_lambda_coeff[iat * 4 + 2] = λx - iλy     // σ_x + iσ_y
tmp_lambda_coeff[iat * 4 + 3] = -λz          // σ_z ↓↓
```

---

## λ 循环算法

### 迭代流程

```
1. 初始化 λ
2. 计算 H(λ) 和 ψ(λ)
3. 计算磁矩 M(λ)
4. 检查收敛: |M - M_target| < sc_thr?
5. 更新 λ: λ_new = λ + α × (M_target - M)
6. 返回步骤 2
```

### 关键代码

```cpp
// lambda_loop.cpp
void SpinConstrain::run_lambda_loop(int outer_step, bool rerun) {
    for (int i_step = 0; i_step < nsc; i_step++) {
        // 计算磁矩
        cal_mi_pw();

        // 计算 RMS 误差
        double rms_error = 0;
        for (int iat = 0; iat < nat; iat++) {
            rms_error += (mi[iat] - constrain[iat]).norm2();
        }
        rms_error = sqrt(rms_error / nat);

        // 检查收敛
        if (rms_error < sc_thr) {
            break;
        }

        // 更新 λ
        for (int iat = 0; iat < nat; iat++) {
            delta_lambda[iat] = alpha_trial * (constrain[iat] - mi[iat]);
            lambda[iat] += delta_lambda[iat];
        }

        // 更新波函数
        update_psi_charge(delta_lambda);
    }
}
```

---

## GPU 实现

### onsite_ps_op (DeltaSpin 版本)

```cpp
// kernels/onsite_op.h
template <typename FPTYPE, typename Device>
struct onsite_ps_op {
    // DeltaSpin 版本
    void operator() (
        const Device* dev,
        const int& npm,           // nbands
        const int npol,           // 自旋分量数 (2)
        const int* ip_iat,        // 投影函数 → 原子映射
        const int& tnp,           // 总投影函数数
        const std::complex<FPTYPE>* lambda_coeff,  // λ 系数
        std::complex<FPTYPE>* ps, // 输出
        const std::complex<FPTYPE>* becp);  // <α|ψ>
};
```

### CUDA Kernel

```cuda
// kernels/cuda/onsite_op.cu
// ps[ip * npm + ib] = sum_{spin} lambda_coeff[iat * 4 + spin] * becp[...]
```

---

## 与 DFT+U 的协同

### 同时启用

```cpp
// 在 HamiltPW 构造函数中
if (PARAM.inp.sc_mag_switch || PARAM.inp.dft_plus_u) {
    Operator* onsite = new OnsiteProj<OperatorPW<T, Device>>(
        isk, ucell,
        PARAM.inp.sc_mag_switch,  // has_delta_spin
        PARAM.inp.dft_plus_u > 0); // has_dftu
    this->ops->add(onsite);
}
```

### cal_ps_delta_spin() 和 cal_ps_dftu() 的关系

- DeltaSpin 先计算 `ps = λ × becp`
- DFT+U 再累加 `ps += V_U × becp`
- 最后 `hpsi += |α> × ps`

---

## 参数控制

| 参数 | 说明 |
|------|------|
| `sc_mag_switch` | 启用约束磁化 |
| `sc_thr` | 收敛阈值 |
| `nsc` | 最大迭代次数 |
| `sc_drop_thr` | 阈值下降参数 |
| `alpha_trial` | 初始步长 |

### INPUT 文件示例

```python
sc_mag_switch = 1
sc_thr = 1e-5
nsc = 100
alpha_trial = 0.01
sc_drop_thr = 0.01
```

### 目标磁矩设置

```python
# 在 STRU 文件中
Mag_constrain  # 开启约束
1.0 0.0 0.0   # 目标磁矩 (x, y, z) 方向
```

---

## 使用场景

### 1. 研究磁性材料的基态

- 约束磁矩到不同构型
- 比较能量，确定基态

### 2. 自旋螺旋结构

- 约束不同原子的磁矩方向
- 计算自旋螺旋的能量

### 3. 自旋动力学

- 模拟磁矩翻转过程
- 计算磁各向异性

---

## 调试建议

### 检查点

1. **constrain 值**：验证目标磁矩设置
2. **λ 初始值**：通常从 0 开始
3. **收敛行为**：观察 RMS 误差下降
4. **alpha_trial**：调整步长

### 验证代码

```cpp
// 在 run_lambda_loop() 中添加
std::cout << "DeltaSpin step=" << i_step
          << " RMS=" << rms_error << std::endl;
for (int iat = 0; iat < nat; ++iat) {
    if (constrain[iat].norm() > 0) {
        std::cout << "iat=" << iat
                  << " M=" << mi[iat]
                  << " target=" << constrain[iat]
                  << " lambda=" << lambda[iat] << std::endl;
    }
}
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-dftu|DFT+U PW 实现详解]]
- [[abacus-pw-heterogeneous|异构计算框架]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 数学推导

---


*Created: 2026-04-08*
*Issue: PW DeltaSpin (Spin-Constrained DFT) Implementation*