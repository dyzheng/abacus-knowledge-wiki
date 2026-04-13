# 力过大 / 力不收敛

> 结构优化过程中力未达到收敛标准

---

## 症状

### 错误信息

```
RELAX_NOT_CONVERGED
Maximum force: 0.523 eV/A
Threshold: 0.010 eV/A
```

### OUT.ABACUS 中的表现

```
Total Force: 0.523 eV/A
Max Force:  1.234 eV/A
Relax step: 50
Not converged!
```

---

## 可能原因

| 原因 | 概率 | 诊断方法 |
|------|------|---------|
| **结构不合理** | 高 | 检查原子间距 |
| **force_thr 太严** | 中 | 检查 force_thr < 0.001 |
| **SCF 不收敛** | 中 | 检查 SCF 收敛 |
| **relax_nmax 太小** | 低 | 检查 relax_nmax < 50 |

---

## 解决方案

### 方案 1: 放宽力阈值

```python
# INPUT
force_thr_ev = 0.05  # 从 0.01 放宽到 0.05
```

**适用**: 粗略结构优化

### 方案 2: 更换优化方法

```python
# INPUT
relax_method = cg    # 改用共轭梯度
# 或
relax_method = bfgs  # 改用 BFGS
```

### 方案 3: 分步优化

```
1. 粗优化: force_thr = 0.05 eV/Å
2. 精优化: force_thr = 0.01 eV/Å
```

### 方案 4: 检查结构

```python
# 检查原子间距
# 如果原子间距 < 1.0 Å，结构可能不合理
```

---

## 参数调整决策树

```
力不收敛
    │
    ├─ SCF 收敛?
    │   └─ 否 → 先解决 SCF 不收敛
    │
    ├─ 原子间距正常?
    │   └─ 否 → 调整初始结构
    │
    ├─ force_thr 太严?
    │   └─ 是 → 放宽阈值
    │
    └─ 以上都不是
        └─ 更换优化方法 / 分步优化
```

---

## 来源

- [[abacus-module-relax]]: 结构优化模块
- 实际计算经验

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*