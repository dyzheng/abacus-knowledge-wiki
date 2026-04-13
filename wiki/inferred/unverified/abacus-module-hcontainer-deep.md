# module_hcontainer 深度解析

> 矩阵营器模块 - H(R)/S(R)/DM(R) 存储核心

---

## 核心数学概念

### 实空间矩阵表示

**定义**:

$$H_{\mu\nu}(R) = \langle \phi_\mu(0) | \hat{H} | \phi_\nu(R) \rangle$$

**存储结构**:

```
HContainer
├── AtomPair(0, 0) ─── [R₁, R₂, R₃, ...]
│     ├── BaseMatrix(R₁) ─── H_μν(R₁), μ∈atom0, ν∈atom0
│     ├── BaseMatrix(R₂)
│     └── ...
├── AtomPair(0, 1) ─── [R₁, R₂, ...]
│     └── ...
└── ...
```

### 稀疏性

**存储优化**:
- 只存储非零原子对
- 只存储非零 R 索引
- 内存 ≈ `Σ_IJ (n_orb_I × n_orb_J × n_R_IJ) × sizeof(T)`

---

## 核心类结构

### HContainer<T>

```cpp
template <typename T>
class HContainer {
private:
    // 数据
    vector<AtomPair<T>> atom_pairs;  // 原子对列表
    vector<vector<int>> sparse_ap;   // 稀疏索引
    T* wrapper_pointer;              // 内存池
    bool allocated;                  // 是否分配内存

    // 参数
    const Parallel_Orbitals* paraV;  // 并行信息
    bool gamma_only;                 // Gamma-only 模式
    int current_R;                   // 当前 R 索引

public:
    // 核心方法
    void insert_pair(const AtomPair<T>& ap);
    AtomPair<T>* find_pair(int i, int j);
    void allocate(T* data = nullptr, bool zero = false);
    void set_zero();

    // 数据访问
    T* data(int i, int j, int* R);
    T* data(int index);  // 遍历模式

    // R 索引操作
    void fix_R(int rx, int ry, int rz);
    void fix_gamma();
    void unfix_R();

    // 信息查询
    int size_atom_pairs();
    int get_nnr();
    size_t get_memory_size();
};
```

### AtomPair<T>

```cpp
template <typename T>
class AtomPair {
private:
    int atom_i, atom_j;          // 原子索引
    int row_size, col_size;      // 矩阵维度
    int row_ap, col_ap;          // 开始位置

    vector<Vector3<int>> R_index;  // R 索引列表
    vector<BaseMatrix<T>> values;  // 矩阵数据
    int current_R;                 // 当前 R

public:
    // 构造函数
    AtomPair(int i, int j, const Parallel_Orbitals* paraV);
    AtomPair(int i, int j, int rx, int ry, int rz, const Parallel_Orbitals* paraV);

    // 数据访问
    BaseMatrix<T>& get_HR_values(int rx, int ry, int rz);
    T* get_pointer(int iR);
    T* get_pointer();  // current_R

    // R 索引操作
    void add_R_index(int rx, int ry, int rz);
    int get_R_size();
    Vector3<int> get_R_index(int iR);

    // 信息
    int get_row_size();
    int get_col_size();
    int get_size();
};
```

### BaseMatrix<T>

```cpp
template <typename T>
class BaseMatrix {
private:
    T* value_begin;      // 数据指针
    int nrow_local;      // 行数
    int ncol_local;      // 列数
    bool allocated;      // 是否分配内存

public:
    BaseMatrix(int nrow, int ncol, T* data = nullptr);

    void allocate(T* data, bool zero);
    void set_zero();
    void add_array(T* array);
    void add_element(int i, int j, const T& value);

    T& get_value(int i, int j);
    T* get_pointer();
};
```

---

## 关键问题与解答

### Q1: 如何实现内存连续分配？

**方案**: 单一内存池 + 指针偏移

```cpp
// hcontainer.cpp: allocate()
void HContainer::allocate(T* data_array, bool is_zero) {
    size_t nnr = this->get_nnr();

    if (data_array == nullptr) {
        // 分配连续内存池
        this->wrapper_pointer = new T[nnr];
        this->allocated = true;
    } else {
        // 使用外部内存
        this->wrapper_pointer = data_array;
    }

    // 将内存池分配给每个 AtomPair
    T* ptr = this->wrapper_pointer;
    for (auto& ap : atom_pairs) {
        ap.allocate(ptr, false);
        ptr += ap.get_R_size() * ap.get_size();
    }
}
```

**优势**:
- 连续内存，缓存友好
- 一次分配，避免碎片
- 支持外部内存包装

### Q2: fix_gamma() 如何优化？

**Gamma-only 特点**: 所有 R = (0, 0, 0)

```cpp
void HContainer::fix_gamma() {
    this->gamma_only = true;
    // 隐藏 R 索引，直接访问
}
```

**优化效果**:
- 省略 R 索引查找
- 内存减少（只存 R=0）
- 访问更快

### Q3: 如何遍历所有矩阵元？

**方式 1: 按原子对遍历**

```cpp
for (int ip = 0; ip < HR.size_atom_pairs(); ip++) {
    AtomPair<T>& ap = HR.get_atom_pair(ip);
    for (int iR = 0; iR < ap.get_R_size(); iR++) {
        T* data = ap.get_pointer(iR);
        // 处理 data[row_size * col_size]
    }
}
```

**方式 2: 按 R 索引遍历**

```cpp
int nR = HR.size_R_loop();
for (int iR = 0; iR < nR; iR++) {
    int rx, ry, rz;
    HR.loop_R(iR, rx, ry, rz);
    HR.fix_R(rx, ry, rz);

    for (int ip = 0; ip < HR.size_atom_pairs(); ip++) {
        T* data = HR.data(ip);
        // 处理
    }

    HR.unfix_R();
}
```

### Q4: 内存如何估算？

**公式**:

```
nnr = Σ_IJ n_R(I,J) × n_orb(I) × n_orb(J)

内存 = nnr × sizeof(T)

其中:
- n_R(I,J): 原子对 (I,J) 的 R 索引数量
- n_orb(I): 原子 I 的轨道数
```

**示例**:
- 1000 原子体系
- 平均轨道数 = 10
- 平均 R 数量 = 5
- nnr ≈ 1000² × 10 × 10 × 5 = 5×10⁸
- 内存 (double) ≈ 4 GB

---

## 调试关键节点

### 1. 初始化后

```cpp
// 检查位置: allocate() 之后

□ atom_pairs 数量正确？
□ nnr 合理？
□ 内存分配成功？
```

**诊断代码**:

```cpp
std::cout << "=== HContainer Status ===" << std::endl;
std::cout << "Atom pairs: " << HR.size_atom_pairs() << std::endl;
std::cout << "NNR: " << HR.get_nnr() << std::endl;
std::cout << "Memory: " << HR.get_memory_size() / 1024.0 / 1024.0 << " MB" << std::endl;
std::cout << "Allocated: " << HR.allocated << std::endl;
std::cout << "Gamma only: " << HR.gamma_only << std::endl;
```

### 2. 数据填充后

```cpp
// 检查位置: 矩阵计算完成后

□ 有 NaN/Inf？
□ 对角元合理？
□ 对称性正确？
```

**诊断代码**:

```cpp
// 检查 NaN/Inf
int nan_count = 0;
for (int i = 0; i < HR.get_nnr(); i++) {
    if (std::isnan(HR.data()[i]) || std::isinf(HR.data()[i])) {
        nan_count++;
    }
}
std::cout << "NaN/Inf count: " << nan_count << " / " << HR.get_nnr() << std::endl;

// 检查矩阵范数
double norm = 0.0;
for (int i = 0; i < HR.get_nnr(); i++) {
    norm += std::norm(HR.data()[i]);
}
std::cout << "Matrix norm: " << std::sqrt(norm) << std::endl;
```

### 3. R 索引操作后

```cpp
// 检查位置: fix_R() 后

□ 找到了预期的原子对？
□ current_R 正确？
□ 数据指针有效？
```

**诊断代码**:

```cpp
std::cout << "Current R: " << HR.current_R << std::endl;
std::cout << "Fixed pairs: " << HR.tmp_atom_pairs.size() << std::endl;

for (int i = 0; i < 5 && i < HR.tmp_atom_pairs.size(); i++) {
    auto* ap = HR.tmp_atom_pairs[i];
    std::cout << "Pair " << i << ": (" << ap->get_atom_i() << ", " << ap->get_atom_j() << ")" << std::endl;
}
```

---

## 性能优化

### 1. 内存布局

```cpp
// 连续内存，缓存友好
T* wrapper_pointer;  // 单一内存池

// 而非分散分配
// vector<vector<vector<T>>> data;  // 避免！
```

### 2. 遍历策略

```cpp
// 推荐: 先 fix_R，再遍历原子对
HR.fix_R(rx, ry, rz);
for (int i = 0; i < HR.size_atom_pairs(); i++) {
    process(HR.data(i));
}
HR.unfix_R();

// 不推荐: 每次查找
for (auto& ap : atom_pairs) {
    auto* data = ap.find_R(rx, ry, rz);  // 慢！
}
```

### 3. Gamma-only 优化

```cpp
// Gamma-only 时使用 fix_gamma()
if (gamma_only) {
    HR.fix_gamma();
    // 直接遍历，无需 R 索引
}
```

---

## 与其他模块的关系

```
module_hamilt_lcao
    ├── HamiltLCAO::hR, sR  ← HContainer<double>
    └── OperatorLCAO::hR    ← 操作 HContainer

module_gint
    ├── Gint::hRGint        ← V(R) 矩阵
    └── Gint::DMRGint       ← DM(R) 矩阵

module_elecstate
    └── DensityMatrix::DMR  ← HContainer<double>

module_hcontainer
    → 提供存储和访问接口
```

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `hcontainer.h/cpp` | HContainer 主类 |
| `atom_pair.h/cpp` | AtomPair 类 |
| `base_matrix.h/cpp` | BaseMatrix 类 |
| `func_folding.cpp` | folding_HR 函数 |
| `func_transfer.cpp` | 数据传输 |
| `hcontainer_funcs.h` | 辅助函数 |

---

## 测试文件

```
module_hcontainer/test/
├── test_hcontainer.cpp          # 基础功能
├── test_hcontainer_complex.cpp  # 复数版本
├── test_transfer.cpp            # 数据传输
├── test_func_folding.cpp        # 折叠函数
└── test_hcontainer_output.cpp   # 输出功能
```

---

## 来源

> **置信度**: INFERRED (0.9)

---


*Created: 2026-04-07*
*Depth: Matrix storage and access*
*Sources: ABACUS source code*