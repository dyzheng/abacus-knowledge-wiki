# module_gint 深度解析

> 网格积分模块 - 实空间局域势矩阵元计算

---

## 核心数学公式

### 1. 有效势矩阵元

**局域势对哈密顿量的贡献**:

$$V_{\mu\nu} = \int \phi_\mu^*(\mathbf{r}) V_{\text{eff}}(\mathbf{r}) \phi_\nu(\mathbf{r}) d\mathbf{r}$$

**展开到实空间**:

$$V_{\mu\nu}(R) = \int \phi_\mu^*(\mathbf{r}) V_{\text{eff}}(\mathbf{r}) \phi_\nu(\mathbf{r} - \mathbf{R}) d\mathbf{r}$$

### 2. 电荷密度计算

**从密度矩阵到电荷密度**:

$$\rho(\mathbf{r}) = \sum_{\mu\nu} D_{\mu\nu}(R) \phi_\mu(\mathbf{r}) \phi_\nu^*(\mathbf{r} - \mathbf{R})$$

**代码实现**（`gint_rho_cpu_interface.cpp`）:

```cpp
// 步骤1: 计算 ψ(r) 在网格点上
cal_psir_ylm(gridt, bxyz, na_grid, grid_index, ..., psir_ylm);

// 步骤2: 计算 g_μ(r) = Σ_ν D_μν ψ_ν(r)
mult_psi_DMR(gridt, bxyz, LD_pool, ..., psir_ylm, psir_DM, DMRGint);

// 步骤3: 计算 ρ(r) = Σ_μ g_μ(r) ψ_μ(r)
cal_meshball_rho(na_grid, block_index, vindex, psir_ylm, psir_DM, rho);
```

### 3. 力计算

**局域势对力的贡献**:

$$F_I^\alpha = -\frac{\partial E}{\partial R_I^\alpha} = -\sum_{\mu\nu} D_{\mu\nu} \frac{\partial V_{\mu\nu}}{\partial R_I^\alpha}$$

**需要计算轨道导数**:

$$\frac{\partial \phi_\nu}{\partial R_I^\alpha} = \frac{\partial \phi_\nu}{\partial \mathbf{r}} \cdot \frac{\partial \mathbf{r}}{\partial R_I^\alpha}$$

---

## 核心类结构

### Gint 基类

```cpp
class Gint {
public:
    // 网格参数
    int nbx, nby, nbz;      // 大晶胞数目
    int bx, by, bz;         // 小晶胞大小
    int ncxyz;              // 总网格点数
    int bxyz;               // bx * by * bz

    // 矩阵存储
    HContainer<double>* hRGint;       // V(R) 矩阵
    vector<HContainer<double>*> DMRGint; // DM(R) 矩阵

    // 核心接口
    void cal_gint(Gint_inout* inout);

protected:
    // 各类计算内核
    void gint_kernel_vlocal(Gint_inout* inout);
    void gint_kernel_rho(Gint_inout* inout);
    void gint_kernel_force(Gint_inout* inout);
    void gint_kernel_tau(Gint_inout* inout);
};
```

### Gint_Gamma vs Gint_k

| 特性 | Gint_Gamma | Gint_k |
|------|------------|--------|
| **适用场景** | Gamma-only | Multi-k |
| **波函数类型** | double | complex<double> |
| **DMR 存储** | 单份 | nspin 份 |
| **hRGint** | fix_gamma() | 多 R 索引 |

### Grid_Technique

```cpp
class Grid_Technique {
public:
    // 原子在网格上的分布
    vector<int> how_many_atoms;  // 每个网格上的原子数
    int max_atom;                // 最大原子数
    int total_atoms_on_grid;     // 总原子数

    // 原子索引
    vector<int> which_atom;      // 原子编号
    vector<int> which_bigcell;   // 大晶胞索引
    vector<int> which_unitcell;  // 晶胞索引

    // 本地处理
    vector<bool> in_this_processor;  // 是否在当前进程
    int nnrg;                        // 本地网格元素数
};
```

---

## 核心流程

### 1. 初始化网格

```cpp
// Grid_Technique::set_pbc_grid()
void set_pbc_grid(ncx, ncy, ncz, bx, by, bz, ...) {
    // 1. 设置网格参数
    this->bx = bx; this->by = by; this->bz = bz;

    // 2. 初始化原子在网格上的分布
    init_atoms_on_grid(ny, nplane, startz_current, ucell);

    // 3. 计算轨道信息
    init_orb(dr_uniform, rcuts, ucell, orb, psi_u, dpsi_u, d2psi_u);

    // 4. 初始化 ijR 信息（用于 HContainer）
    init_ijr_and_nnrg(ucell, gd);
}
```

### 2. 电荷密度计算

```cpp
// Gint::gint_kernel_rho()
void gint_kernel_rho(Gint_inout* inout) {
    #pragma omp parallel for schedule(dynamic)
    for (int grid_index = 0; grid_index < nbxx; grid_index++) {
        // 1. 获取该网格上的原子数
        int na_grid = gridt->how_many_atoms[grid_index];
        if (na_grid == 0) continue;

        // 2. 计算 ψ(r) 在网格点上
        cal_psir_ylm(gridt, bxyz, na_grid, ..., psir_ylm);

        // 3. 计算 Σ_ν D_μν ψ_ν(r)
        mult_psi_DMR(gridt, bxyz, LD_pool, ..., psir_ylm, psir_DM, DMRGint);

        // 4. 累加到电荷密度
        cal_meshball_rho(na_grid, block_index, vindex, psir_ylm, psir_DM, rho);
    }
}
```

### 3. 有效势矩阵元

```cpp
// Gint::gint_kernel_vlocal()
void gint_kernel_vlocal(Gint_inout* inout) {
    #pragma omp parallel for schedule(dynamic)
    for (int grid_index = 0; grid_index < nbxx; grid_index++) {
        // 1. 计算 ψ(r) 在网格点上
        cal_psir_ylm(...);

        // 2. 计算 V(r) × ψ(r)
        for (int ib = 0; ib < bxyz; ib++) {
            double v = vl[vindex[ib]];
            for (int iw = 0; iw < LD_pool; iw++) {
                psir_vlbr3[ib][iw] = v * psir_ylm[ib][iw];
            }
        }

        // 3. 计算 <ψ_μ|V|ψ_ν> = Σ_r ψ_μ*(r) V(r) ψ_ν(r)
        cal_meshball_vlocal(na_grid, block_index, ..., psir_ylm, psir_vlbr3, hRGint);
    }
}
```

---

## 关键问题与解答

### Q1: 网格参数 bx, by, bz 如何选择？

**源码默认值**（`module_parameter`）:

```cpp
// 默认 bx = by = bz = 2
// 可以通过 INPUT 设置
```

**影响**:
- 值越小 → 网格越细，精度越高，内存越大
- 值越大 → 网格越粗，精度越低，速度越快

**推荐**:

| 体系 | bx/by/bz | 说明 |
|------|----------|------|
| **标准** | 2 | 默认，平衡 |
| **高精度** | 4 | 能量精度要求高 |
| **大体系** | 2 | 保持默认 |

### Q2: 如何计算轨道在网格点上的值？

**算法**（`cal_psir_ylm.cpp`）:

```cpp
// ψ_μ(r) = χ_μ(|r - R_I|) × Y_lm(r - R_I)
// 其中 χ 是径向部分，Y_lm 是球谐函数

void cal_psir_ylm(gridt, bxyz, na_grid, grid_index, ..., psir_ylm) {
    for (int ia = 0; ia < na_grid; ia++) {
        int iat = which_atom[ia];
        // 计算每个网格点到原子的距离
        for (int ib = 0; ib < bxyz; ib++) {
            double dr = distance(grid_point, atom_position);
            // 插值得到径向函数值
            double chi = interpolate_psi(dr, psi_u, dr_uniform);
            // 乘以球谐函数
            psir_ylm[ib][iw] = chi * Y_lm(θ, φ);
        }
    }
}
```

### Q3: DMRGint 和 DM2D 的关系？

**数据流**:

```
DensityMatrix::DMR (2D 并行分布)
    ↓ transfer_DM2DtoGrid()
DMRGint (网格分布)
    ↓ mult_psi_DMR()
Σ_ν D_μν ψ_ν(r)
```

**源码**（`gint.cpp:152-170`）:

```cpp
void Gint::transfer_DM2DtoGrid(vector<HContainer<double>*> DM2D) {
    // 将 2D 分布的 DM 转换为网格分布
    // 便于并行网格积分
}
```

### Q4: GPU 加速如何实现？

**条件判断**（`gint.cpp:45-62`）:

```cpp
if (device == "gpu" && (job == vlocal || job == rho || job == force)) {
    if (job == vlocal) {
        gpu_vlocal_interface(inout);
    } else if (job == rho) {
        gpu_rho_interface(inout);
    } else if (job == force) {
        gpu_force_interface(inout);
    }
} else {
    // CPU 版本
    if (job == vlocal) {
        gint_kernel_vlocal(inout);
    }
    // ...
}
```

---

## 调试关键节点

### 1. 网格初始化后

```cpp
// 检查位置: set_pbc_grid() 之后

□ max_atom 合理吗？
    - 通常 < 20，过大说明网格太粗

□ nnrg 正确吗？
    - 应该等于 Σ_IJ (n_orb_I × n_orb_J × n_R)

□ total_atoms_on_grid 合理吗？
```

**诊断代码**:

```cpp
std::cout << "=== Grid Status ===" << std::endl;
std::cout << "bx, by, bz: " << bx << ", " << by << ", " << bz << std::endl;
std::cout << "max_atom: " << gridt->max_atom << std::endl;
std::cout << "nnrg: " << gridt->nnrg << std::endl;
std::cout << "total_atoms_on_grid: " << gridt->total_atoms_on_grid << std::endl;
```

### 2. 电荷密度计算后

```cpp
// 检查位置: gint_kernel_rho() 之后

□ 电荷积分正确吗？
□ 有负电荷吗？
□ 电子数守恒吗？
```

**诊断代码**:

```cpp
// 检查电子数
double total = 0.0;
for (int ir = 0; ir < nrxx; ir++) {
    total += rho[ir] * dv;
}
std::cout << "Total electrons: " << total * omega / nrxx << std::endl;

// 检查负电荷
int neg_count = 0;
for (int ir = 0; ir < nrxx; ir++) {
    if (rho[ir] < 0) neg_count++;
}
std::cout << "Negative points: " << neg_count << " / " << nrxx << std::endl;
```

### 3. Vlocal 计算后

```cpp
// 检查位置: gint_kernel_vlocal() 之后

□ hRGint 非零吗？
□ 对角元合理吗？
□ 对称性正确吗？
```

**诊断代码**:

```cpp
std::cout << "=== hRGint Status ===" << std::endl;
std::cout << "Atom pairs: " << hRGint->size_atom_pairs() << std::endl;
std::cout << "NNZ: " << hRGint->get_nnr() << std::endl;
std::cout << "Memory: " << hRGint->get_memory_size() / 1024.0 / 1024.0 << " MB" << std::endl;
```

---

## 性能优化

### 1. 网格参数

```
bx, by, bz:
    - 默认 2，平衡精度和效率
    - 增大可减少内存，但降低精度
    - 减小可提高精度，但增加内存
```

### 2. OpenMP 并行

```cpp
#pragma omp parallel for schedule(dynamic)
for (int grid_index = 0; grid_index < nbxx; grid_index++) {
    // 动态调度平衡负载
}
```

### 3. GPU 加速

```cpp
// 使用 GPU 的条件
if (device == "gpu" && (job == vlocal || job == rho || job == force)) {
    gpu_xxx_interface(inout);  // GPU 内核
}
```

---

## 与其他模块的关系

```
module_elecstate
    ↓ 需要计算 ρ
module_gint
    ↑ 使用
├── Grid_Technique → 网格分布
├── DMRGint → 密度矩阵
└── hRGint → 势矩阵元

module_hamilt_lcao
    ← 提供 hRGint（V_eff 矩阵元）
```

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `gint.h/cpp` | 基类和统一接口 |
| `gint_gamma.h` | Gamma-only 版本 |
| `gint_k.h` | Multi-k 版本 |
| `gint_rho_cpu_interface.cpp` | 电荷密度计算 |
| `gint_vl_cpu_interface.cpp` | 势矩阵元计算 |
| `gint_force_cpu_interface.cpp` | 力计算 |
| `grid_technique.h/cpp` | 网格技术 |
| `gint_tools.h` | 辅助工具 |

---

## 来源

### 源码位置

> **注意**: `module_gint` 是 `module_hamilt_lcao` 的子模块

- 主目录: `source/module_hamilt_lcao/module_gint/` 或 `source/source_lcao/module_gint/`
- 关键文件:
  - `gint.h/cpp` - 基类和统一接口
  - `gint_gamma.h` - Gamma-only 版本
  - `gint_k.h` - Multi-k 版本
  - `grid_technique.h/cpp` - 网格技术

### AST 数据

- `graphify-out/source_lcao_ast.json` (EXTRACTED)

### 推断依据

- 数学公式和算法来自源码注释 (INFERRED, 0.9)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Depth: Grid integration algorithm*
*Sources: ABACUS source code*