# ABACUS 代码级深度优化建议

> 面向开发者的性能优化指南

---

## 一、热点函数分析

### 性能分析工具

```bash
# 使用 gprof
gprof abacus gmon.out > analysis.txt

# 使用 perf
perf record -g ./abacus
perf report

# 使用 Intel VTune
vtune -collect hotspots ./abacus
```

### 已识别热点

| 热点函数 | 占比 | 优化优先级 |
|---------|------|-----------|
| `Gint::gint_kernel_vlocal` | ~25% | P0 |
| `Gint::gint_kernel_rho` | ~20% | P0 |
| `folding_HR` | ~15% | P0 |
| `DiagoElpa::diag` | ~15% | P1 |
| `TwoCenterIntegrator::calculate` | ~10% | P1 |
| `HContainer::allocate` | ~5% | P2 |

---

## 二、内存访问优化

### 2.1 HContainer 内存布局

**当前实现**（`hcontainer.cpp:allocate`）:

```cpp
// 连续内存池，按 AtomPair 顺序分配
T* wrapper_pointer = new T[nnr];
for (auto& ap : atom_pairs) {
    ap.allocate(ptr, false);
    ptr += ap.get_R_size() * ap.get_size();
}
```

**问题**:
- 遍历时可能跨多个 AtomPair，缓存不友好
- fix_R 操作需要额外查找

**优化建议**:

```cpp
// 方案 1: 按 R 索引重排
// 将所有 AtomPair 的同一 R 放在一起
// 便于 fix_R 后的遍历

// 方案 2: SOA vs AOS
// 当前: AOS (row, col, R 都在一起)
// 考虑: SOA (按 R 分离存储)

// 方案 3: 分块存储
// 按 (I, J) block 存储，每个 block 内按 R 索引
```

### 2.2 Gint 网格数据访问

**当前实现**（`gint_vl_cpu_interface.cpp`）:

```cpp
#pragma omp parallel for schedule(dynamic)
for (int grid_index = 0; grid_index < nbxx; grid_index++) {
    // 动态调度
    cal_psir_ylm(...);
    cal_meshball_vlocal(...);
}
```

**问题**:
- 动态调度开销
- 每个 grid_index 的负载不均

**优化建议**:

```cpp
// 方案 1: 静态调度 + 负载均衡预分析
// 分析每个 grid 的原子数，按负载分组
std::vector<std::pair<int, int>> groups = analyze_load_balance(nbxx);
#pragma omp parallel for schedule(static)
for (int g = 0; g < groups.size(); g++) {
    for (int grid = groups[g].first; grid < groups[g].second; grid++) {
        // ...
    }
}

// 方案 2: 缓存原子位置和轨道数据
// 避免 get_block_info 重复计算
thread_local std::vector<int> block_iw_cache;
thread_local std::vector<int> block_index_cache;
```

### 2.3 Folding HR 内存访问

**当前实现**（`func_folding.cpp`）:

```cpp
for (int i = 0; i < hR.size_atom_pairs(); ++i) {
    AtomPair<TR>& tmp = hR.get_atom_pair(i);
    std::vector<std::complex<double>> hk_mat_tmp(row_size * col_size, 0);
    
    for (int ir = 0; ir < tmp.get_R_size(); ++ir) {
        // 每次都计算 kphase
        const double arg = (kvec_d_in * dR) * TWO_PI;
        sincos(arg, &sinp, &cosp);
        std::complex<double> kphase(cosp, sinp);
        
        for (int i = 0; i < row_size * col_size; ++i) {
            hk_mat_tmp[i] += kphase * hr_mat[i];
        }
    }
}
```

**问题**:
- 临时向量分配开销
- sincos 重复计算
- 非向量化友好

**优化建议**:

```cpp
// 方案 1: 预计算 kphase 表
std::vector<std::complex<double>> kphase_table(max_R);
for (int ir = 0; ir < max_R; ir++) {
    kphase_table[ir] = exp(i * kvec_d * R[ir]);
}

// 方案 2: 使用 BLAS 而非手动循环
// zaxpy: y = a * x + y
for (int ir = 0; ir < tmp.get_R_size(); ++ir) {
    cblas_zaxpy(n, &kphase, hr_mat, 1, hk_mat_tmp, 1);
}

// 方案 3: 避免 hk_mat_tmp 临时变量
// 直接写入 hk，使用原子操作或分块
```

---

## 三、并行优化

### 3.1 OpenMP 优化

**当前问题**（多处代码）:

```cpp
#pragma omp parallel
{
    std::vector<int> block_iw(max_size, 0);  // 每次分配
    // ...
    #pragma omp for schedule(dynamic)
    for (...) { }
}
```

**优化建议**:

```cpp
// 方案 1: 预分配线程私有存储
#pragma omp parallel
{
    // 线程私有，避免重复分配
    static thread_local std::vector<int> block_iw;
    if (block_iw.size() < max_size) block_iw.resize(max_size);
    
    #pragma omp for schedule(dynamic)
    for (...) { }
}

// 方案 2: 使用 reduction 而非 critical
// 当前:
#pragma omp critical
{
    BlasConnector::axpy(...);
}

// 优化: 线程本地结果 + reduction
std::vector<double> local_result(nnrg * nthreads);
#pragma omp parallel
{
    int tid = omp_get_thread_num();
    double* my_result = local_result.data() + tid * nnrg;
    #pragma omp for
    for (...) {
        // 累加到 my_result
    }
}
// 最后归约
for (int t = 1; t < nthreads; t++) {
    for (int i = 0; i < nnrg; i++) {
        local_result[i] += local_result[t * nnrg + i];
    }
}
```

### 3.2 MPI 通信优化

**当前问题**（`folding_HR` 等）:

```cpp
// 每个 k 点独立计算，最后 allreduce
```

**优化建议**:

```cpp
// 方案 1: 批量通信
// 将多个 k 点的结果打包，一次性通信

// 方案 2: 非阻塞通信
MPI_Request request;
MPI_Iallreduce(..., &request);
// 做其他计算
MPI_Wait(&request, MPI_STATUS_IGNORE);

// 方案 3: 减少 MPI 调用次数
// 使用派生数据类型打包数据
```

### 3.3 GPU Offload

**当前实现**（`gint.cpp`）:

```cpp
if (device == "gpu" && ...) {
    gpu_vlocal_interface(inout);
} else {
    gint_kernel_vlocal(inout);
}
```

**优化建议**:

```cpp
// 方案 1: Unified Memory (CUDA Managed Memory)
// 避免 CPU-GPU 数据拷贝
cudaMallocManaged(&data, size);

// 方案 2: 异步执行 + CUDA Stream
cudaStream_t streams[n_streams];
for (int s = 0; s < n_streams; s++) {
    cudaStreamCreate(&streams[s]);
}

// 方案 3: Kernel Fusion
// 将多个小 kernel 合并
__global__ void fused_gint_kernel(...) {
    // cal_psir_ylm + cal_meshball 合并
}
```

---

## 四、算法优化

### 4.1 对角化算法选择

**当前选择逻辑**:

| 求解器 | 算法 | 复杂度 |
|--------|------|--------|
| genelpa | 直接法 | O(n³) |
| pexsi | 迭代法 | O(n log n) |

**优化建议**:

```cpp
// 方案 1: 自适应选择
// 根据矩阵稀疏度和大小选择算法
if (sparsity > 0.1 && n < 1000) {
    use_elpa();
} else if (sparsity < 0.01) {
    use_pexsi();
} else {
    use_iterative_with_preconditioner();
}

// 方案 2: 迭代法 + 预条件
// 对于大稀疏矩阵
// 使用 Davidson 或 LOBPCG
class Preconditioner {
    void apply(double* x) {
        // 对角预条件
        // 或不完全 Cholesky
    }
};
```

### 4.2 双中心积分优化

**当前实现**（`two_center_integrator.cpp`）:

```cpp
// Gaunt 系数查表 + 径向积分查表
double G = RealGauntTable::instance()(l1, l2, l, m1, m2, m);
table_.lookup(..., R, &S_by_Rl, &dS_by_Rl);
```

**优化建议**:

```cpp
// 方案 1: 缓存 Gaunt 系数
// 避免重复查表
thread_local static std::map<Key, double> gaunt_cache;

// 方案 2: 向量化计算
// 一次计算多个 R 点
void calculate_batch(double* R, int nR, double* results) {
    #pragma omp simd
    for (int i = 0; i < nR; i++) {
        results[i] = interpolate(table, R[i]);
    }
}

// 方案 3: 预计算完整的二体积分矩阵
// 对于固定结构，预计算所有 <ij|R> 积分
```

### 4.3 网格积分优化

**当前复杂度**: O(N_atom × N_grid × n_orb²)

**优化建议**:

```cpp
// 方案 1: 空间分解
// 将网格分为小格，每个格独立处理
// 便于并行和缓存

// 方案 2: 截断优化
// 只计算 d < orb_cutoff 的原子-格点对
// 使用 KD-tree 或 cell list 加速查找

// 方案 3: 多极展开
// 对于远距离原子，使用多极展开近似
if (distance > 2 * orb_cutoff) {
    use_multipole_expansion();
} else {
    use_exact_integration();
}
```

---

## 五、数值优化

### 5.1 精度控制

**当前问题**: 所有计算使用 double，可能过度精度

**优化建议**:

```cpp
// 方案 1: 混合精度
// 某些操作使用 float
template<typename T>
void compute(...) {
    if constexpr (std::is_same_v<T, double>) {
        // 高精度路径
    } else {
        // float 路径，更快
    }
}

// 方案 2: 迭代精度递增
// 前几次 SCF 使用低精度
if (drho > 1e-3) {
    use_single_precision();
} else if (drho > 1e-5) {
    use_double_precision();
} else {
    use_extended_precision();
}
```

### 5.2 数值稳定性

**当前问题**: folding_HR 中相位累积误差

**优化建议**:

```cpp
// 方案 1: Kahan 求和
std::complex<double> sum = 0, c = 0;
for (int ir = 0; ir < nR; ir++) {
    std::complex<double> y = kphase * hr_mat[ir] - c;
    std::complex<double> t = sum + y;
    c = (t - sum) - y;
    sum = t;
}

// 方案 2: 归一化检查
// 定期检查并重新归一化
```

---

## 六、I/O 优化

### 6.1 文件读写

**当前问题**: 多次小文件读写

**优化建议**:

```cpp
// 方案 1: 批量写入
// 收集所有输出，一次性写入
std::vector<std::string> outputs;
outputs.push_back("...");
// ...
std::ofstream ofs("output.txt");
for (const auto& line : outputs) {
    ofs << line << "\n";
}

// 方案 2: 异步 I/O
// 使用独立线程处理 I/O
std::thread io_thread([&]() {
    write_results();
});

// 方案 3: 内存映射文件
// 对于大文件
int fd = open("large_file.bin", O_RDWR);
void* data = mmap(NULL, size, PROT_READ|PROT_WRITE, MAP_SHARED, fd, 0);
```

### 6.2 二进制格式

**优化建议**:

```cpp
// 使用 HDF5 或自定义二进制格式
// 而非文本格式

// HDF5 示例
H5::H5File file("output.h5", H5F_ACC_TRUNC);
H5::DataSet dataset = file.createDataSet("density", ...);
dataset.write(density_data, ...);

// 自定义二进制
struct Header {
    char magic[4];
    int version;
    int ngrid[3];
    // ...
};
```

---

## 七、编译优化

### 7.1 编译器标志

```cmake
# CMakeLists.txt 推荐
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -march=native -ffast-math")
set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} -funroll-loops")
set(CMAKE_CXX_FLAGS_RELEASE "${CMAKE_CXX_FLAGS_RELEASE} -fopenmp")

# 链接时优化 (LTO)
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION TRUE)

# Profile-guided optimization (PGO)
# 第一步：编译 + 运行 profile
set(CMAKE_CXX_FLAGS "-fprofile-generate")
# 第二步：重新编译
set(CMAKE_CXX_FLAGS "-fprofile-use")
```

### 7.2 SIMD 向量化

```cpp
// 显式向量化提示
#pragma omp simd
for (int i = 0; i < n; i++) {
    y[i] = a * x[i] + y[i];
}

// 使用 intrinsics
#include <immintrin.h>
__m256d a_vec = _mm256_set1_pd(a);
for (int i = 0; i < n; i += 4) {
    __m256d x_vec = _mm256_load_pd(x + i);
    __m256d y_vec = _mm256_load_pd(y + i);
    y_vec = _mm256_fmadd_pd(a_vec, x_vec, y_vec);
    _mm256_store_pd(y + i, y_vec);
}
```

---

## 八、内存优化

### 8.1 内存池

**当前问题**: 频繁 new/delete

**优化建议**:

```cpp
// 实现内存池
template<typename T>
class MemoryPool {
    std::vector<std::vector<T>> pools_;
    int current_pool_ = 0;
    int current_index_ = 0;
    
public:
    T* allocate(int n) {
        if (current_index_ + n > pools_[current_pool_].size()) {
            pools_.emplace_back(std::max(n, 1024 * 1024));
            current_pool_++;
            current_index_ = 0;
        }
        T* ptr = pools_[current_pool_].data() + current_index_;
        current_index_ += n;
        return ptr;
    }
    
    void reset() {
        current_pool_ = 0;
        current_index_ = 0;
    }
};
```

### 8.2 对齐分配

```cpp
// 缓存行对齐
alignas(64) double data[1024];

// 或使用 aligned_alloc
void* ptr = aligned_alloc(64, size);
```

---

## 九、调试优化

### 9.1 性能计数器

```cpp
// 添加性能计时
#define PERF_START(name) auto _t_##name = std::chrono::high_resolution_clock::now()
#define PERF_END(name) do { \
    auto _end = std::chrono::high_resolution_clock::now(); \
    auto _dur = std::chrono::duration_cast<std::chrono::microseconds>(_end - _t_##name).count(); \
    perf_stats[#name] += _dur; \
} while(0)

// 使用
PERF_START(folding);
folding_HR(...);
PERF_END(folding);
```

### 9.2 内存分析

```cpp
// 内存跟踪
class MemoryTracker {
    std::map<std::string, size_t> allocations_;
public:
    void track(const std::string& name, size_t size) {
        allocations_[name] += size;
    }
    void report() {
        for (const auto& [name, size] : allocations_) {
            std::cout << name << ": " << size / 1024.0 / 1024.0 << " MB\n";
        }
    }
};
```

---

## 十、优化实施路线图

### Phase 1: 低风险高收益

| 优化项 | 预期收益 | 风险 | 周期 |
|--------|---------|------|------|
| 编译器标志优化 | 10-20% | 低 | 1 天 |
| OpenMP 调度优化 | 5-10% | 低 | 2 天 |
| 内存池实现 | 5-15% | 低 | 3 天 |

### Phase 2: 中等风险高收益

| 优化项 | 预期收益 | 风险 | 周期 |
|--------|---------|------|------|
| folding_HR 向量化 | 20-30% | 中 | 1 周 |
| Gint 算法优化 | 15-25% | 中 | 2 周 |
| GPU offload 扩展 | 30-50% | 中 | 3 周 |

### Phase 3: 高风险高收益

| 优化项 | 预期收益 | 风险 | 周期 |
|--------|---------|------|------|
| 混合精度计算 | 30-50% | 高 | 1 月 |
| 自适应算法选择 | 20-40% | 高 | 1 月 |
| 完全重构热点函数 | 50-100% | 高 | 2-3 月 |

---

## 来源

> **置信度**: GUIDE
> **分类**: 最佳实践

---


*Created: 2026-04-07*
*Audience: Code developers*
*Focus: Performance optimization at code level*