# module_hamilt_lcao 深度分析

> LCAO 哈密顿量模块 - 核心计算引擎

---

## 架构概览

```
module_hamilt_lcao/
├── hamilt_lcaodft/       # 核心哈密顿量
│   ├── hamilt_lcao.h     # HamiltLCAO 主类
│   ├── LCAO_domain.h     # 辅助函数命名空间
│   ├── FORCE_STRESS.cpp  # 力和应力计算
│   └── operator_lcao/    # 算符实现
├── module_gint/          # 网格积分
│   ├── gint.h            # Gint 基类
│   ├── gint_gamma.h      # Gamma-only 版本
│   ├── gint_k.h          # Multi-k 版本
│   └── kernels/          # GPU kernels
├── module_hcontainer/    # 矩阵容器
│   ├── hcontainer.h      # HContainer 主类
│   ├── atom_pair.h       # AtomPair 类
│   └── test/             # 单元测试
├── module_dftu/          # DFT+U
│   ├── dftu.h            # DFT+U 主类
│   └── dftu_force.cpp    # 力计算
├── module_deepks/        # DeePKS
└── module_deltaspin/     # 非共线自旋约束
```

---

## 核心类详解

### 1. HamiltLCAO<TK, TR>

**职责**: LCAO 哈密顿量的主类，继承自 `Hamilt<TK>`

**模板参数**:
- `TK`: k空间矩阵类型 (double 或 complex<double>)
- `TR`: 实空间矩阵类型 (double 或 complex<double>)

**核心数据成员**:

| 成员 | 类型 | 说明 |
|------|------|------|
| `hR` | `HContainer<TR>*` | 实空间哈密顿量 H(R) |
| `sR` | `HContainer<TR>*` | 实空间重叠矩阵 S(R) |
| `hsk` | `HS_Matrix_K<TK>*` | k空间矩阵 H(k), S(k) |
| `kv` | `const K_Vectors*` | k点列表 |
| `current_spin` | `int` | 当前自旋 (nspin=2) |

**核心方法**:

| 方法 | 说明 |
|------|------|
| `updateHk(int ik)` | 更新 H(k) 和 S(k) |
| `updateSk(int ik)` | 仅更新 S(k) |
| `matrix(hk_in, sk_in)` | 获取 H(k), S(k) 矩阵 |
| `refresh()` | 刷新 H(R) 状态 |
| `getHR()` | 获取 H(R) 指针 |
| `getSR()` | 获取 S(R) 指针 |

**调用关系**:

```
ESolver_KS_LCAO::before_scf()
    ↓
new HamiltLCAO<TK, TR>(...)
    ↓
├── init_basis_lcao()         # 初始化基组
├── build_ST_new()            # 构建 S(R), T(R)
└── Operator 链式初始化        # 各种势的贡献
```

**源码位置**: `source/module_hamilt_lcao/hamilt_lcaodft/hamilt_lcao.h`

---

### 2. HContainer<T>

**职责**: 存储实空间矩阵 H(R) 或 S(R)

**数据结构**:

```
<Psi_{mu_I,0}|H|Psi_{nu_J,R}>
```

- 按原子对 (I, J) 组织
- 每个原子对包含多个 R 索引的矩阵块
- 支持稀疏存储和并行分发

**核心接口**:

| 方法 | 说明 |
|------|------|
| `insert_pair()` | 插入原子对 |
| `find_pair(i, j)` | 查找原子对 |
| `data(i, j, R)` | 获取矩阵数据指针 |
| `fix_R(rx, ry, rz)` | 固定 R 索引遍历 |
| `size_atom_pairs()` | 原子对数量 |
| `size_R_loop()` | R 索引数量 |

**初始化方式**:

```cpp
// 方式1: 从 UnitCell 初始化
HContainer<double> HR(ucell, nullptr);  // 串行
HContainer<double> HR(ucell, paraV);    // 并行

// 方式2: 手动插入原子对
HContainer<double> HR;
AtomPair<double> atom_ij(i, j, paraV);
HR.insert_pair(atom_ij);
HR.allocate(nullptr, 0);
```

**源码位置**: `source/module_hamilt_lcao/module_hcontainer/hcontainer.h`

**测试文件**: 
- `test/test_hcontainer.cpp` - 基础功能测试
- `test/test_hcontainer_complex.cpp` - 复数版本测试
- `test/test_transfer.cpp` - 数据传输测试

---

### 3. Gint (Grid Integration)

**职责**: 实空间网格积分，计算局域势矩阵元

**两个版本**:
- `Gint_Gamma`: Gamma-only 计算（实数矩阵）
- `Gint_k`: Multi-k 计算（复数矩阵）

**核心功能**:

| 功能 | 说明 |
|------|------|
| `cal_gint_rho()` | 电荷密度积分 |
| `cal_gint_vl()` | 局域势矩阵元 |
| `cal_gint_force()` | 力贡献 |
| `cal_gint_stress()` | 应力贡献 |

**网格参数**:

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `bx, by, bz` | 2 | 网格划分参数 |
| `nstream` | 4 | CUDA 流数量 |

**源码位置**: `source/module_hamilt_lcao/module_gint/gint.h`

---

## 关键参数影响

### LCAO 参数

| 参数 | 默认值 | 影响的代码路径 |
|------|--------|---------------|
| `lcao_ecut` | = ecutwfc | `TwoCenterBundle.tabulate()` |
| `lcao_dk` | 0.01 | k点积分间隔 |
| `lcao_dr` | 0.01 | r点积分间隔 |
| `lcao_rmax` | 30.0 | 双中心积分表格最大半径 |
| `search_radius` | -1.0 (自动) | 原子对搜索半径 |
| `search_pbc` | true | 周期边界条件搜索 |
| `nb2d` | 自动 | 2D矩阵分块大小 |

### 源码中的参数逻辑

**lcao_ecut 自动设置** (L716-723):

```cpp
if (para.input.lcao_ecut == 0 && para.input.basis_type == "lcao")
{
    para.input.lcao_ecut = para.input.ecutwfc;
    ModuleBase::GlobalFunc::AUTO_SET("lcao_ecut", para.input.ecutwfc);
}
```

**nb2d 自动设置** (LCAO_init_basis.cpp L19-30):

```cpp
if (nb2d == 0)
{
    if (nlocal > 0) nb2d = (PARAM.inp.nspin == 4) ? 2 : 1;
    if (nlocal > 500) nb2d = 32;
    if (nlocal > 1000) nb2d = 64;
}
```

---

## 调用关系图

```
ESolver_KS_LCAO::before_scf()
    │
    ├─► LCAO_domain::init_basis_lcao()
    │       ├─► two_center_bundle.build_orb()
    │       ├─► two_center_bundle.tabulate(lcao_ecut, lcao_dk, lcao_dr, lcao_rmax)
    │       └─► Parallel_Orbitals.init()
    │
    ├─► LCAO_domain::build_ST_new()
    │       ├─► 计算 S(R) 重叠矩阵
    │       ├─► 计算 T(R) 动能矩阵
    │       └─► 存入 HContainer
    │
    ├─► new HamiltLCAO<TK, TR>()
    │       ├─► 初始化 HR, SR (HContainer)
    │       ├─► 初始化 Operator 链
    │       │       ├─► OperatorNonlocalKinetic
    │       │       ├─► OperatorPotential
    │       │       ├─► OperatorDFTU (可选)
    │       │       └─► OperatorDeePKS (可选)
    │       └─► grid_prepare()
    │
    └─► ESolver_KS_LCAO::iter_scf()
            ├─► hamilt->updateHk(ik)
            ├─► hsolver::solve()
            ├─► elecstate::calculate_density()
            └─► 检查收敛
```

---

## 测试指南

### 单元测试

| 测试文件 | 测试内容 |
|---------|---------|
| `module_hcontainer/test/test_hcontainer.cpp` | HContainer 基础操作 |
| `module_hcontainer/test/test_hcontainer_complex.cpp` | 复数 HContainer |
| `module_hcontainer/test/test_transfer.cpp` | 矩阵数据传输 |
| `module_gint/test/test_sph.cpp` | 网格积分基础 |
| `module_dftu/test_dftu.cpp` | DFT+U 功能 |

### 集成测试场景

| 场景 | 关键验证点 |
|------|-----------|
| **Gamma-only SCF** | HContainer.fix_gamma(), S(R) 正确性 |
| **Multi-k SCF** | H(k) 更新, k点权重处理 |
| **自旋极化** | nspin=2, current_spin 处理 |
| **DFT+U** | OperatorDFTU 加入哈密顿量 |
| **力计算** | FORCE_STRESS.cpp 正确性 |

### 调试技巧

**1. 检查 HContainer 状态**:

```cpp
// 打印 HR 信息
std::cout << "HR atom_pairs: " << HR.size_atom_pairs() << std::endl;
std::cout << "HR R_indexes: " << HR.size_R_loop() << std::endl;
```

**2. 检查基组初始化**:

```cpp
// 在 LCAO_domain::init_basis_lcao() 后
std::cout << "nlocal: " << PARAM.globalv.nlocal << std::endl;
std::cout << "nb2d: " << PARAM.inp.nb2d << std::endl;
```

**3. 检查网格积分**:

```cpp
// 在 grid_prepare() 后
std::cout << "bx, by, bz: " << gt.bx << ", " << gt.by << ", " << gt.bz << std::endl;
```

---

## 常见问题诊断

### 问题1: 内存不足

**症状**: HContainer 分配失败

**原因**: 
- nbands 太大
- 原子数太多
- search_radius 过大

**解决方案**:
```
# 减小 nb2d
nb2d = 16

# 或限制搜索范围
search_radius = 10.0
```

### 问题2: SCF 不收敛

**症状**: 能量震荡

**原因**:
- 网格积分精度不足
- bx/by/bz 太小

**解决方案**:
```
# 增加网格精度
bx = 4
by = 4
bz = 4
```

### 问题3: 力计算错误

**症状**: 力异常大或为零

**原因**:
- search_pbc 设置错误
- 网格积分边界问题

**诊断**:
```cpp
// 检查 search_radius
std::cout << "search_radius: " << PARAM.inp.search_radius << std::endl;
```

---

## 与其他模块的关系

| 模块 | 关系 |
|------|------|
| [[module_parameter]] | 提供所有 INPUT 参数 |
| [[module_io]] | 读取轨道文件，输出矩阵 |
| [[module_basis]] | 提供轨道和赝势数据 |
| [[module_cell]] | 提供晶胞和原子位置 |
| [[module_elecstate]] | 提供密度矩阵，接收哈密顿量 |
| [[module_hsolver]] | 调用 H(k), S(k) 进行求解 |
| [[module_esolver]] | 主控模块，创建 HamiltLCAO |

---

## 开发指南

### 添加新的 Operator

1. 继承 `Operator<TK>`
2. 实现 `act()` 方法
3. 在 HamiltLCAO 构造函数中添加到链

```cpp
class OperatorNew : public Operator<double> {
public:
    void act(const std::vector<double>& psi_in, std::vector<double>& psi_out) override {
        // 实现
    }
};
```

### 添加新的矩阵贡献

1. 在 `hamilt_lcaodft/` 中创建新文件
2. 使用 HContainer 存储矩阵
3. 通过 `getHR()` 添加贡献

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_hamilt_lcao` 对应源码 `source_lcao`

- 主目录: `source/source_lcao/` 或 `source/module_hamilt_lcao/`
- 关键文件:
  - `hamilt_lcaodft/hamilt_lcao.h` - HamiltLCAO 主类
  - `module_hcontainer/hcontainer.h` - HContainer 类
  - `module_gint/gint.h` - 网格积分

### AST 数据

- `graphify-out/source_lcao_ast.json` (EXTRACTED)

### 推断依据

- 架构分析和代码路径来自源码结构 (INFERRED, 0.9)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Depth: Deep analysis*
*Sources: ABACUS source code, test files*