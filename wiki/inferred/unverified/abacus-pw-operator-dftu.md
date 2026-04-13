# PW DFT+U 实现详解

> DFT+U 方法的平面波实现细节

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_lcao/module_dftu/ |
| **PW 实现** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/onsite_proj_pw.* |
| **计算类型** | pw_onsite |

---

## 物理原理

### DFT+U 方法

对于强关联体系（如过渡金属氧化物、稀土化合物），DFT 无法正确描述局域 d/f 电子的强关联效应。DFT+U 通过引入 Hubbard U 参数修正：

$$E_{DFT+U} = E_{DFT} + E_{Hubbard}$$

### Hubbard 能量

$$E_{Hubbard} = \frac{U}{2} \sum_m [n_m(1 - n_m)]$$

其中 $n_m$ 是轨道 m 的占据数。

### 有效势

DFT+U 对哈密顿量的修正体现为有效势 $V_U$：

$$V_U^{mm'} = U \left(\frac{1}{2}\delta_{mm'} - n_{m'm}\right)$$

---

## PW 实现架构

### OnsiteProj 算子

```cpp
// onsite_proj_pw.h
template<typename T, typename Device>
class OnsiteProj<OperatorPW<T, Device>> : public OperatorPW<T, Device>
{
private:
    bool has_dftu = false;      // 是否启用 DFT+U

    // DFT+U 数据
    mutable int* orb_l_iat = nullptr;   // 每个原子的关联轨道角量子数
    mutable int* ip_m = nullptr;        // 投影函数的 m 索引
    mutable int* vu_begin_iat = nullptr; // V_U 数据偏移
    mutable T* vu_device = nullptr;     // V_U 有效势

    // 计算 V_U × <α|ψ>
    void cal_ps_dftu(const int npol, const int m) const;
};
```

---

## 计算流程

### act() 方法

```cpp
// onsite_proj_pw.cpp:269-278
void OnsiteProj::act(...) {
    // Step 1: 计算 <α|ψ>（投影）
    this->update_becp(tmpsi_in, npol, nbands);

    // Step 2: 计算 V_U × <α|ψ>（DeltaSpin 部分，可选）
    this->cal_ps_delta_spin(npol, nbands);

    // Step 3: 计算 V_U × <α|ψ>（DFT+U 部分）
    this->cal_ps_dftu(npol, nbands);

    // Step 4: 累加到 hpsi
    this->add_onsite_proj(tmhpsi, npol, nbands);
}
```

### update_becp()

计算投影 <α|ψ>：

```cpp
// onsite_proj_pw.cpp:147-152
void OnsiteProj::update_becp(const T* psi_in, const int npol, const int m) const {
    auto* onsite_p = projectors::OnsiteProjector<double, Device>::get_instance();
    // 计算 <α|ψ> = tab_atomic† × ψ
    onsite_p->overlap_proj_psi(m, psi_in);
}
```

### cal_ps_dftu()

计算 V_U × <α|ψ>：

```cpp
// onsite_proj_pw.cpp:173-242
void OnsiteProj::cal_ps_dftu(const int npol, const int m) const {
    auto* onsite_p = projectors::OnsiteProjector<double, Device>::get_instance();
    const std::complex<double>* becp = onsite_p->get_becp();
    auto* dftu = ModuleDFTU::DFTU::get_instance();

    // 初始化 ps
    if (!has_delta_spin) {
        setmem_complex_op()(ctx, ps, 0, tnp * m);
    }

    // 准备索引数据（首次）
    if (!init_dftu) {
        // orb_l_iat: 每个原子的关联轨道 l
        // ip_m: 投影函数的 m 索引
        // vu_begin_iat: V_U 数据偏移
        ...
    }

    // 同步 V_U 到设备
    syncmem_complex_h2d_op()(ctx, cpu_ctx, vu_device,
                             dftu->get_eff_pot_pw(0),
                             dftu->get_size_eff_pot_pw());

    // 调用 kernel 计算 ps = V_U × becp
    hamilt::onsite_ps_op<Real, Device>()(
        ctx, m, npol,
        orb_l_iat, ip_iat, ip_m, vu_begin_iat, tnp,
        vu_device, ps, becp);
}
```

---

## DFT+U 数据结构

### V_U 有效势

```cpp
// dftu.h
class DFTU {
    // V_U 矩阵 (nat × 4 × (2l+1)²)
    // 4 个分量对应非共线自旋的 4 个 Pauli 矩阵系数
    std::complex<double>* eff_pot_pw;

    // 关联轨道（每个原子类型）
    std::vector<int> orbital_corr;  // -1 表示无关联，否则为 l 值
};
```

### V_U 的结构

对于非共线自旋，V_U 是 2×2 矩阵：

$$V_U = \begin{pmatrix} V_0 + V_3 & V_1 - iV_2 \\ V_1 + iV_2 & V_0 - V_3 \end{pmatrix}$$

存储为 4 个复数：`vu[index_mm + tlp1² × spin]`

---

## OnsiteProjector 类

### 核心功能

```cpp
// onsite_projector.h
namespace projectors {
    template <typename T, typename Device>
    class OnsiteProjector {
        // 计算 |G+K|α⟩（投影函数的平面波表示）
        void tabulate_atomic(const int ik, const char grad = 'n');

        // 计算 <α|ψ> = tab_atomic† × ψ
        void overlap_proj_psi(const int npm, const std::complex<double>* ppsi);

        // 计算轨道占据数
        void cal_occupations(const psi::Psi<...>* psi, const ModuleBase::matrix& wg);

        // 访问器
        std::complex<double>* get_tab_atomic() const;  // |G+K|α⟩
        std::complex<double>* get_becp() const;        // <α|ψ>
        int get_tot_nproj() const;                     // 总投影函数数
        const int& get_nh(int iat) const;              // 每个原子的投影函数数
    };
}
```

### tabulate_atomic()

计算投影函数的平面波表示：

$$|\alpha_I^{lm}(G+K)\rangle = \alpha_{lm}(|G+K|) \times Y_{lm}(\widehat{G+K}) \times e^{i(G+K)\cdot R_I}$$

**步骤**：
1. 径向部分：$\alpha_{lm}(|G+K|)$（从轨道文件读取）
2. 球谐函数：$Y_{lm}(\widehat{G+K})$
3. 结构因子：$e^{i(G+K)\cdot R_I}$

---

## 与 Nonlocal 的对比

| 方面 | Nonlocal (赝势) | OnsiteProj (DFT+U) |
|------|----------------|-------------------|
| **投影函数** | β（赝势投影）| α（原子轨道投影）|
| **强度矩阵** | deeq（赝势参数）| V_U（U 参数计算）|
| **存储** | vkb, deeq | tab_atomic, vu |
| **适用范围** | 所有原子 | 关联原子（d/f 电子）|

---

## PW 和 LCAO 的 DFT+U 投影算符统一性

> **重要结论**：PW 和 LCAO 使用相同的投影算符，U 值可以直接迁移

### 投影算符定义

**共同基础**：数值原子轨道调制投影轨道

$$|\alpha_I^{lm}\rangle = \alpha_{lm}(r) \times Y_{lm}(\hat{r})$$

其中 $\alpha_{lm}(r)$ 是从轨道文件读取的径向部分。

### PW 实现

在平面波基组中，投影函数转换为：

$$|\alpha_I^{lm}(G+K)\rangle = \alpha_{lm}(|G+K|) \times Y_{lm}(\widehat{G+K}) \times e^{i(G+K)\cdot R_I}$$

**实现位置**：`OnsiteProjector::tabulate_atomic()`

### LCAO 实现

在 LCAO 基组中，投影函数直接使用数值原子轨道：

$$|\alpha_I^{lm}\rangle = \text{NAO}(r-R_I)$$

**共享模块**：`module_nao`（数值原子轨道）

### 核心结论

| 方面 | PW | LCAO | 结论 |
|------|-----|------|------|
| **投影算符** | 数值原子轨道调制投影 | 数值原子轨道调制投影 | **相同** |
| **投影函数来源** | 轨道文件 → 转换到 G+K 空间 | 轨道文件 → 直接使用 | **来源相同** |
| **U 值定义** | 基于投影算符 | 基于投影算符 | **定义相同** |
| **U 值迁移** | ✅ 可迁移 | ✅ 可迁移 | **直接迁移** |

### 实践建议

```
1. VASP → ABACUS 的 U 值迁移：
   - 确保 PW 和 LCAO 使用相同轨道文件
   - U 值可以直接迁移，无需重新标定

2. PW ↔ LCAO 验证：
   - 相同体系，相同 U 值
   - 对比磁矩、能量
   - 应得到一致结果（基组收敛条件下）

3. 精度差异来源：
   - 基组收敛性（ecutwfc vs 基组大小）
   - 不是投影算符差异
```

---

## GPU 实现

### onsite_ps_op

```cpp
// kernels/onsite_op.h
template <typename FPTYPE, typename Device>
struct onsite_ps_op {
    // DFT+U 版本
    void operator() (
        const Device* dev,
        const int& npm,
        const int npol,
        const int* orb_l_iat,    // 关联轨道 l
        const int* ip_iat,       // 投影函数对应的原子
        const int* ip_m,         // 投影函数的 m 索引
        const int* vu_begin_iat, // V_U 数据偏移
        const int& tnp,          // 总投影函数数
        const std::complex<FPTYPE>* vu,  // V_U 数据
        std::complex<FPTYPE>* ps,        // 输出
        const std::complex<FPTYPE>* becp); // <α|ψ>
};
```

---

## 参数控制

| 参数 | 说明 |
|------|------|
| `dft_plus_u` | 启用 DFT+U（1: 标准，2: 简化）|
| `orbital_corr` | 关联轨道（每个原子类型）|
| `hubbard_u` | U 参数（每个原子类型）|
| `onsite_radius` | 投影半径 |

---

## 使用示例

### INPUT 文件

```python
dft_plus_u = 1
onsite_radius = 5.0  # Bohr

# STRU 文件中定义
# Hubbard_U 4.0  # U 参数
```

---

## 调试建议

### 检查点

1. **orbital_corr**：确保正确设置了关联轨道
2. **hubbard_u**：验证 U 参数值
3. **onsite_radius**：确保足够大以包含轨道
4. **V_U 值**：检查有效势是否合理

### 验证代码

```cpp
// 在 cal_ps_dftu() 中添加
auto* dftu = ModuleDFTU::DFTU::get_instance();
std::cout << "DFT+U: ncorr=" << dftu->get_ncorr() << std::endl;
for (int iat = 0; iat < ucell->nat; ++iat) {
    const int it = ucell->iat2it[iat];
    if (dftu->orbital_corr[it] != -1) {
        std::cout << "iat=" << iat << " l=" << dftu->orbital_corr[it] << std::endl;
    }
}
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-deltaspin|DeltaSpin PW 实现详解]]
- [[abacus-pw-heterogeneous|异构计算框架]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 数学推导

---


*Created: 2026-04-08*
*Issue: PW DFT+U Implementation*