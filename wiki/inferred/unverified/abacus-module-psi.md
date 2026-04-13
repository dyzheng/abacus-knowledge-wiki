# module_psi

> ABACUS 波函数模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_psi/ |
| **功能** | 波函数存储和操作 |
| **重要性** | ⭐⭐⭐ |

---

## 核心类

### psi::Psi<T>

波函数容器：

```cpp
template <typename T>
class Psi {
    T* psi;      // 波函数数据
    int nk;      // k 点数
    int nbands;  // 能带数
    int nbasis;  // 基函数数
};
```

---

## 核心功能

| 功能 | 说明 |
|------|------|
| **存储** | 波函数数组 |
| **初始化** | 随机/原子/文件 |
| **变换** | FFT 变换 |
| **操作** | 投影、归一化 |

---

## 初始化方式

| init_wfc 参数 | 说明 |
|--------------|------|
| **atomic** | 原子轨道叠加 |
| **random** | 随机初始化 |
| **file** | 从文件读取 |

```python
# INPUT
init_wfc = atomic
pw_seed = 12345  # 随机种子
```

---

## 内存优化

### mem_saver 参数

```python
# INPUT
mem_saver = 1  # NSCF 计算节省内存
```

NSCF 计算时，不存储波函数，节省内存。

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **psi.cpp** | 波函数主类 |
| **psi_op.cpp** | 波函数操作 |

---

## 与其他模块的关系

```
module_psi
    ↓ 提供波函数
module_hsolver (迭代求解)
module_elecstate (构建密度矩阵)
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*