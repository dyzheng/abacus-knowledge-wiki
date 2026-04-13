# DFPT 工程实现概述

> 数据结构、并行计算、I/O 处理

---

## 一、数据结构设计

### 1.1 核心数据

| 数据 | 类型 | 大小 |
|------|------|------|
| 波函数 | complex* | $N_{band} \times N_{pw} \times N_k$ |
| 响应波函数 | complex* | $N_{band} \times N_{pw} \times N_k \times N_{pert}$ |
| 动力学矩阵 | complex** | $3N_{at} \times 3N_{at} \times N_q$ |
| 响应密度 | complex* | $N_{fft}$ |

### 1.2 内存估算

**典型大小**（100原子，1000平面波）：

| 数据 | 内存 |
|------|------|
| 波函数 | ~160 MB |
| 响应波函数 | ~480 MB（3个微扰）|
| 动力学矩阵 | ~0.3 MB |

### 1.3 数据组织

```cpp
// 主数据结构
struct DFPTData {
    // 波函数
    Psi<double> psi;        // 基态
    
    // 响应波函数
    std::vector<Psi<double>> dpsi;  // 每个微扰
    
    // 响应电荷密度
    Charge response_rho;
    
    // 动力学矩阵
    ModuleBase::ComplexMatrix dynmat;
    
    // Born电荷和介电
    double*** Zstar;
    double** epsilon;
};
```

---

## 二、并行计算

### 2.1 并行层级

| 层级 | 方法 | 说明 |
|------|------|------|
| q 点并行 | MPI | 每个 q 点独立 |
| k 点并行 | MPI | k 点求和 |
| 平面波并行 | MPI/OpenMP | FFT 分布 |
| GPU 加速 | CUDA/OpenCL | FFT 和矩阵操作 |

### 2.2 q 点并行

**最外层并行**：最易实现

```cpp
// MPI 分配
int rank = MPI::rank();
int size = MPI::size();

// 分配 q 点
for (int iq = rank; iq < nq; iq += size) {
    compute_phonon_at_q(iq);
}

// 收集结果
MPI::gather(dynmat_all);
```

### 2.3 k 点并行

**内层并行**：需要通信

```cpp
// k 点分布
for (int ik_local = 0; ik_local < nk_local; ik_local++) {
    int ik = ik_local * size + rank;
    compute_response_at_k(ik);
}

// k 点求和需要通信
MPI::reduce_sum(response_rho);
```

### 2.4 GPU 加速

**关键操作**：

| 操作 | GPU 实现 |
|------|---------|
| FFT | cuFFT / hipFFT |
| 矩阵乘 | cuBLAS / hipBLAS |
| 线性求解 | cuSOLVER / hipSOLVER |

---

## 三、FFT 处理

### 3.1 FFT 网格

**基态 FFT**：$N_{fft} = N_{pw} \times 4$（典型）

**响应 FFT**：与基态相同或更高

### 3.2 分布式 FFT

**方法**：
- 平面波分布
- 实空间分布
- 混合分布

```cpp
// 平面波分布 FFT
void fft_pw_distributed(complex<double>* pw, double* real) {
    // 1. 本地 FFT
    fft_local(pw_local, real_local);
    
    // 2. 通信重组
    MPI::alltoall(real_local);
    
    // 3. 本地截取
    truncate(real);
}
```

### 3.3 FFT 优化

**技巧**：
- 预分配 FFT 缓存
- 使用 inplace FFT
- 批量 FFT

---

## 四、I/O 处理

### 4.1 输入文件

| 文件 | 内容 |
|------|------|
| INPUT | DFPT 参数 |
| STRU | 结构 |
| KPT | q 点 |
| 赝势 | UPF 格式 |

### 4.2 输出文件

| 文件 | 内容 |
|------|------|
| dynmat.out | 动力学矩阵 |
| Zstar.out | Born 有效电荷 |
| epsilon.out | 介电张量 |
| phonon.out | 频率和模式 |

### 4.3 大文件处理

**动力学矩阵**：$N_q \times 3N_{at} \times 3N_{at}$

**策略**：
- 每个 q 点单独文件
- HDF5 格式压缩
- 流式写入

```cpp
// HDF5 输出
void write_dynmat_hdf5(
    const ComplexMatrix& dynmat,
    const int iq,
    const hid_t file)
{
    // 数据集名
    char dataset_name[64];
    sprintf(dataset_name, "/dynmat/q_%d", iq);
    
    // 写入
    H5LTmake_dataset_complex_double(
        file, dataset_name, 
        2, dims, dynmat.c);
}
```

---

## 五、Checkpoint

### 5.1 中间结果保存

**需要保存**：
- 响应电荷密度
- 动力学矩阵（已计算 q 点）
- Born 有效电荷

### 5.2 断点续算

```cpp
// 检查已完成的 q 点
std::set<int> completed_q = load_checkpoint();

// 只计算未完成的
for (int iq = 0; iq < nq; iq++) {
    if (completed_q.count(iq) == 0) {
        compute_phonon_at_q(iq);
        save_checkpoint(iq);
    }
}
```

### 5.3 实现框架

```cpp
struct DFPTCheckpoint {
    std::string checkpoint_file;
    std::set<int> completed_q;
    
    void load();
    void save(int iq);
    void clear();
};
```

---

## 六、内存管理

### 6.1 内存池

```cpp
// 内存池管理
class MemoryPool {
    std::vector<void*> allocated;
    
    template<typename T>
    T* allocate(size_t n) {
        T* ptr = new T[n];
        allocated.push_back(ptr);
        return ptr;
    }
    
    void free_all() {
        for (auto ptr : allocated) {
            delete[] ptr;
        }
        allocated.clear();
    }
};
```

### 6.2 动态释放

**策略**：
- 用完立即释放
- 大数据单独管理
- 避免内存碎片

```cpp
// 响应计算后释放
void compute_response() {
    complex<double>* dpsi = allocate(...);
    
    // 计算
    solve_sternheimer(dpsi);
    
    // 立即释放
    free(dpsi);
}
```

---

## 七、错误处理

### 7.1 常见错误

| 错误 | 处理 |
|------|------|
| SCF 不收敛 | 调整参数 |
| Sternheimer 不收敛 | 调整阈值 |
| 内存不足 | 减少并行度 |
| 文件损坏 | Checkpoint |

### 7.2 错误码

```cpp
enum DFPTErrorCode {
    SUCCESS = 0,
    SCF_NOT_CONVERGED = 1,
    STERNHEIMER_NOT_CONVERGED = 2,
    MEMORY_ERROR = 3,
    FILE_ERROR = 4,
    INVALID_INPUT = 5
};
```

### 7.3 异常处理

```cpp
try {
    compute_dfpt();
} catch (SCFException& e) {
    std::cerr << "SCF error: " << e.what() << std::endl;
    // 调整参数重试
    adjust_scf_parameters();
    compute_dfpt();
}
```

---

## 八、性能优化

### 8.1 关键瓶颈

| 操作 | 时间占比 | 优化方法 |
|------|---------|---------|
| FFT | 30-40% | GPU 加速 |
| Sternheimer | 20-30% | 预条件优化 |
| 矩阵对角化 | 10-20% | 分布式对角化 |
| I/O | 5-10% | HDF5 |

### 8.2 优化建议

| 方法 | 效果 |
|------|------|
| GPU FFT | 5-10x |
| 批量 Sternheimer | 2x |
| 预计算表格 | 1.5x |
| HDF5 压缩 | 50% I/O |

---

## 九、代码组织

### 9.1 模块划分

```
module_dfpt/
├── dfpt_driver.cpp       # 主驱动
├── dfpt_data.cpp         # 数据结构
├── dfpt_input.cpp        # 输入处理
├── dfpt_output.cpp       # 输出处理
├── sternheimer.cpp       # Sternheimer求解
├── dynmat.cpp            # 动力学矩阵
├── born_charge.cpp       # Born电荷
├── dielectric.cpp        # 介电张量
├── parallel.cpp          # 并行处理
└── checkpoint.cpp        # 断点续算
```

### 9.2 类设计

```cpp
class DFPT {
    DFPTData data;
    DFPTInput input;
    DFPTOutput output;
    DFPTParallel parallel;
    
    void init();
    void run();
    void finalize();
};
```

---

## 十、测试框架

### 10.1 单元测试

```cpp
// Sternheimer 求解器测试
void test_sternheimer() {
    // 简单体系
    auto result = solve_sternheimer(simple_system);
    
    // 检查收敛
    assert(result.converged);
    
    // 检查精度
    assert(result.error < 1e-10);
}
```

### 10.2 集成测试

```cpp
// 完整流程测试
void test_full_dfpt() {
    // Si 晶胞
    auto phonon = compute_phonon(Si_cell);
    
    // 检查频率
    assert(abs(phonon.freq[0] - expected) < 0.1);
}
```

---

## 相关文档

- [[sternheimer-solver|Sternheimer方程求解]]
- [[dynamical-matrix|动力学矩阵]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 理论推导

---


*Created: 2026-04-08*
*Category: DFPT Engineering*
*Importance: ⭐⭐*