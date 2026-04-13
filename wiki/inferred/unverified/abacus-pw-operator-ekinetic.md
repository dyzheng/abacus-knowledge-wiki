# PW Ekinetic 算子详解

> 动能算子的算法细节和工程实现

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/operator_pw/ |
| **核心文件** | ekinetic_pw.h, ekinetic_pw.cpp |
| **计算类型** | pw_ekinetic |

---

## 物理公式

### 动能算子

$$\hat{T} = -\frac{1}{2}\nabla^2$$

### 平面波表示

在 G 空间中：
$$\hat{T}|\psi\rangle = \frac{1}{2}G^2 \times \psi(G)$$

其中 $G$ 是倒格子矢量，单位转换：
$$\text{动能} = \frac{1}{2} G^2 \times \text{tpiba}^2 \times \psi(G)$$

`tpiba` 是倒格子基矢长度单位：
$$\text{tpiba} = \frac{2\pi}{a}$$

---

## 算法实现

### 类定义

```cpp
// ekinetic_pw.h
template<typename T, typename Device>
class Ekinetic<OperatorPW<T, Device>> : public OperatorPW<T, Device>
{
private:
    using Real = typename GetTypeReal<T>::type;

    Real tpiba2 = 0.0;        // tpiba²
    const Real* gk2 = nullptr; // G+K 的模平方 (nks × npwk_max)
    int gk2_row = 0;          // nks
    int gk2_col = 0;          // npwk_max

    // 异构计算
    Device* ctx = {};
    using ekinetic_op = ekinetic_pw_op<Real, Device>;
};
```

### 核心计算方法

```cpp
// ekinetic_pw.cpp:33-47
void Ekinetic::act(
    const int nbands,    // 能带数
    const int nbasis,    // 基函数数 (npw × npol)
    const int npol,      // 自旋分量数 (1 或 2)
    const T* tmpsi_in,   // 输入波函数
    T* tmhpsi,           // 输出 H|ψ⟩
    const int ngk_ik,    // 当前 k 点的平面波数
    const bool is_first_node) const
{
    int max_npw = nbasis / npol;
    const Real* gk2_ik = &(this->gk2[this->ik * this->gk2_col]);

    // 调用 CPU/GPU 实现
    ekinetic_op()(this->ctx, nbands, ngk_ik, max_npw,
                  is_first_node, tpiba2, gk2_ik, tmhpsi, tmpsi_in);
}
```

---

## CPU 实现

### OpenMP 并行

```cpp
// kernels/ekinetic_op.cpp
template <typename FPTYPE>
struct ekinetic_pw_op<FPTYPE, base_device::DEVICE_CPU> {
    void operator()(const base_device::DEVICE_CPU* /*dev*/,
                    const int& nband,
                    const int& npw,
                    const int& max_npw,
                    const bool& is_first_node,
                    const FPTYPE& tpiba2,
                    const FPTYPE* gk2_ik,
                    std::complex<FPTYPE>* tmhpsi,
                    const std::complex<FPTYPE>* tmpsi_in)
    {
        if (is_first_node) {
            // 初始化 hpsi
#ifdef _OPENMP
#pragma omp parallel for
#endif
            for (int ib = 0; ib < nband; ++ib) {
                const int ig0 = ib * max_npw;
                for (int ig = 0; ig < npw; ++ig) {
                    // 核心计算：H|ψ⟩ = G² × tpiba² × ψ
                    tmhpsi[ig + ig0] = gk2_ik[ig] * tpiba2 * tmpsi_in[ig + ig0];
                }
                // 剩余部分置零
                for (int ig = npw; ig < max_npw; ++ig) {
                    tmhpsi[ig + ig0] = 0.0;
                }
            }
        }
        else {
            // 累加到已有 hpsi
#ifdef _OPENMP
#pragma omp parallel for
#endif
            for (int ib = 0; ib < nband; ++ib) {
                const int ig0 = ib * max_npw;
                for (int ig = 0; ig < npw; ++ig) {
                    tmhpsi[ig + ig0] += gk2_ik[ig] * tpiba2 * tmpsi_in[ig + ig0];
                }
            }
        }
    }
};
```

---

## GPU 实现

### CUDA Kernel

```cuda
// kernels/cuda/ekinetic_op.cu
#define THREADS_PER_BLOCK 256

template <typename FPTYPE>
__global__ void ekinetic_pw(
    const int npw,
    const int max_npw,
    const bool is_first_node,
    const FPTYPE tpiba2,
    const FPTYPE* gk2,
    thrust::complex<FPTYPE>* hpsi,
    const thrust::complex<FPTYPE>* psi)
{
    // blockIdx.x = 能带索引
    const int block_idx = blockIdx.x;
    const int thread_idx = threadIdx.x;
    const int start_idx = block_idx * max_npw;

    if (is_first_node) {
        // 初始化模式
        for (int ii = thread_idx; ii < npw; ii += blockDim.x) {
            hpsi[start_idx + ii] = gk2[ii] * tpiba2 * psi[start_idx + ii];
        }
        for (int ii = npw + thread_idx; ii < max_npw; ii += blockDim.x) {
            hpsi[start_idx + ii] = 0.0;
        }
    }
    else {
        // 累加模式
        for (int ii = thread_idx; ii < npw; ii += blockDim.x) {
            hpsi[start_idx + ii] += gk2[ii] * tpiba2 * psi[start_idx + ii];
        }
    }
}
```

### 核函数调用

```cpp
// kernels/cuda/ekinetic_op.cu
template <typename FPTYPE>
void ekinetic_pw_op<FPTYPE, base_device::DEVICE_GPU>::operator()(...) {
    // 启动配置：nband 个 block，每 block 256 线程
    ekinetic_pw<FPTYPE><<<nband, THREADS_PER_BLOCK>>>(
        npw, max_npw, is_first_node, tpiba2,
        gk2_ik, tmhpsi, tmpsi_in);
}
```

---

## 数据流分析

### 输入数据

| 数据 | 类型 | 来源 | 说明 |
|------|------|------|------|
| `tpiba2` | Real | ucell.tpiba2 | 倒格子长度平方 |
| `gk2` | Real* | wfc_basis->get_gk2() | G+K 模平方数组 |
| `tmpsi_in` | complex<T>* | 波函数 | 输入 ψ(G) |

### 输出数据

| 数据 | 类型 | 说明 |
|------|------|------|
| `tmhpsi` | complex<T>* | 输出 T|ψ⟩ |

### 数据依赖

```
ucell.tpiba2  ← 晶格常数
     ↓
wfc_basis->gk2  ← k 点 + G 矢量
     ↓
ψ(G)  ← 波函数
     ↓
T|ψ⟩ = G² × tpiba² × ψ(G)
```

---

## 性能分析

### 计算复杂度

- **时间复杂度**：O(nband × npw)
- **空间复杂度**：O(nband × npw)（输入输出各一份）

### 内存访问模式

```
CPU: 顺序访问，OpenMP 并行
     - tmpsi_in: 读取 (nband × npw)
     - gk2_ik: 读取 (npw，广播)
     - tmhpsi: 写入 (nband × npw)

GPU: 每个 block 处理一个能带
     - 共享内存：无（简单计算）
     - 全局内存：psi, hpsi, gk2
```

### GPU 优化要点

1. **内存合并**：连续访问 psi 和 hpsi
2. **线程束效率**：256 线程/块，充分利用 GPU
3. **避免分歧**：is_first_node 在 block 级别判断

---

## 工程细节

### 模板实例化

```cpp
// ekinetic_pw.cpp
// CPU 版本
template class Ekinetic<OperatorPW<std::complex<float>, base_device::DEVICE_CPU>>;
template class Ekinetic<OperatorPW<std::complex<double>, base_device::DEVICE_CPU>>;

#if ((defined __CUDA) || (defined __ROCM))
// GPU 版本
template class Ekinetic<OperatorPW<std::complex<float>, base_device::DEVICE_GPU>>;
template class Ekinetic<OperatorPW<std::complex<double>, base_device::DEVICE_GPU>>;
#endif
```

### 拷贝构造

```cpp
// ekinetic_pw.cpp:49-64
template<typename T, typename Device>
template<typename T_in, typename Device_in>
Ekinetic<OperatorPW<T, Device>>::Ekinetic(
    const Ekinetic<OperatorPW<T_in, Device_in>>* ekinetic)
{
    this->ik = ekinetic->get_ik();
    this->tpiba2 = ekinetic->get_tpiba2();
    this->gk2 = ekinetic->get_gk2();
    this->gk2_row = ekinetic->get_gk2_row();
    this->gk2_col = ekinetic->get_gk2_col();
}
```

**用途**：设备间数据传输（CPU ↔ GPU）

---

## 调试建议

### 检查点

1. **tpiba2 值**：应该 > 0
2. **gk2 数组**：应该有效指针
3. **npw 值**：应该 ≤ max_npw
4. **内存对齐**：GPU 要求 256B 对齐

### 验证代码

```cpp
// 在 act() 中添加
std::cout << "Ekinetic: ik=" << ik
          << " npw=" << ngk_ik
          << " max_npw=" << max_npw
          << " tpiba2=" << tpiba2 << std::endl;

// 检查 gk2 范围
for (int ig = 0; ig < ngk_ik; ++ig) {
    assert(gk2_ik[ig] >= 0);
}
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-veff|Veff 算子详解]]
- [[abacus-pw-heterogeneous|异构计算框架]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Issue: PW Ekinetic Operator*