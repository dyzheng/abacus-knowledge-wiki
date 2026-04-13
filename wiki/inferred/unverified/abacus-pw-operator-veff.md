# PW Veff 算子详解

> 有效势算子的算法细节和工程实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/ |
| **核心文件** | veff_pw.h, veff_pw.cpp |
| **计算类型** | pw_veff |

---

## 物理公式

### 有效势

$$V_{eff} = V_{local} + V_H + V_{xc} + V_{ext}$$

其中：
- $V_{local}$：局域离子势
- $V_H$：Hartree 势
- $V_{xc}$：交换关联势
- $V_{ext}$：外场势（电场、门电势等）

### 作用到波函数

$$V_{eff}|\psi\rangle = V_{eff}(r) \times \psi(r)$$

**需要在实空间进行点乘**，因此需要 FFT 变换。

---

## 算法实现

### 类定义

```cpp
// veff_pw.h
template<typename T, typename Device>
class Veff<OperatorPW<T, Device>> : public OperatorPW<T, Device>
{
private:
    using Real = typename GetTypeReal<T>::type;

    const int* isk = nullptr;           // 自旋索引
    const Real* veff = nullptr;         // 有效势数据 (nspin × nrxx)
    int veff_row = 0;                   // nspin
    int veff_col = 0;                   // nrxx (实空间格点数)

    const ModulePW::PW_Basis_K* wfcpw = nullptr; // FFT 基组

    mutable T* porter = nullptr;        // FFT 中间缓冲
    mutable T* porter1 = nullptr;       // 自旋极化第二分量缓冲
};
```

### 核心计算流程

```
1. FFT: ψ(G) → ψ(r)          (recip_to_real)
2. 点乘: ψ(r) × V_eff(r)      (veff_op)
3. FFT: ψ'(r) → ψ'(G)         (real_to_recip)
```

### 核心代码

```cpp
// veff_pw.cpp:48-98
void Veff::act(
    const int nbands,
    const int nbasis,
    const int npol,
    const T* tmpsi_in,
    T* tmhpsi,
    const int ngk_ik,
    const bool is_first_node) const
{
    int max_npw = nbasis / npol;
    const int current_spin = this->isk[this->ik];

    for (int ib = 0; ib < nbands; ib += npol) {
        if (npol == 1) {
            // 非自旋极化或共线自旋
            // Step 1: G → r
            wfcpw->recip_to_real(this->ctx, tmpsi_in, this->porter, this->ik);

            // Step 2: ψ(r) × V(r)
            if (this->veff_col != 0) {
                veff_op()(this->ctx, this->veff_col, this->porter,
                          this->veff + current_spin * this->veff_col);
            }

            // Step 3: r → G
            wfcpw->real_to_recip(this->ctx, this->porter, tmhpsi, this->ik, true);
        }
        else {
            // 非共线自旋 (npol == 2)
            // 需要处理自旋上下两个分量
            wfcpw->recip_to_real(this->ctx, tmpsi_in, this->porter, this->ik);
            wfcpw->recip_to_real(this->ctx, tmpsi_in + max_npw, this->porter1, this->ik);

            if (this->veff_col != 0) {
                const Real* current_veff[4];
                for (int is = 0; is < 4; is++) {
                    current_veff[is] = this->veff + is * this->veff_col;
                }
                veff_op()(this->ctx, this->veff_col, this->porter, this->porter1, current_veff);
            }

            wfcpw->real_to_recip(this->ctx, this->porter, tmhpsi, this->ik, true);
            wfcpw->real_to_recip(this->ctx, this->porter1, tmhpsi + max_npw, this->ik, true);
        }

        tmhpsi += max_npw * npol;
        tmpsi_in += max_npw * npol;
    }
}
```

---

## 非共线自旋处理

### 势能矩阵

非共线自旋的有效势是 2×2 矩阵：

$$V_{eff} = \begin{pmatrix} V_0 + V_3 & V_1 - iV_2 \\ V_1 + iV_2 & V_0 - V_3 \end{pmatrix}$$

### 计算公式

```cpp
// veff_pw.cpp 注释
// ψ_up'   = (V_0 + V_3) × ψ_up + (V_1 - iV_2) × ψ_down
// ψ_down' = (V_1 + iV_2) × ψ_up + (V_0 - V_3) × ψ_down

T sup, sdown;
for (int ir = 0; ir < veff_col; ir++) {
    sup = porter[ir] * (veff[0][ir] + veff[3][ir])
        + porter1[ir] * (veff[1][ir] - T(0.0, 1.0) * veff[2][ir]);
    sdown = porter1[ir] * (veff[0][ir] - veff[3][ir])
          + porter[ir] * (veff[1][ir] + T(0.0, 1.0) * veff[2][ir]);
    porter[ir] = sup;
    porter1[ir] = sdown;
}
```

---

## FFT 操作

### FFT 基组

```cpp
const ModulePW::PW_Basis_K* wfcpw;
```

**关键方法**：
- `recip_to_real()`：G 空间 → r 空间
- `real_to_recip()`：r 空间 → G 空间

### FFT 性能影响

| 操作 | 复杂度 | 内存 |
|------|--------|------|
| recip_to_real | O(N log N) | O(N) |
| 点乘 | O(N) | O(1) |
| real_to_recip | O(N log N) | O(N) |

**其中 N = nrxx（实空间格点数）**

---

## 势能来源

### Potential 注册

```cpp
// hamilt_pw.cpp 构造函数
std::vector<std::string> pot_register_in;
if (PARAM.inp.vion_in_h) {
    pot_register_in.push_back("local");    // 局域离子势
}
if (PARAM.inp.vh_in_h) {
    pot_register_in.push_back("hartree");  // Hartree 势
}
pot_register_in.push_back("xc");           // 交换关联势
if (PARAM.inp.imp_sol) {
    pot_register_in.push_back("surchem");  // 隐式溶剂
}
if (PARAM.inp.efield_flag) {
    pot_register_in.push_back("efield");   // 电场
}
if (PARAM.inp.gate_flag) {
    pot_register_in.push_back("gatefield"); // 门电势
}

// 注册到 Potential 对象
pot_in->pot_register(pot_register_in);
```

---

## 数据流分析

### 输入数据

| 数据 | 类型 | 来源 | 说明 |
|------|------|------|------|
| `veff` | Real* | Potential | 有效势 (nspin × nrxx) |
| `tmpsi_in` | complex<T>* | 波函数 | ψ(G) |
| `isk` | int* | K_Vectors | 自旋索引 |

### 中间缓冲

| 数据 | 大小 | 用途 |
|------|------|------|
| `porter` | nrxx | FFT 缓冲 |
| `porter1` | nrxx | 非共线自旋第二分量 |

### 输出数据

| 数据 | 类型 | 说明 |
|------|------|------|
| `tmhpsi` | complex<T>* | V_eff|ψ⟩ |

---

## 性能优化

### 内存管理

```cpp
// 构造函数中分配
resmem_complex_op()(this->ctx, this->porter, wfcpw->nmaxgr);
resmem_complex_op()(this->ctx, this->porter1, wfcpw->nmaxgr);

// 析构函数中释放
delmem_complex_op()(this->ctx, this->porter);
delmem_complex_op()(this->ctx, this->porter1);
```

### FFT 批处理

对于多个能带，循环调用 FFT。未来可优化为批处理 FFT。

---

## 调试建议

### 检查点

1. **veff 数据**：是否已注册并计算
2. **FFT 正确性**：检查 recip_to_real / real_to_recip
3. **自旋索引**：isk[this->ik] 应在 [0, nspin) 范围

### 验证代码

```cpp
// 在 act() 中添加
std::cout << "Veff: ik=" << ik
          << " spin=" << current_spin
          << " npw=" << ngk_ik
          << " nrxx=" << veff_col << std::endl;

// 检查势能值
Real veff_sum = 0;
for (int ir = 0; ir < veff_col; ++ir) {
    veff_sum += veff[current_spin * veff_col + ir];
}
std::cout << "veff_sum=" << veff_sum << std::endl;
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-ekinetic|Ekinetic 算子详解]]
- [[abacus-pw-operator-nonlocal|Nonlocal 算子详解]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Issue: PW Veff Operator*