# PW 异构计算框架详解

> CPU/GPU 设备抽象和 kernel 实现分析

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/kernels/ |
| **核心文件** | *_op.h, *_op.cpp, cuda/*.cu |

---

## 架构设计

### 设备抽象层

```cpp
// 模板参数指定设备类型
template <typename T, typename Device = base_device::DEVICE_CPU>
class Operator {
    Device* ctx = {};  // 设备上下文
};

// 实例化不同设备版本
template class Operator<std::complex<double>, base_device::DEVICE_CPU>;
template class Operator<std::complex<double>, base_device::DEVICE_GPU>;
```

### 设备类型

```cpp
namespace base_device {
    using DEVICE_CPU = DeviceCPU;
    using DEVICE_GPU = DeviceGPU;

    enum AbacusDevice_t {
        CpuDevice,
        GpuDevice
    };

    template <typename Device>
    AbacusDevice_t get_device_type(Device* ctx);
}
```

---

## 内存操作抽象

### 操作类型定义

```cpp
// 内存操作符
template <typename T, typename Device>
struct set_memory_op {
    void operator()(Device* dev, T* ptr, const T value, const size_t size);
};

template <typename T, typename Device>
struct resize_memory_op {
    void operator()(Device* dev, T*& ptr, const size_t size, const std::string name = "");
};

template <typename T, typename Device>
struct delete_memory_op {
    void operator()(Device* dev, T*& ptr);
};

template <typename T, typename Device_out, typename Device_in>
struct synchronize_memory_op {
    void operator()(Device_out* dev_out, Device_in* dev_in,
                    T* dst, const T* src, const size_t size);
};
```

### 使用示例

```cpp
// 在 Operator 类中
using setmem_complex_op = base_device::memory::set_memory_op<T, Device>;
using resmem_complex_op = base_device::memory::resize_memory_op<T, Device>;
using delmem_complex_op = base_device::memory::delete_memory_op<T, Device>;
using syncmem_op = base_device::memory::synchronize_memory_op<T, Device, Device>;

// 分配内存
resmem_complex_op()(ctx, buffer, size, "Operator::buffer");

// 设置内存
setmem_complex_op()(ctx, buffer, 0, size);

// 同步内存（CPU → GPU）
syncmem_op()(gpu_ctx, cpu_ctx, gpu_buffer, cpu_buffer, size);

// 释放内存
delmem_complex_op()(ctx, buffer);
```

---

## BLAS 操作抽象

### gemv_op 和 gemm_op

```cpp
namespace hsolver {
    // 矩阵-向量乘法: y = α*A*x + β*y
    template <typename T, typename Device>
    struct gemv_op {
        void operator()(Device* dev,
                        const char& trans,
                        const int& m, const int& n,
                        const T* alpha,
                        const T* A, const int& lda,
                        const T* x, const int& incx,
                        const T* beta,
                        T* y, const int& incy);
    };

    // 矩阵-矩阵乘法: C = α*A*B + β*C
    template <typename T, typename Device>
    struct gemm_op {
        void operator()(Device* dev,
                        const char& transa, const char& transb,
                        const int& m, const int& n, const int& k,
                        const T* alpha,
                        const T* A, const int& lda,
                        const T* B, const int& ldb,
                        const T* beta,
                        T* C, const int& ldc);
    };
}
```

### CPU 实现

```cpp
// 调用 BLAS 库
// gemv_op.cpp
template <>
void gemv_op<std::complex<double>, DEVICE_CPU>::operator()(...) {
    zgemv_(&trans, &m, &n, alpha, A, &lda, x, &incx, beta, y, &incy);
}
```

### GPU 实现

```cpp
// gemm_op.cu
template <>
void gemm_op<std::complex<double>, DEVICE_GPU>::operator()(...) {
    // 调用 cuBLAS
    cublasZgemm(handle, transa, transb, m, n, k, alpha, A, lda, B, ldb, beta, C, ldc);
}
```

---

## Kernel 文件结构

### 目录结构

```
kernels/
├── ekinetic_op.h          # 动能算子接口
├── ekinetic_op.cpp        # CPU 实现
├── veff_op.h              # 有效势算子接口
├── veff_op.cpp            # CPU 实现
├── nonlocal_op.h          # 非局域势算子接口
├── nonlocal_op.cpp        # CPU 实现
├── meta_op.h              # meta-GGA 算子接口
├── meta_op.cpp            # CPU 实现
├── vnl_op.h               # VNL 相关计算
├── vnl_op.cpp             # CPU 实现
├── force_op.h             # 力计算
├── stress_op.h            # 应力计算
├── cuda/                  # CUDA 实现
│   ├── ekinetic_op.cu
│   ├── veff_op.cu
│   ├── nonlocal_op.cu
│   ├── meta_op.cu
│   ├── vnl_op.cu
│   ├── vnl_tools_cu.hpp
│   ├── force_op.cu
│   └── stress_op.cu
└── rocm/                  # ROCm 实现
    └── ...
```

---

## GPU Kernel 设计模式

### Operator Functor 模式

```cpp
// kernels/ekinetic_op.h
template <typename FPTYPE, typename Device>
struct ekinetic_pw_op {
    void operator()(
        const Device* dev,
        const int& nband,
        const int& npw,
        const int& max_npw,
        const bool& is_first_node,
        const FPTYPE& tpiba2,
        const FPTYPE* gk2_ik,
        std::complex<FPTYPE>* tmhpsi,
        const std::complex<FPTYPE>* tmpsi_in);
};

// CPU 特化
template <typename FPTYPE>
struct ekinetic_pw_op<FPTYPE, base_device::DEVICE_CPU> { ... };

// GPU 特化
#if __CUDA || __ROCM
template <typename FPTYPE>
struct ekinetic_pw_op<FPTYPE, base_device::DEVICE_GPU> { ... };
#endif
```

### CUDA Kernel 示例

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
    const int block_idx = blockIdx.x;
    const int thread_idx = threadIdx.x;
    const int start_idx = block_idx * max_npw;

    if (is_first_node) {
        for (int ii = thread_idx; ii < npw; ii += blockDim.x) {
            hpsi[start_idx + ii] = gk2[ii] * tpiba2 * psi[start_idx + ii];
        }
        for (int ii = npw + thread_idx; ii < max_npw; ii += blockDim.x) {
            hpsi[start_idx + ii] = 0.0;
        }
    }
    else {
        for (int ii = thread_idx; ii < npw; ii += blockDim.x) {
            hpsi[start_idx + ii] += gk2[ii] * tpiba2 * psi[start_idx + ii];
        }
    }
}

template <typename FPTYPE>
void ekinetic_pw_op<FPTYPE, DEVICE_GPU>::operator()(...) {
    ekinetic_pw<FPTYPE><<<nband, THREADS_PER_BLOCK>>>(
        npw, max_npw, is_first_node, tpiba2, gk2_ik, tmhpsi, tmpsi_in);
}
```

---

## 性能优化策略

### 1. 内存合并

```cuda
// 好的访问模式（连续）
for (int ii = thread_idx; ii < npw; ii += blockDim.x) {
    hpsi[start_idx + ii] = ...;  // 连续访问
}

// 避免跨步访问
// 避免: hpsi[thread_idx * stride]
```

### 2. 线程块配置

```cpp
#define THREADS_PER_BLOCK 256  // 常用配置

// 原则：
// - 256 或 512 线程/块
// - 块数 = 数据并行度
// - 避免资源限制（寄存器、共享内存）
```

### 3. 数据预取

```cpp
// 对于频繁访问的数据，考虑使用共享内存
__shared__ FPTYPE shared_gk2[BLOCK_SIZE];
shared_gk2[thread_idx] = gk2[thread_idx];
__syncthreads();
```

### 4. 流水线

```cpp
// 使用 CUDA Streams 实现并行
cudaStream_t stream1, stream2;
cudaStreamCreate(&stream1);
cudaStreamCreate(&stream2);

kernel1<<<grid, block, 0, stream1>>>(...);
kernel2<<<grid, block, 0, stream2>>>(...);
```

---

## 编译配置

### CMake 条件编译

```cmake
# CMakeLists.txt
if (__CUDA)
    enable_language(CUDA)
    add_subdirectory(kernels/cuda)
    add_definitions(-D__CUDA)
endif()

if (__ROCM)
    enable_language(HIP)
    add_subdirectory(kernels/rocm)
    add_definitions(-D__ROCM)
endif()
```

### 模板实例化

```cpp
// 每个算子文件末尾
// CPU 版本
template class Ekinetic<OperatorPW<std::complex<float>, DEVICE_CPU>>;
template class Ekinetic<OperatorPW<std::complex<double>, DEVICE_CPU>>;

#if ((defined __CUDA) || (defined __ROCM))
// GPU 版本
template class Ekinetic<OperatorPW<std::complex<float>, DEVICE_GPU>>;
template class Ekinetic<OperatorPW<std::complex<double>, DEVICE_GPU>>;
#endif
```

---

## 调试工具

### CUDA 错误检查

```cpp
#define CUDA_CHECK(call) \
    do { \
        cudaError_t err = call; \
        if (err != cudaSuccess) { \
            printf("CUDA error at %s:%d: %s\n", __FILE__, __LINE__, \
                   cudaGetErrorString(err)); \
            exit(1); \
        } \
    } while(0)
```

### 性能分析

```bash
# nvprof
nvprof --print-gpu-trace abacus

# Nsight Compute
ncu --set full abacus

# Nsight Systems
nsys profile abacus
```

---

## 相关文档

- [[abacus-pw-hamiltonian-architecture|PW 哈密顿量架构概述]]
- [[abacus-pw-operator-ekinetic|Ekinetic 算子详解]]
- [[abacus-pw-operator-veff|Veff 算子详解]]
- [[abacus-pw-operator-nonlocal|Nonlocal 算子详解]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 架构分析

---


*Created: 2026-04-08*
*Issue: PW Heterogeneous Computing Framework*