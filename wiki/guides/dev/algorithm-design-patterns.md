# ABACUS 算法设计模式

> 常见计算模式、优化策略与最佳实践

---

## 一、矩阵运算模式

### 1.1 稀疏矩阵存储

**模式**: 仅存储非零元素

```cpp
// 问题：LCAO 矩阵高度稀疏
// 密度 ~ 0.1%，全存储浪费内存

// 解决方案：HContainer 稀疏存储
class HContainer {
    // 只存储非零原子对
    vector<AtomPair<T>> atom_pairs_;  // 稀疏
    
    // 而非全矩阵
    // Matrix dense_matrix;  // 浪费
};
```

**适用场景**:
- LCAO 计算
- 大体系稀疏矩阵
- 截断距离有限的情况

### 1.2 矩阵分块

**模式**: 分块提高缓存命中率

```cpp
// 问题：大矩阵遍历缓存不友好
for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
        H[i*n + j] = ...;
    }
}

// 解决方案：分块遍历
const int BLOCK = 64;  // 缓存友好
for (int ii = 0; ii < n; ii += BLOCK) {
    for (int jj = 0; jj < n; jj += BLOCK) {
        for (int i = ii; i < min(ii+BLOCK, n); i++) {
            for (int j = jj; j < min(jj+BLOCK, n); j++) {
                H[i*n + j] = ...;
            }
        }
    }
}
```

**参数选择**:

| 缓存大小 | 推荐 BLOCK |
|---------|-----------|
| 32 KB | 32 |
| 256 KB | 64 |
| 1 MB | 128 |

### 1.3 矩阵压缩存储

**模式**: 利用对称性减少存储

```cpp
// Gamma-only: H(R) = H(-R)*
// 只存储一半 R 索引
void fix_gamma() {
    // 自动将 H(-R) 设为 H(R)*
}
```

---

## 二、并行模式

### 2.1 数据并行

**模式**: 数据分片，相同操作

```cpp
// OpenMP 并行
#pragma omp parallel for
for (int i = 0; i < n; i++) {
    result[i] = compute(data[i]);
}

// MPI 数据分片
int local_start = rank * n / size;
int local_end = (rank + 1) * n / size;
for (int i = local_start; i < local_end; i++) {
    // 本地计算
}
```

**适用场景**:
- 独立的 SCF 迭代
- 网格积分
- 矩阵元计算

### 2.2 任务并行

**模式**: 不同任务分配给不同进程

```cpp
// k 点并行
int my_nk = nks / size;
for (int ik = my_start; ik < my_start + my_nk; ik++) {
    // 计算这个 k 点
}
MPI_Allreduce(...);  // 汇总结果
```

**适用场景**:
- Multi-k 计算
- 能带计算
- DOS 计算

### 2.3 流水线并行

**模式**: 重叠计算和通信

```cpp
// 非阻塞通信
MPI_Request request;
MPI_Iallreduce(..., &request);

// 计算其他部分
compute_other();

// 等待通信完成
MPI_Wait(&request, MPI_STATUS_IGNORE);
```

**适用场景**:
- 大体系 MPI 通信
- 电荷密度同步
- 矩阵归约

---

## 三、内存管理模式

### 3.1 内存池模式

**模式**: 预分配，重复使用

```cpp
// 问题：频繁分配释放
for (int iter = 0; iter < 1000; iter++) {
    double* temp = new double[n];  // 慢
    compute(temp);
    delete[] temp;
}

// 解决方案：内存池
class MemoryPool {
    vector<double> pool_;
    int offset_ = 0;
    
public:
    double* allocate(int n) {
        if (offset_ + n > pool_.size()) {
            pool_.resize(offset_ + n);
        }
        double* ptr = pool_.data() + offset_;
        offset_ += n;
        return ptr;
    }
    
    void reset() { offset_ = 0; }
};

// 使用
MemoryPool pool;
for (int iter = 0; iter < 1000; iter++) {
    double* temp = pool.allocate(n);  // 快
    compute(temp);
    pool.reset();  // 重用
}
```

### 3.2 延迟分配

**模式**: 需要时才分配

```cpp
class HContainer {
    bool allocated_ = false;
    double* data_ = nullptr;
    
public:
    void allocate() {
        if (!allocated_) {
            data_ = new double[nnr_];
            allocated_ = true;
        }
    }
    
    double* data() {
        if (!allocated_) allocate();
        return data_;
    }
};
```

### 3.3 共享指针模式

**模式**: 自动内存管理

```cpp
class HamiltLCAO {
    // 使用智能指针
    std::unique_ptr<HContainer<double>> hR_;
    
public:
    HamiltLCAO() : hR_(std::make_unique<HContainer<double>>()) {}
    
    // 自动释放，无需手动 delete
};
```

---

## 四、数值算法模式

### 4.1 迭代收敛模式

**模式**: 加速收敛策略

```cpp
// 简单迭代（慢）
rho_new = compute(rho_old);

// Pulay 混合（快）
class PulayMixer {
    vector<vector<double>> history_;
    vector<double> errors_;
    
public:
    vector<double> mix(const vector<double>& rho_in, 
                       const vector<double>& rho_out) {
        // 存储 history
        history_.push_back(rho_out - rho_in);
        
        // 构建误差矩阵
        // 求解最优系数
        // 返回混合结果
    }
};
```

### 4.2 截断模式

**模式**: 截断误差控制

```cpp
// 距离截断
double cutoff = orb_cutoff[i_type] + orb_cutoff[j_type];
if (distance < cutoff) {
    compute_pair(i, j);  // 计算
} else {
    skip;  // 截断
}

// 能量截断
if (abs(energy) < threshold) {
    skip;  // 小贡献截断
}
```

### 4.3 插值模式

**模式**: 表格 + 插值加速

```cpp
// 问题：双中心积分耗时
double result = compute_integral(r);  // 慢

// 解决方案：预计算表格 + 插值
class InterpolationTable {
    vector<double> table_;
    double dr_;
    
public:
    void build() {
        for (int i = 0; i < n_points; i++) {
            double r = i * dr_;
            table_[i] = compute_integral(r);  // 预计算
        }
    }
    
    double interpolate(double r) {
        int i = r / dr_;
        double t = (r - i * dr_) / dr_;
        return table_[i] * (1 - t) + table_[i+1] * t;  // 线性插值
    }
};
```

---

## 五、GPU 加速模式

### 5.1 内核融合

**模式**: 减少核函数调用

```cpp
// 问题：多个小核函数
__global__ void kernel1(...) { ... }
__global__ void kernel2(...) { ... }
kernel1<<<...>>>();
kernel2<<<...>>>();  // 两次启动开销

// 解决方案：融合
__global__ void fused_kernel(...) {
    // 两个操作在一个核函数中
    operation1();
    operation2();
}
```

### 5.2 内存合并

**模式**: 合并内存访问

```cpp
// 问题：随机访问
int index = random_index[threadIdx.x];
data[index] = ...;  // 不合并

// 解决方案：连续访问
int index = blockIdx.x * blockDim.x + threadIdx.x;
data[index] = ...;  // 合并
```

### 5.3 共享内存缓存

**模式**: 利用片上缓存

```cpp
__global__ void kernel(double* global_data) {
    __shared__ double cache[BLOCK_SIZE];
    
    // 加载到共享内存
    cache[threadIdx.x] = global_data[threadIdx.x];
    __syncthreads();
    
    // 多次使用
    for (int i = 0; i < REUSE; i++) {
        use(cache[...]);
    }
}
```

---

## 六、代码组织模式

### 6.1 策略模式

**模式**: 算法选择解耦

```cpp
// 定义接口
class ISolver {
public:
    virtual void solve(Matrix& H, Matrix& S, Vector& eigenvalues) = 0;
};

// 不同实现
class ElpaSolver : public ISolver { ... };
class ScalapackSolver : public ISolver { ... };
class PexsiSolver : public ISolver { ... };

// 使用
ISolver* solver = create_solver(config);
solver->solve(H, S, eigenvalues);
```

### 6.2 观察者模式

**模式**: 状态通知

```cpp
// 监听 SCF 状态
class SCFObserver {
public:
    virtual void on_iteration(int iter, double energy, double drho) = 0;
};

class SCF {
    vector<SCFObserver*> observers_;
    
    void run() {
        for (int iter = 0; iter < nmax; iter++) {
            // 计算
            double e = compute_energy();
            double dr = compute_drho();
            
            // 通知观察者
            for (auto obs : observers_) {
                obs->on_iteration(iter, e, dr);
            }
        }
    }
};
```

### 6.3 工厂模式

**模式**: 对象创建解耦

```cpp
class HamiltonianFactory {
public:
    static unique_ptr<IHamiltonian> create(const Config& cfg) {
        if (cfg.method == "PW") {
            return make_unique<HamiltonianPW>();
        } else if (cfg.method == "LCAO") {
            return make_unique<HamiltonianLCAO>();
        }
        throw std::runtime_error("Unknown method");
    }
};
```

---

## 七、模式选择指南

| 问题类型 | 推荐模式 | 原因 |
|---------|---------|------|
| **大稀疏矩阵** | HContainer + 截断 | 内存效率 |
| **SCF 不收敛** | Pulay 混合 | 加速收敛 |
| **GPU 加速** | 内核融合 + 共享内存 | 性能优化 |
| **多求解器支持** | 策略模式 | 灵活切换 |
| **频繁内存分配** | 内存池 | 减少开销 |
| **长计算日志** | 观察者模式 | 解耦监控 |

---

## 来源

> **置信度**: GUIDE
> **分类**: 开发指南

---


*Created: 2026-04-07*
*Purpose: Algorithm design patterns for ABACUS*