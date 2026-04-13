# ABACUS 建模与赝势指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.2, Pages 81-137
> **提取日期**: 2026-04-13

---

## 章节结构

| 章节 | 页面 | 内容 |
|------|------|------|
| 2.2.1 | 81-91 | 赝势轨道简介和资源导航 |
| 2.2.2 | 91-94 | STRU结构文件及准备方式 |
| 2.2.3-5 | 95-117 | 晶胞朝向优化（三案例） |
| 2.2.6 | 117-121 | 模守恒赝势生成方法 |
| 2.2.7 | 122-124 | 数值原子轨道（一）命名和使用 |
| 2.2.8 | 125-133 | 数值原子轨道（二）生成轨道 |
| 2.2.9 | 134-137 | 数值原子轨道（三）高精度轨道 |

---

## 赝势和轨道资源 (Pages 81-91)

### 赝势下载
- 地址: https://abacus.ustc.edu.cn/pseudo/list.htm
- **注意**: 轨道文件要和对应的赝势相匹配

### 支持的赝势格式
- UPF (Quantum ESPRESSO格式)
- 模守恒赝势 (Norm-conserving)

## STRU 结构文件 (Pages 91-94)

### 文件结构
```
ATOMIC_SPECIES
Si  28.085  Si_ONCV_PBE-1.0.upf

LATTICE_CONSTANT
10.0

LATTICE_VECTORS
0.5 0.5 0.0
0.5 0.0 0.5
0.0 0.5 0.5

ATOMIC_POSITIONS
Cartesian
Si
0.0
2
0.00 0.00 0.00 1 1 1
0.25 0.25 0.25 1 1 1
```

### 关键字说明
| 关键字 | 说明 |
|--------|------|
| ATOMIC_SPECIES | 原子种类、质量、赝势文件 |
| LATTICE_CONSTANT | 晶格常数（单位Bohr） |
| LATTICE_VECTORS | 晶格矢量 |
| ATOMIC_POSITIONS | 原子位置（Cartesian或Direct坐标） |

## 晶胞朝向优化 (Pages 95-117)

### 案例1: 碳纳米管 (Pages 95-101)
- 碳纳米管沿某一轴向延伸
- 优化晶胞朝向以获得最佳并行效率

### 案例2: 二维氮化硼 (Pages 102-107)
- 二维材料面内方向的重要性
- 真空层设置对并行效率的影响

### 案例3: 铜表面一氧化碳吸附 (Pages 108-117)
- 表面体系的晶胞朝向优化
- 六方晶系的特殊处理

## 模守恒赝势生成 (Pages 117-121)

模守恒赝势生成方法简介。

## 数值原子轨道 (Pages 122-137)

### 命名规则 (Page 122)
- SZ: Single Zeta
- DZ: Double Zeta
- DZP: Double Zeta + Polarization
- TZDP: Triple Zeta + Double Polarization

### 轨道生成 (Pages 125-133)
- 给定模守恒赝势生成数值原子轨道
- 使用`genNAO`工具

### 高精度轨道 (Pages 134-137)
- 产生高精度数值原子轨道的方法
- 优化参数设置

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.2, Pages 81-137*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
