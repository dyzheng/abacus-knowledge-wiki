# module_base

> ABACUS 基础工具模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_base/ |
| **功能** | 基础数学、并行、内存管理等工具 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **module_mixing** | 电荷密度混合算法 |
| **module_device** | 设备管理（CPU/GPU） |
| **module_container** | 容器工具 |
| **grid** | 网格相关 |
| **kernels** | 内核函数 |
| **libm** | 数学库 |

---

## 核心文件

### 数学工具

| 文件 | 功能 |
|------|------|
| **matrix.cpp/.h** | 矩阵操作 |
| **matrix3.cpp/.h** | 3×3 矩阵 |
| **vector3.h** | 三维向量 |
| **blas_connector.cpp/.h** | BLAS 接口 |
| **lapack_connector.h** | LAPACK 接口 |
| **scalapack_connector.h** | ScaLAPACK 接口 |

### 特殊函数

| 文件 | 功能 |
|------|------|
| **math_sphbes.cpp/.h** | 球 Bessel 函数 |
| **math_ylmreal.cpp/.h** | 实球谐函数 |
| **math_chebyshev.cpp/.h** | Chebyshev 多项式 |
| **math_integral.cpp/.h** | 数值积分 |
| **ylm.cpp/.h** | 球谐函数 |

### 并行工具

| 文件 | 功能 |
|------|------|
| **parallel_global.cpp/.h** | 全局并行 |
| **parallel_reduce.cpp/.h** | 并行归约 |
| **parallel_2d.cpp/.h** | 2D 并行 |
| **blacs_connector.h** | BLACS 接口 |

### 内存和工具

| 文件 | 功能 |
|------|------|
| **memory.cpp/.h** | 内存管理 |
| **timer.cpp/.h** | 计时器 |
| **tool_quit.cpp/.h** | 退出处理 |
| **global_file.cpp/.h** | 文件工具 |
| **global_function.cpp/.h** | 通用函数 |

### 优化算法

| 文件 | 功能 |
|------|------|
| **opt_CG.cpp/.h** | 共轭梯度法 |
| **opt_DCsrch.cpp/.h** | 线搜索 |
| **opt_TN.hpp** | 截断牛顿法 |

### 物理常数

| 文件 | 内容 |
|------|------|
| **constants.h** | 物理常数定义 |
| **element_covalent_radius.h** | 元素共价半径 |
| **element_elec_config.h** | 元素电子构型 |
| **element_name.h** | 元素名称 |

---

## 关键类

### Vector3<T>

```cpp
template <typename T>
class Vector3 {
    T x, y, z;
    // 向量运算
};
```

### Matrix

```cpp
class Matrix {
    double *c;  // 数据
    int nr, nc; // 行列数
    // 矩阵运算
};
```

---

## 子模块详情

### module_mixing

电荷密度混合算法实现：
- Broyden 混合
- Pulay 混合
- Kerker 预处理

相关参数：`mixing_beta`, `mixing_type`, `mixing_ndim`

---

## 使用场景

- 所有其他模块都依赖 module_base
- 提供数学运算、并行通信、内存管理

---

## 来源

### 源码位置

- 主目录: `source/module_base/`
- 关键文件:
  - `matrix.h/cpp` - 矩阵操作
  - `timer.h/cpp` - 计时器
  - `memory.h/cpp` - 内存管理
  - `math_sphbes.h/cpp` - 球 Bessel 函数

### AST 数据

- `graphify-out/module_base_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*