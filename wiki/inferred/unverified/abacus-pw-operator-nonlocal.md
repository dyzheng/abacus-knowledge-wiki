# PW Nonlocal 算子详解

> 非局域赝势算子的算法细节和工程实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/ |
| **核心文件** | nonlocal_pw.h, nonlocal_pw.cpp |
| **计算类型** | pw_nonlocal |

---

## 物理公式

### 非局域赝势

$$V_{NL} = \sum_I \sum_{lm} |\beta_I^{lm}\rangle D_I^{lm,l'm'} \langle\beta_I^{l'm'}|$$

其中：
- $I$：原子索引
- $lm$：角量子数索引
- $\beta_I^{lm}$：投影函数
- $D_I^{lm,l'm'}$：D 矩阵（非局域势强度）

### 作用到波函数

$$V_{NL}|\psi\rangle = \sum_{I,lm} |\beta_I^{lm}\rangle D_I^{lm,l'm'} \langle\beta_I^{l'm'}|\psi\rangle$$

**计算分三步**：
1. 计算 $\langle\beta|\psi\rangle$（投影）
2. 计算 $D \times \langle\beta|\psi\rangle$
3. 计算 $|\beta\rangle \times (D \times \langle\beta|\psi\rangle)$

---

## 算法实现

### 类定义

```cpp
// nonlocal_pw.h
template<typename T, typename Device>
class Nonlocal<OperatorPW<T, Device>> : public OperatorPW<T, Device>
{
private:
    using Real = typename GetTypeReal<T>::type;

    const int* isk = nullptr;               // 自旋索引
    const pseudopot_cell_vnl* ppcell = nullptr; // 赝势数据
    const UnitCell* ucell = nullptr;        // 晶胞信息
    const ModulePW::PW_Basis_K* wfcpw = nullptr; // FFT 基组

    // 核心数据
    Real* deeq = nullptr;          // D 矩阵 (nspin, nat, nh, nh)
    T* deeq_nc = nullptr;          // 非共线 D 矩阵
    T* vkb = nullptr;              // <G|β> 矩阵 (nkb, npw)

    // 中间缓冲
    mutable T* ps = nullptr;       // D × becp
    mutable T* becp = nullptr;     // <β|ψ>
};
```

### 核心计算流程

```cpp
// nonlocal_pw.cpp:147-199
void Nonlocal::act(...) {
    if (ppcell->nkb > 0) {
        int nkb = ppcell->nkb;

        // Step 1: 计算 <β|ψ> = vkb† × ψ
        if (nbands == 1) {
            gemv_op()(ctx, 'C', npw, nkb, &one, vkb, ..., tmpsi_in, ..., &zero, becp, ...);
        } else {
            gemm_op()(ctx, 'C', 'N', nkb, nbands, npw, &one, vkb, ..., tmpsi_in, ..., &zero, becp, ...);
        }

        // MPI 归约
        Parallel_Reduce::reduce_pool(becp, nkb * nbands);

        // Step 2: 计算 D × <β|ψ>
        this->add_nonlocal_pp(tmhpsi, becp, nbands);
    }
}
```

### add_nonlocal_pp 详细实现

```cpp
// nonlocal_pw.cpp:67-127
void Nonlocal::add_nonlocal_pp(T* hpsi_in, const T* becp, const int m) const {
    int nkb = ppcell->nkb;

    // 初始化 ps = 0
    setmem_complex_op()(ctx, ps, 0, nkb * m);

    int sum = 0;
    int iat = 0;
    const int current_spin = isk[ik];

    // 遍历所有原子类型
    for (int it = 0; it < ucell->ntype; it++) {
        const int nproj = ucell->atoms[it].ncpp.nh;  // 投影函数数

        // 对每个原子计算 ps = D × becp
        nonlocal_op()(ctx,
            ucell->atoms[it].na, m, nproj,    // 循环大小
            sum, iat, current_spin, nkb,      // 索引参数
            deeq, ps, becp);                  // 数据

        sum += nproj * ucell->atoms[it].na;
        iat += ucell->atoms[it].na;
    }

    // Step 3: 计算 |β> × ps
    if (m == 1) {
        gemv_op()(ctx, 'N', npw, nkb, &one, vkb, ..., ps, ..., &one, hpsi_in, ...);
    } else {
        gemm_op()(ctx, 'N', 'T', npw, m, nkb, &one, vkb, ..., ps, ..., &one, hpsi_in, ...);
    }
}
```

---

## 关键数据结构

### vkb 矩阵

$$vkb_{I,lm}(G) = \langle G|\beta_I^{lm}\rangle$$

**维度**：`nkb × npw`
- `nkb` = Σ_I nh_I（所有原子的投影函数总数）
- `npw` = 当前 k 点的平面波数

**计算**：`ppcell->getvnl(ik)`

### deeq 张量

$$deeq(s, I, lm, l'm') = D_I^{lm,l'm'}(s)$$

**维度**：`nspin × nat × nhm × nhm`
- `nhm` = 最大投影函数数

---

## 计算复杂度分析

### 时间复杂度

| 步骤 | 操作 | 复杂度 |
|------|------|--------|
| Step 1 | gemv/gemm | O(nkb × npw × nband) |
| MPI 归约 | reduce | O(nkb × nband) |
| Step 2 | 循环 | O(nat × nh² × nband) |
| Step 3 | gemv/gemm | O(nkb × npw × nband) |

**总复杂度**：O(nkb × npw × nband)

### 内存占用

| 数据 | 大小 |
|------|------|
| vkb | nkb × npw |
| becp | nkb × nband |
| ps | nkb × nband |
| deeq | nspin × nat × nhm² |

---

## USPP 特殊处理

### 超软赝势的 S 矩阵

对于 USPP，需要额外处理 S 矩阵：

$$\hat{S} = 1 + \sum_I \sum_{lm} |\beta_I^{lm}\rangle q_I^{lm,l'm'} \langle\beta_I^{l'm'}|$$

**sPsi 方法**：
```cpp
// hamilt_pw.cpp:225-302
void HamiltPW::sPsi(const T* psi_in, T* spsi, ...) {
    if (PARAM.globalv.use_uspp) {
        // S|ψ⟩ = |ψ⟩ + Σ |β⟩ q ⟨β|ψ⟩

        // 1. <β|ψ>
        gemv_op()(ctx, 'C', npw, nkb, &one, vkb, ..., psi_in, ..., &zero, becp, ...);
        Parallel_Reduce::reduce_pool(becp, nkb * nbands);

        // 2. q × <β|ψ>
        for (int it = 0; it < ucell->ntype; it++) {
            // 使用 qq_nt (q 矩阵)
            gemm_op()(ctx, 'N', 'N', nh, nbands, nh, &one, qqc, ..., becp, ..., &zero, ps, ...);
        }

        // 3. |β> × ps
        gemv_op()(ctx, 'N', npw, nkb, &one, vkb, ..., ps, ..., &one, spsi, ...);
    }
}
```

---

## GPU 实现

### nonlocal_op

```cpp
// kernels/nonlocal_op.h
template <typename FPTYPE, typename Device>
struct nonlocal_pw_op {
    void operator() (
        const Device* dev,
        const int& na,      // 原子数
        const int& m,       // 能带数
        const int& nproj,   // 投影函数数
        const int& sum,     // 偏移
        const int& iat,     // 原子索引
        const int& current_spin,
        const int& nkb,
        const Real* deeq,
        T* ps,
        const T* becp);
};
```

### CUDA Kernel

```cuda
// kernels/cuda/nonlocal_op.cu
// ps[ip2 * m + ib] += deeq[spin, iat, ip, ip2] * becp[ib * nkb + sum + ip]
```

---

## init 方法

### 更新 vkb

每次切换 k 点时，需要重新计算 vkb：

```cpp
// nonlocal_pw.cpp:49-59
void Nonlocal::init(const int ik_in) {
    this->ik = ik_in;

    // 重新计算 vkb = <G|β> for new k-point
    if (ppcell->nkb > 0) {
        ppcell->getvnl(ctx, *ucell, ik, vkb);
    }

    // 继续链表
    if (next_op != nullptr) {
        next_op->init(ik_in);
    }
}
```

**关键**：`getvnl()` 计算每个 k 点的 vkb，涉及结构因子。

---

## 调试建议

### 检查点

1. **nkb 值**：应 > 0 如果有非局域势
2. **vkb 有效性**：在 init() 后检查
3. **deeq 值**：检查是否合理
4. **内存分配**：becp, ps 是否足够大

### 验证代码

```cpp
// 在 act() 中添加
std::cout << "Nonlocal: ik=" << ik
          << " nkb=" << ppcell->nkb
          << " npw=" << npw
          << " nbands=" << nbands << std::endl;

// 检查 vkb 范数
Real vkb_norm = 0;
for (int i = 0; i < ppcell->nkb * npw; ++i) {
    vkb_norm += std::norm(vkb[i]);
}
std::cout << "vkb_norm=" << vkb_norm << std::endl;

// 检查 deeq
for (int iat = 0; iat < ucell->nat; ++iat) {
    for (int ip = 0; ip < ppcell->nhm; ++ip) {
        for (int ip2 = 0; ip2 < ppcell->nhm; ++ip2) {
            std::cout << "deeq(" << iat << "," << ip << "," << ip2 << ")="
                      << deeq[current_spin * nat * nhm * nhm + iat * nhm * nhm + ip * nhm + ip2]
                      << std::endl;
        }
    }
}
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-ekinetic|Ekinetic 算子详解]]
- [[abacus-pw-operator-veff|Veff 算子详解]]
- [[abacus-pw-heterogeneous|异构计算框架]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Issue: PW Nonlocal Operator*