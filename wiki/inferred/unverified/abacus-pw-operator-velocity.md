# PW Velocity 算子详解

> rt-TDDFT 中速度算符的平面波实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/ |
| **核心文件** | velocity_pw.h, velocity_pw.cpp |
| **用途** | rt-TDDFT 电流计算 |

---

## 物理原理

### 速度算符定义

$$\hat{v} = \frac{i}{\hbar} [\hat{H}, \hat{r}] = \frac{\hat{p}}{m} + \frac{i}{\hbar} [V_{NL}, \hat{r}]$$

### 分解

**动能部分**：
$$\hat{v}_p = \frac{\hat{p}}{m} = -\frac{i\hbar}{m} \nabla$$

**非局域势部分**：
$$\hat{v}_{NL} = \frac{i}{\hbar} [V_{NL}, \hat{r}]$$

### 电流计算

$$\mathbf{J}(t) = \sum_n f_n \langle \psi_n(t) | \hat{v} | \psi_n(t) \rangle$$

---

## 算法实现

### 类定义

```cpp
// velocity_pw.h
class Velocity {
public:
    Velocity(const ModulePW::PW_Basis_K* wfcpw_in,
             const int* isk_in,
             pseudopot_cell_vnl* ppcell_in,
             const UnitCell* ucell_in,
             const bool nonlocal_in = true);

    void init(const int ik_in);  // 更新 k 点

    // 核心方法：计算 v|ψ⟩
    void act(const psi::Psi<std::complex<double>>* psi_in,
             const int n_npwx,
             const std::complex<double>* tmpsi_in,
             std::complex<double>* tmhpsi,  // 输出：v_x|ψ⟩, v_y|ψ⟩, v_z|ψ⟩
             const bool add = false) const;

private:
    const ModulePW::PW_Basis_K* wfcpw;
    const int* isk;
    pseudopot_cell_vnl* ppcell;
    const UnitCell* ucell;
    bool nonlocal = true;  // 是否包含非局域势贡献
    double tpiba;          // 倒格子单位
};
```

---

## 核心计算流程

### act() 方法

```cpp
void Velocity::act(..., const std::complex<double>* psi0, std::complex<double>* vpsi, ...) {
    // Part 1: 动能部分 p/m
    // v_p|ψ⟩ = G × tpiba × |ψ⟩
    for (int ib = 0; ib < n_npwx; ++ib) {
        for (int ig = 0; ig < npw; ++ig) {
            const Vector3<double>& g = wfcpw->getgpluskcar(ik, ig);
            vpsi[ig]                       = psi0[ig] * g.x * tpiba;
            vpsi[ig + n_npwx * max_npw]    = psi0[ig] * g.y * tpiba;
            vpsi[ig + 2 * n_npwx * max_npw] = psi0[ig] * g.z * tpiba;
        }
    }

    // Part 2: 非局域势部分 i[V_NL, r]/ℏ
    if (ppcell->nkb > 0 && nonlocal) {
        // 1. 计算 <β|ψ>
        zgemm_(&transC, &transN, &nkb, &n_npwx, &npw,
               &ONE, ppcell->vkb.c, &max_npw, psi0, &max_npw,
               &ZERO, becp1.c, &nkb);

        // 计算 <∇β|ψ>
        zgemm_(&transC, &transN, &nkb3, &n_npwx, &npw,
               &ONE, ppcell->gradvkb.ptr, &max_npw, psi0, &max_npw,
               &ZERO, becp2.c, &nkb3);

        // 2. 计算 D × <β|ψ>
        for (it, ia, ip, ip2) {
            ps1(sumip2, ib) += deeq(iat, ip, ip2) * becp1(ib, sumip);
            ps2(sumip2, ib) += deeq(iat, ip, ip2) * becp2(ib, sumip);
        }

        // 3. 计算 |∇β> × ps + |β> × ps'
        for (int id = 0; id < 3; ++id) {
            zgemm_(&transN, &transT, &npw, &npm, &nkb,
                   &ONE, gradvkb.ptr + id * max_npw * nkb, &max_npw, ps1.c, &n_npwx,
                   &ONE, vpsi + id * max_npw * n_npwx, &max_npw);
            zgemm_(&transN, &transT, &npw, &npm, &nkb,
                   &ONE, vkb.c, &max_npw, ps2.c + id * n_npwx * nkb, &n_npwx,
                   &ONE, vpsi + id * max_npw * n_npwx, &max_npw);
        }
    }
}
```

---

## 非局域势贡献详解

### 数学推导

$$\langle\psi|\hat{v}_{NL}|\psi\rangle = \frac{i}{\hbar} \langle\psi|[V_{NL}, r]|\psi\rangle$$

利用：
$$\nabla_q V_{NL}(q, q') = i [V_{NL}, r]$$

得到：
$$\hat{v}_{NL} = \frac{1}{\hbar} (\nabla_q + \nabla_{q'}) V_{NL}(q, q')$$

### 具体计算

**三步计算**：

1. `<β|ψ>` 和 `<∇β|ψ>`
2. `ps1 = D × <β|ψ>` 和 `ps2 = D × <∇β|ψ>`
3. `v|ψ⟩ = |∇β⟩ × ps1 + |β⟩ × ps2`

---

## 数据结构

### gradvkb

**定义**：投影函数的梯度
$$\nabla \beta_{lm}^I(G) = \frac{\partial \beta_{lm}^I(G)}{\partial G}$$

**维度**：`3 × nkb × npw`

**计算**：`ppcell->initgradq_vnl()` 和 `ppcell->getgradq_vnl(ik)`

---

## 与 Nonlocal 算子的对比

| 方面 | Nonlocal | Velocity |
|------|----------|----------|
| **计算** | H|ψ⟩ = p²/2m|ψ⟩ + V_NL|ψ⟩ | v|ψ⟩ = p/m|ψ⟩ + i[V_NL, r]/ℏ|ψ⟩ |
| **投影函数** | β | β, ∇β |
| **矩阵乘法** | 2 次 gemv/gemm | 4 次 gemv/gemm |
| **输出维度** | 1 × npw | 3 × npw (vx, vy, vz) |

---

## 性能分析

### 计算复杂度

| 部分 | 复杂度 |
|------|--------|
| 动能部分 | O(nband × npw) |
| <β|ψ> | O(nkb × npw × nband) |
| <∇β|ψ> | O(3 × nkb × npw × nband) |
| D × becp | O(nat × nh² × nband) |
| |∇β> × ps | O(3 × nkb × npw × nband) |

**总复杂度**：O(nkb × npw × nband)

### 内存占用

| 数据 | 大小 |
|------|------|
| vkb | nkb × npw |
| gradvkb | 3 × nkb × npw |
| becp1 | nkb × nband |
| becp2 | 3 × nkb × nband |
| ps1 | nkb × nband |
| ps2 | 3 × nkb × nband |

---

## 使用示例

### 计算电流

```cpp
Velocity vel(wfcpw, isk, ppcell, ucell, true);
vel.init(ik);
vel.act(psi, nbands, psi_in, vpsi, false);

// vpsi 包含 v_x|ψ⟩, v_y|ψ⟩, v_z|ψ⟩
// 电流 = sum_n f_n * <ψ_n|v|ψ_n>
```

---

## 调试建议

### 检查点

1. **tpiba 值**：应该 > 0
2. **gradvkb 初始化**：确保 `initgradq_vnl()` 被调用
3. **输出维度**：vpsi 应该是 3 × nbands × npw

### 验证代码

```cpp
// 检查速度算符的厄米性
// <ψ|v|ψ> 应该是实数
std::complex<double> vx = 0;
for (int i = 0; i < npw; i++) {
    vx += conj(psi[i]) * vpsi[i];
}
std::cout << "<v_x> = " << vx << std::endl;
if (std::abs(vx.imag()) > 1e-10) {
    std::cout << "WARNING: <v_x> should be real!" << std::endl;
}
```

---

## 相关文档

- [[abacus-pw-operator-nonlocal|Nonlocal 算子详解]]
- [[abacus-tddft-lcao-implementation|rt-TDDFT 实现详解]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 数学推导

---


*Created: 2026-04-08*
*Issue: PW Velocity Operator for rt-TDDFT*