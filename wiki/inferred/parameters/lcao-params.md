# LCAO 参数组

> 局域轨道基组相关参数

---

## 参数列表

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| [[#lcao_ecut]] | Real | = ecutwfc | 双中心积分截断能 |
| [[#lcao_dk]] | Real | 0.01 | k点积分间隔 |
| [[#lcao_dr]] | Real | 0.01 | r点积分间隔 |
| [[#lcao_rmax]] | Real | 30.0 | 双中心积分最大半径 |
| [[#search_radius]] | Real | 自动 | 原子对搜索半径 |
| [[#search_pbc]] | Bool | true | 周期边界搜索 |
| [[#nb2d]] | Int | 自动 | 2D矩阵分块 |
| [[#lmaxmax]] | Int | 2 | 最大角动量通道 |

---

## lcao_ecut

### 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **默认值** | = ecutwfc (Ry) |
| **单位** | Ry |

### 物理意义

双中心积分表格的能量截断：

- 影响 S(R), T(R) 矩阵的精度
- 用于 `TwoCenterBundle.tabulate()`
- 通常保持默认即可

### 源码逻辑

```cpp
// read_input_item_elec_stru.cpp L716-723
if (para.input.lcao_ecut == 0 && para.input.basis_type == "lcao")
{
    para.input.lcao_ecut = para.input.ecutwfc;
}
```

### 推荐

| 场景 | 推荐值 |
|------|--------|
| **标准计算** | 默认 (= ecutwfc) |
| **高精度** | 1.2 × ecutwfc |
| **快速测试** | 0.8 × ecutwfc |

---

## lcao_dk / lcao_dr / lcao_rmax

### 参数规格

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| **lcao_dk** | Real | 0.01 | k空间积分间隔 (1/Bohr) |
| **lcao_dr** | Real | 0.01 | r空间积分间隔 (Bohr) |
| **lcao_rmax** | Real | 30.0 | 积分表格最大半径 (Bohr) |

### 物理意义

控制双中心积分表格的生成：

- lcao_dk ↓ → 精度 ↑，表格大小 ↑
- lcao_dr ↓ → 精度 ↑，表格大小 ↑
- lcao_rmax ↑ → 精度 ↑，表格大小 ↑

### 代码路径

```cpp
// LCAO_domain::init_basis_lcao()
two_center_bundle.tabulate(lcao_ecut, lcao_dk, lcao_dr, lcao_rmax);
```

### 影响

- 影响初始化时间
- 影响内存占用（积分表格）
- 对结果精度有轻微影响

---

## search_radius

### 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **默认值** | -1.0 (自动) |
| **单位** | Bohr |

### 物理意义

控制原子对搜索的最大距离：

- `search_radius < 0` → 自动设置
- 影响 H(R) 矩阵的原子对数量
- 过大 → 内存增加，计算量增加
- 过小 → 遗漏重要贡献

### 推荐

| 体系类型 | 推荐值 |
|---------|--------|
| **致密体系** | 自动 |
| **稀疏体系** | 15-20 Bohr |
| **表面/界面** | 20-25 Bohr |

---

## nb2d

### 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Integer |
| **默认值** | 自动 |
| **范围** | ≥ 0 |

### 自动设置逻辑

```cpp
// LCAO_init_basis.cpp L19-30
if (nb2d == 0)
{
    if (nlocal > 0) nb2d = (nspin == 4) ? 2 : 1;
    if (nlocal > 500) nb2d = 32;
    if (nlocal > 1000) nb2d = 64;
}
```

| nlocal | nb2d |
|--------|------|
| ≤ 500 | 1 或 2 (nspin=4) |
| 500-1000 | 32 |
| > 1000 | 64 |

### 影响

- 影响并行矩阵分布
- 影响 ScaLAPACK/ELPA 效率
- 与 `ks_solver` 配合使用

---

## 与其他模块的关系

```
module_parameter (参数定义)
       ↓
module_io (读取INPUT)
       ↓
module_hamilt_lcao/hamilt_lcaodft/LCAO_init_basis.cpp
       ↓
├── TwoCenterBundle.tabulate(lcao_ecut, lcao_dk, lcao_dr, lcao_rmax)
└── Parallel_Orbitals.init(nlocal, nb2d)
```

---

## 调试技巧

### 检查积分表格

```cpp
// 在 init_basis_lcao 后
std::cout << "lcao_ecut: " << PARAM.inp.lcao_ecut << std::endl;
std::cout << "lcao_rmax: " << PARAM.inp.lcao_rmax << std::endl;
```

### 检查搜索半径

```cpp
// 打印原子对数量
int n_pairs = HR.size_atom_pairs();
std::cout << "Atom pairs: " << n_pairs << std::endl;
```

### 内存估算

```
积分表格大小 ~ ntype × lmax² × (lcao_rmax / lcao_dr) × 3
```

---

## 来源

- [[abacus-source-read-input-item-elec-stru]] - 参数定义
- [[abacus-source-LCAO-init-basis]] - 初始化逻辑
- [[abacus-module-hamilt-lcao-deep]] - 模块详解

---

## 来源

> **置信度**: INFERRED (0.7)
> **分类**: 参数说明

---


*Created: 2026-04-07*
*Sources: ABACUS source code*