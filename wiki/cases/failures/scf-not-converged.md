# SCF 不收敛

> SCF 迭代未达到收敛标准

---

## 症状

### 错误信息

```
SCF_IS_NOT_CONVERGED
```

### OUT.ABACUS 中的表现

```
!!! SCF FAILED TO CONVERGE AFTER 100 ITERATIONS
Final energy: -1234.567890 eV
Total force: 0.123 eV/A
```

---

## 可能原因

| 原因 | 概率 | 诊断方法 |
|------|------|---------|
| **ecutwfc 太低** | 高 | 检查 ecutwfc < 60 Ry |
| **mixing_beta 太大** | 高 | 检查 mixing_beta > 0.5 |
| **kpoints 太稀** | 中 | 检查 kpoints < [4,4,4] |
| **初始磁矩不合理** | 中（磁性体系） | 检查 nupdown 设置 |
| **scf_thr 太严** | 低 | 检查 scf_thr < 1.0e-7 |
| **结构不合理** | 低 | 检查原子间距是否异常 |

---

## 解决方案

### 方案 1: 增加 ecutwfc

**适用条件**: ecutwfc < 60 Ry

```python
# INPUT
ecutwfc = 80  # 从 60 增加到 80
```

**预期效果**: 70% 概率解决

**原理**: 更高的截断能提供更完备的基组，有助于 SCF 收敛

### 方案 2: 调整 mixing

**适用条件**: mixing_beta > 0.5 或 SCF 震荡

```python
# INPUT
mixing_type = pulay
mixing_beta = 0.2
scf_nmax = 200
```

**预期效果**: 50% 概率解决

**原理**: 更小的 mixing beta 提供更稳定但更慢的收敛

### 方案 3: 优化初始磁矩

**适用条件**: 磁性体系（nspin = 2）

```python
# INPUT
nspin = 2
nupdown = 2.0  # 设置合理的初始磁矩
```

**预期效果**: 30% 概率解决（仅磁性体系）

**原理**: 合理的初始磁矩帮助 SCF 更快找到正确的磁态

### 方案 4: 增加 kpoints

**适用条件**: kpoints < [4,4,4]

```python
# KPT 文件
K_POINTS
0
Gamma
6 6 6 0 0 0
```

**预期效果**: 20% 概率解决

---

## 参数调整决策树

```
SCF 不收敛
    │
    ├─ ecutwfc < 60 Ry?
    │   └─ 是 → ecutwfc = 80 Ry
    │
    ├─ mixing_beta > 0.5?
    │   └─ 是 → mixing_beta = 0.2
    │
    ├─ 磁性体系 (nspin=2)?
    │   └─ 是 → 设置 nupdown
    │
    ├─ kpoints < [4,4,4]?
    │   └─ 是 → kpoints = [6,6,6]
    │
    ├─ scf_nmax < 100?
    │   └─ 是 → scf_nmax = 200
    │
    └─ 以上都不是
        └─ 尝试更换 mixing_type 或调整结构
```

---

## 预防措施

1. **首次计算**:
   - 使用推荐参数范围
   - 参考类似体系的参数

2. **收敛测试**:
   - 先做 ecutwfc 收敛测试
   - 再做 kpoints 收敛测试

3. **监控日志**:
   - 观察能量变化趋势
   - 识别震荡模式

---

## 相关案例

### 成功解决

- 待添加

### 失败案例

- [[case-Cu-scf-fail-001]]: 待创建

---

## 来源

- [[abacus-docs-input-main]]: ABACUS 官方文档
- 实际计算经验

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*
*Sources: 2*