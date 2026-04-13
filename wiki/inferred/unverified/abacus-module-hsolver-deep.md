# module_hsolver 深度解析

> 哈密顿求解器 - 特征值问题求解

---

## 核心数学问题

### 广义特征值问题

求解 Kohn-Sham 方程等价于求解广义特征值问题：

$$H(k) \psi(k) = S(k) \psi(k) \epsilon(k)$$

其中：
- $H(k)$: 哈密顿矩阵（厄米）
- $S(k)$: 重叠矩阵（正定）
- $\psi(k)$: 波函数（特征向量）
- $\epsilon(k)$: 本征能量（特征值）

### 标准化方法

**Cholesky 分解**:

$$S = L L^\dagger$$

$$H' = L^{-1} H L^{-\dagger}$$

然后求解标准特征值问题：

$$H' \psi' = \psi' \epsilon$$

$$\psi = L^{-\dagger} \psi'$$

---

## 求解器选择

### LCAO 求解器

| 求解器 | 编译条件 | 算法 | 适用场景 |
|--------|---------|------|---------|
| **genelpa** | `__ELPA` | ELPA 库 | 通用，最快 |
| **elpa** | `__ELPA` | ELPA 原生 | 特定需求 |
| **scalapack_gvx** | `__MPI` | ScaLAPACK | 标准 MPI |
| **cusolver** | `__CUDA` | CUDA | GPU 加速 |
| **cusolvermp** | `__CUSOLVERMP` | CUDA MP | 多 GPU |
| **lapack** | 无 MPI | LAPACK | 串行 |
| **pexsi** | `__PEXSI` | PEXSI | 大体系 |

### 源码选择逻辑

```cpp
// hsolver_lcao.cpp:25-80

if (method == "scalapack_gvx") {
    DiagoScalapack<T>().diag(hm, psi, eigenvalue);
}
else if (method == "genelpa") {
    DiagoElpa<T>().diag(hm, psi, eigenvalue);
}
else if (method == "cusolver") {
    DiagoCusolver<T>().diag(hm, psi, eigenvalue);
}
else if (method == "lapack") {
    DiagoLapack<T>().diag(hm, psi, eigenvalue);
}
```

---

## 核心流程

### HSolverLCAO::solve()

```cpp
void HSolverLCAO::solve(Hamilt* pHamilt, Psi& psi, ElecState* pes) {
    // 1. 对每个 k 点求解
    for (int ik = 0; ik < psi.get_nk(); ik++) {
        // 更新 H(k), S(k)
        pHamilt->updateHk(ik);

        // 定位当前 k 的波函数
        psi.fix_k(ik);

        // 对角化 H(k)
        hamiltSolvePsiK(pHamilt, psi, pes->ekb[ik]);
    }

    // 2. 计算占据数
    pes->calculate_weights();

    // 3. 计算能带能量
    pes->calEBand();

    // 4. 计算密度矩阵
    cal_dm_psi(pes->DM, pes->wg, psi);

    // 5. 从波函数构造电荷密度
    pes->psiToRho(psi);
}
```

### 对角化算法

**迭代法**（Davidson, CG）:

```
输入: H, S, 初始猜测 ψ
输出: ψ, ε

1. 投影: H' = ψ† H ψ, S' = ψ† S ψ
2. 小矩阵对角化: H' φ = S' φ ε'
3. 更新子空间: ψ = [ψ, H ψ φ]
4. 正交化: ψ = orth(ψ)
5. 检查收敛: |ε'_{new} - ε'_{old}| < thr
6. 不收敛则返回步骤 1
```

**直接法**（ELPA, ScaLAPACK）:

```
1. Cholesky 分解: S = L L†
2. 变换: H' = L⁻¹ H L⁻†
3. 对角化: H' φ = φ ε
4. 逆变换: ψ = L⁻† φ
```

---

## 关键问题与解答

### Q1: 为什么 LCAO 使用直接法？

**原因**:
1. **矩阵规模适中**: LCAO 矩阵通常 < 10000 × 10000
2. **内存友好**: 直接法内存消耗可控
3. **稳定性**: 直接法数值稳定性好

**PW 使用迭代法的原因**:
- PW 矩阵维度 = npw × npw，可能非常大
- 迭代法避免存储完整矩阵

### Q2: 如何选择求解器？

| 体系大小 | 推荐求解器 | 原因 |
|---------|-----------|------|
| **< 1000 原子** | genelpa | 最快 |
| **1000-5000 原子** | genelpa + 多进程 | 并行加速 |
| **> 5000 原子** | pexsi | 避免对角化 |
| **GPU 环境** | cusolver | GPU 加速 |

### Q3: diag_ethr 如何影响计算？

**阈值设置**:

```cpp
// 初始阈值
diag_ethr = 0.1 * scf_thr / nelec;

// 动态调整
if (hsolver_error > drho) {
    diag_ethr *= 0.1;  // 提高精度
}
```

**影响**:
- 阈值太小 → 计算时间长
- 阈值太大 → 收敛困难

### Q4: KPAR_LCAO 参数如何使用？

**作用**: 控制多个 k 点并行对角化

```cpp
if (KPAR_LCAO > 1) {
    parakSolve(pHamilt, psi, pes, KPAR_LCAO);
} else {
    // 串行处理每个 k 点
    for (int ik = 0; ik < nk; ik++) { ... }
}
```

**限制**: 只支持 genelpa, elpa, scalapack_gvx

---

## 调试关键节点

### 1. 对角化之前

```cpp
// 检查位置: hamiltSolvePsiK() 开始

□ H(k) 是厄米矩阵吗？
□ S(k) 正定吗？
□ 矩阵大小正确吗？
```

**诊断代码**:

```cpp
// 检查厄米性
bool is_herm = check_hermitian(hk, n);
std::cout << "H(k) hermitian: " << is_herm << std::endl;

// 检查正定性
bool is_spd = check_positive_definite(sk, n);
std::cout << "S(k) positive definite: " << is_spd << std::endl;
```

### 2. 对角化之后

```cpp
// 检查位置: hamiltSolvePsiK() 结束

□ 特征值排序正确吗？(从小到大)
□ 特征向量正交吗？
□ 残差小吗？
```

**诊断代码**:

```cpp
// 检查特征值排序
bool sorted = true;
for (int i = 1; i < nband; i++) {
    if (eigenvalue[i] < eigenvalue[i-1]) {
        sorted = false;
        break;
    }
}
std::cout << "Eigenvalues sorted: " << sorted << std::endl;

// 计算残差 ||Hψ - Sψe||
double residual = compute_residual(hk, sk, psi, eigenvalue);
std::cout << "Max residual: " << residual << std::endl;
```

### 3. 收敛问题

```cpp
// 对角化失败时的检查

□ 有 NaN/Inf 吗？
□ 矩阵条件数太大？
□ 内存不足？
```

**诊断代码**:

```cpp
// 检查 NaN/Inf
for (int i = 0; i < n; i++) {
    if (std::isnan(eigenvalue[i]) || std::isinf(eigenvalue[i])) {
        std::cout << "Invalid eigenvalue at " << i << ": " << eigenvalue[i] << std::endl;
    }
}

// 估计条件数
double cond = estimate_condition_number(sk);
std::cout << "S(k) condition number: " << cond << std::endl;
if (cond > 1e10) {
    std::cout << "WARNING: S(k) is ill-conditioned!" << std::endl;
}
```

---

## 性能优化

### 1. 求解器选择

| 环境 | 最优选择 |
|------|---------|
| CPU + MPI | genelpa |
| CPU + 大规模 MPI | scalapack_gvx |
| GPU | cusolver |
| 大体系（> 5000 原子） | pexsi |

### 2. 并行参数

```
KPAR_LCAO: k 点并行数
    - 增大可加速，但内存增加
    - 推荐: KPAR_LCAO = nproc / (合适的对角化进程数)

nbands: 能带数
    - 影响 psi 内存
    - 不影响对角化时间（直接法）
```

### 3. 内存估算

```
H(k) 大小: nrow × ncol × sizeof(complex)
S(k) 大小: nrow × ncol × sizeof(complex)
psi 大小: nk × nbands × nrow × sizeof(complex)
eigenvalue: nk × nbands × sizeof(double)
```

---

## 与其他模块的关系

```
module_esolver
    ↓ 调用
module_hsolver
    ↓ 使用
├── HamiltLCAO → 提供 H(k), S(k)
├── Psi → 存储波函数
├── ElecState → 接收特征值
└── DensityMatrix → 计算密度矩阵
```

### 数据流

```
ESolver::hamilt2density_single()
    ↓
HSolverLCAO::solve()
    ├── pHamilt->updateHk(ik)  ← 获取 H(k), S(k)
    ├── hamiltSolvePsiK()      ← 对角化
    ├── pes->calculate_weights() ← 计算占据数
    ├── cal_dm_psi()           ← 计算密度矩阵
    └── pes->psiToRho()        ← 构造电荷密度
```

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `hsolver_lcao.h/cpp` | LCAO 求解器入口 |
| `diago_elpa.h/cpp` | ELPA 对角化 |
| `diago_scalapack.h/cpp` | ScaLAPACK 对角化 |
| `diago_cusolver.h/cpp` | CUDA 对角化 |
| `diago_lapack.h/cpp` | LAPACK 对角化（串行）|
| `diago_pexsi.h/cpp` | PEXSI 方法 |

---

## 来源

> **置信度**: INFERRED (0.9)

---


*Created: 2026-04-07*
*Depth: Eigenvalue problem solving*
*Sources: ABACUS source code*