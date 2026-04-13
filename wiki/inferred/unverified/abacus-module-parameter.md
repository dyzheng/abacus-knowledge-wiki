# module_parameter

> ABACUS 参数模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_parameter/ |
| **功能** | 定义和存储所有 INPUT 参数 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **input_parameter.h** | INPUT 参数结构体定义 |
| **parameter.h** | 参数类（包含输入、输出、系统参数） |
| **md_parameter.h** | 分子动力学参数定义 |
| **system_parameter.h** | 系统参数定义 |

---

## Input_para 结构体

`Input_para` 是核心结构体，包含所有 INPUT 文件参数：

### 参数分类

#### 1. System 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| **suffix** | string | "ABACUS" | 输出目录后缀 |
| **ntype** | int | 0 | 原子类型数 |
| **calculation** | string | "scf" | 计算类型 |
| **ecutwfc** | double | 0 | 波函数截断能（Ry） |
| **ecutrho** | double | 0 | 电荷密度截断能 |
| **kpar** | int | 1 | k 点并行数 |
| **cal_force** | bool | false | 计算力 |
| **cal_stress** | bool | false | 计算应力 |

#### 2. Electronic structure 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| **ks_solver** | string | "default" | KS 求解器 |
| **basis_type** | string | "pw" | 基组类型 |
| **nbands** | int | 0 | 能带数 |
| **nspin** | int | 1 | 自旋数 |
| **scf_nmax** | int | 100 | SCF 最大迭代 |
| **scf_thr** | double | -1.0 | SCF 收敛阈值 |
| **mixing_mode** | string | "broyden" | 混合方法 |
| **mixing_beta** | double | -1.0 | 混合参数 |
| **smearing_method** | string | "gauss" | 展宽方法 |
| **smearing_sigma** | double | 0.015 | 展宽参数 |

#### 3. Relaxation 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| **relax_method** | string | "cg" | 优化方法 |
| **relax_nmax** | int | -1 | 弛豫最大步数 |
| **force_thr** | double | -1 | 力阈值（Ry/Bohr） |
| **force_thr_ev** | double | -1 | 力阈值（eV/Å） |
| **stress_thr** | double | 0.5 | 应力阈值 |

#### 4. MD 参数

通过 `MD_para mdp` 结构体定义，包含：
- md_type, md_nstep, md_dt
- md_thermostat, md_targ_temp
- 等等

---

## 参数默认值来源

```cpp
// 来自 input_parameter.h 源码
double ecutwfc = 0;      // 必须用户设置
int scf_nmax = 100;       // 默认 100
double mixing_beta = -1.0; // -1 表示自动确定
int nspin = 1;            // 默认非磁性
```

**关键发现**：
- `ecutwfc = 0`：必须用户设置，无默认值
- `mixing_beta = -1.0`：自动确定，根据基组类型
- `scf_thr = -1.0`：自动确定，根据基组类型

---

## 与 INPUT 文件的映射

```
INPUT 文件                    input_parameter.h
─────────────────────────────────────────────────
ecutwfc         60      →    Input_para.ecutwfc = 60.0
scf_nmax        100     →    Input_para.scf_nmax = 100
mixing_beta     0.3     →    Input_para.mixing_beta = 0.3
nspin           2       →    Input_para.nspin = 2
```

---

## 源码位置

- **参数定义**: `source/module_parameter/input_parameter.h`
- **参数读取**: `source/module_io/input_conv.cpp`
- **参数类**: `source/module_parameter/parameter.h`

---

## 关联 wiki 页面

### 参数定义

- [[extracted/parameters/ecutwfc]]] - 波函数截断能
- [[extracted/parameters/scf_nmax]]] - SCF 最大迭代
- [[extracted/parameters/mixing_beta]]] - 混合参数
- [[extracted/parameters/nspin]]] - 自旋设置

### 模块

- [[abacus-module-io]] - 输入输出模块（读取 INPUT）

---

## 知识提取价值

1. **参数完整性**: 所有 INPUT 参数的定义
2. **默认值**: 直接从源码获取真实默认值
3. **参数关系**: 了解参数之间的依赖关系
4. **版本追踪**: 参数随版本的变化

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*
*Source: abacus-develop/source/module_parameter/*