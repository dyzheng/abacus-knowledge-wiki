# GPU 异构调试指南

> CUDA/ROCm 调试与性能分析

---

## 一、GPU 错误类型

### 1.1 常见 GPU 错误

| 错误类型 | 错误代码 | 原因 |
|---------|---------|------|
| **内存越界** | cudaErrorInvalidAddressSpace | 访问非法内存地址 |
| **未初始化内存** | 结果异常 | 未初始化设备内存 |
| **同步错误** | cudaErrorIllegalAddress | 核函数内越界 |
| **资源不足** | cudaErrorMemoryAllocation | 显存不够 |
| **启动失败** | cudaErrorLaunchFailure | 核函数参数错误 |

### 1.2 CUDA 错误检查宏

```cpp
// 基本错误检查
#define CUDA_CHECK(call) \
    do { \
        cudaError_t err = call; \
        if (err != cudaSuccess) { \
            fprintf(stderr, "CUDA Error at %s:%d: %s\n", \
                    __FILE__, __LINE__, cudaGetErrorString(err)); \
            exit(EXIT_FAILURE); \
        } \
    } while(0)

// 核函数错误检查
#define CUDA_KERNEL_CHECK() \
    do { \
        cudaError_t err = cudaGetLastError(); \
        if (err != cudaSuccess) { \
            fprintf(stderr, "CUDA Kernel Error at %s:%d: %s\n", \
                    __FILE__, __LINE__, cudaGetErrorString(err)); \
            exit(EXIT_FAILURE); \
        } \
        cudaDeviceSynchronize(); \
    } while(0)

// 使用示例
CUDA_CHECK(cudaMalloc(&d_ptr, size));
my_kernel<<<grid, block>>>(args);
CUDA_KERNEL_CHECK();
```

---

## 二、CUDA-MEMCHECK

### 2.1 基本使用

```bash
# 检查内存错误
cuda-memcheck ./abacus

# 详细输出
cuda-memcheck --tool memcheck ./abacus

# 检查竞态条件
cuda-memcheck --tool racecheck ./abacus

# 检查未初始化内存
cuda-memcheck --tool initcheck ./abacus

# 检查同步错误
cuda-memcheck --tool synccheck ./abacus
```

### 2.2 输出解读

```
========= CUDA-MEMCHECK
========= Invalid __global__ write of size 8
=========     at 0x00000428 in kernel_gint
=========     by thread (15,0,0) in block (2,0,0)
=========     Address 0x7f8a2c000000 is out of bounds
=========     Saved host backtrace up to kernel entry point
=========     Frame 0: kernel_gint
=========     Frame 1: launch_gint
```

**关键信息**:
- 错误类型: Invalid write（非法写入）
- 位置: kernel_gint 核函数
- 线程: (15,0,0) in block (2,0,0)
- 地址: 0x7f8a2c000000 out of bounds（越界）

### 2.3 常见错误示例

```cpp
// 错误 1: 数组越界
__global__ void kernel(double* arr, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    arr[i] = 0.0;  // 没有检查 i < n
}

// 修复:
__global__ void kernel(double* arr, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) {
        arr[i] = 0.0;
    }
}

// 错误 2: 共享内存越界
__global__ void kernel() {
    __shared__ double s[256];
    s[threadIdx.x + 1] = s[threadIdx.x];  // 最后一个线程越界
}

// 修复:
__global__ void kernel() {
    __shared__ double s[257];  // 多分配一个元素
    s[threadIdx.x + 1] = s[threadIdx.x];
}
```

---

## 三、cuda-gdb 调试

### 3.1 启动调试

```bash
# 启动 cuda-gdb
cuda-gdb ./abacus

# 设置断点
(cuda-gdb) break kernel_gint
(cuda-gdb) run

# 查看当前 GPU
(cuda-gdb) info cuda devices

# 查看当前线程块
(cuda-gdb) info cuda blocks

# 查看当前线程
(cuda-gdb) info cuda threads
```

### 3.2 GPU 变量检查

```bash
# 查看设备变量
(cuda-gdb) print *d_ptr@100

# 查看共享内存
(cuda-gdb) print s[0]@256

# 查看寄存器
(cuda-gdb) info registers

# 单步执行
(cuda-gdb) step
```

### 3.3 条件断点

```bash
# 在特定线程设置断点
(cuda-gdb) break kernel_gint if threadIdx.x == 15 && blockIdx.x == 2

# 检查特定条件
(cuda-gdb) condition 1 i >= n
```

---

## 四、Nsight 工具

### 4.1 Nsight Compute (ncu)

```bash
# 性能分析
ncu ./abacus

# 详细分析
ncu --set full -o report ./abacus

# 分析特定核函数
ncu -k kernel_gint ./abacus

# 查看结果
ncu-ui report.ncu-rep
```

**关键指标**:

| 指标 | 说明 | 优化方向 |
|------|------|---------|
| **Occupancy** | 占用率 | 调整 block/thread 配置 |
| **Memory Throughput** | 内存吞吐 | 合并访问 |
| **Warp Execution Efficiency** | warp 效率 | 减少分支 |
| **Shared Memory** | 共享内存使用 | 避免冲突 |

### 4.2 Nsight Systems (nsys)

```bash
# 时间线分析
nsys profile -o report ./abacus

# 查看结果
nsys-ui report.nsys-rep

# 关注指标:
# - 核函数执行时间
# - 内存传输时间
# - CPU-GPU 重叠
```

---

## 五、ABACUS GPU 调试

### 5.1 GPU 代码位置

| 模块 | 文件 | 功能 |
|------|------|------|
| **Gint** | gint_gpu_interface.cpp | 网格积分 GPU |
| **Gint** | gint_rho_gpu.cu | 电荷密度计算 |
| **Gint** | gint_vl_gpu.cu | 势矩阵元 |
| **Gint** | gint_force_gpu.cu | 力计算 |

### 5.2 GPU 调试策略

**分步验证**:

```cpp
// 1. CPU 实现验证
void compute_cpu(double* h_in, double* h_out, int n);
void compute_gpu(double* d_in, double* d_out, int n);

// 对比结果
void verify_gpu_result() {
    // CPU 计算
    compute_cpu(h_in, h_out_cpu, n);
    
    // GPU 计算
    cudaMemcpy(d_in, h_in, size, cudaMemcpyHostToDevice);
    compute_gpu<<<grid, block>>>(d_in, d_out, n);
    cudaMemcpy(h_out_gpu, d_out, size, cudaMemcpyDeviceToHost);
    
    // 对比
    for (int i = 0; i < n; i++) {
        double diff = fabs(h_out_cpu[i] - h_out_gpu[i]);
        if (diff > 1e-10) {
            printf("Mismatch at %d: CPU=%f, GPU=%f, diff=%e\n",
                   i, h_out_cpu[i], h_out_gpu[i], diff);
        }
    }
}
```

**内存检查**:

```cpp
// GPU 内存状态检查
void check_gpu_memory() {
    size_t free, total;
    cudaMemGetInfo(&free, &total);
    printf("GPU Memory: Free=%zu MB, Total=%zu MB, Used=%zu MB\n",
           free/1024/1024, total/1024/1024, (total-free)/1024/1024);
}
```

### 5.3 常见 GPU 问题

| 问题 | 症状 | 解决方案 |
|------|------|---------|
| **结果不正确** | GPU != CPU | 逐段对比 |
| **性能不佳** | 慢于 CPU | 优化核函数 |
| **显存不足** | CUDA OOM | 减少数据量 |
| **随机错误** | 偶尔崩溃 | 检查未初始化内存 |

---

## 六、ROCm 调试

### 6.1 ROCm 工具

```bash
# ROCm 内存检查
rocmemcheck ./abacus

# ROCm 性能分析
rocprof ./abacus

# ROCm 调试器
rocgdb ./abacus
```

### 6.2 CUDA 到 ROCm 迁移

```cpp
// CUDA
cudaMalloc(&d_ptr, size);
cudaMemcpy(d_ptr, h_ptr, size, cudaMemcpyHostToDevice);
kernel<<<grid, block>>>(d_ptr);
cudaDeviceSynchronize();

// ROCm (hip)
hipMalloc(&d_ptr, size);
hipMemcpy(d_ptr, h_ptr, size, hipMemcpyHostToDevice);
hipLaunchKernelGGL(kernel, grid, block, 0, 0, d_ptr);
hipDeviceSynchronize();
```

---

## 七、调试清单

### 7.1 GPU 调试步骤

```
□ 编译时启用调试信息 (-G)
□ 使用 CUDA_CHECK 宏检查所有 CUDA 调用
□ 用 cuda-memcheck 检查内存错误
□ 用 cuda-gdb 定位段错误
□ 对比 CPU 和 GPU 结果
□ 用 Nsight 分析性能瓶颈
```

### 7.2 常用调试命令

```bash
# 编译调试版本
cmake -B build -DUSE_CUDA=ON -DCMAKE_BUILD_TYPE=Debug

# 内存检查
cuda-memcheck ./abacus

# 调试
cuda-gdb ./abacus

# 性能分析
ncu ./abacus
nsys profile ./abacus
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 调试指南

---


*Created: 2026-04-07*
*Purpose: GPU debugging guide for developers*