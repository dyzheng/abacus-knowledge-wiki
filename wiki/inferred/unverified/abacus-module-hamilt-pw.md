# module_hamilt_pw

> ABACUS 平面波哈密顿量模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/ |
| **功能** | PW 基组哈密顿量 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **hamilt_pwdft** | KSDFT 哈密顿量 |
| **hamilt_ofdft** | OFDFT 哈密顿量 |
| **hamilt_stodft** | 随机DFT 哈密顿量 |

---

## hamilt_pwdft

Kohn-Sham DFT 哈密顿量：

```
H = T + V_Hartree + V_xc + V_ext
```

| 项 | 文件 |
|---|------|
| **T** | 动能（平面波基组自动处理） |
| **V_Hartree** | Hartree 势 |
| **V_xc** | 交换相关势 |
| **V_ext** | 外势（赝势） |

### 核心文件

| 文件 | 功能 |
|------|------|
| **hamilt_pw.cpp** | PW 哈密顿量主类 |
| **operator_pw.cpp** | 算符 |
| **veff.cpp** | 有效势 |

---

## hamilt_ofdft

轨道自由 DFT：

### 特点

- 无需波函数
- 直接优化电荷密度
- 计算快，精度稍低

### 关键参数

```python
# INPUT
esolver_type = ofdft
of_kinetic = wt      # Thomas-Fermi+
of_method = tn       # 截断牛顿法
```

### 支持的动能泛函

| 泛函 | 参数值 |
|------|--------|
| **TF** | tf |
| **vW** | vw |
| **WT** | wt |
| **TF+** | tf+ |

---

## hamilt_stodft

随机 DFT：

### 特点

- 用随机轨道代替精确轨道
- 适合金属和大体系
- 可结合精确轨道

### 关键参数

```python
# INPUT
esolver_type = sdft
method_sto = 2       # 方法
nbands_sto = 256     # 随机轨道数
nche_sto = 100       # Chebyshev 阶数
```

---

## 与其他模块的关系

```
module_hamilt_pw
    ↓ 调用
module_hamilt_general (XC, vdw, Ewald)
module_elecstate (电荷密度)
module_hsolver (对角化)
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*