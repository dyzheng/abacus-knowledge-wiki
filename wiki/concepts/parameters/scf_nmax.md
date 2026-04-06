# scf_nmax

> SCF 最大迭代次数（Maximum SCF iterations）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Integer（整数） |
| **范围** | 1 - 1000+ |
| **默认值** | 100 |
| **单位** | 无（迭代次数） |
| **别名** | scf-niter（旧版） |

---

## 物理意义

scf_nmax 定义了自洽场（SCF）迭代的最大次数：

- 防止 SCF 不收敛时无限循环
- 达到最大次数仍未收敛 → 计算失败
- 影响 SCF 是否能充分收敛

**SCF 收敛条件**：
```
|E_n - E_{n-1}| < scf_thr（默认 1.0e-6 eV）
```

---

## 材料类型推荐

| 材料类型 | 推荐值 | 说明 |
|----------|--------|------|
| **简单金属** | 50-100 | 容易收敛 |
| **半导体** | 100-150 | 中等难度 |
| **磁性材料** | 150-200 | 收敛困难 |
| **复杂体系** | 200-300 | 可能需要更多迭代 |
| **表面/界面** | 150-200 | 收敛较慢 |

---

## 与其他参数的关系

- **[[scf_thr]]**: 收敛阈值
  - scf_thr ↓ → 需要更多迭代
  - 典型值：1.0e-6 eV（标准）/ 1.0e-7 eV（高精度）

- **[[mixing-beta]]**: 混合参数
  - mixing-beta 太大 → 震荡 → 需要更多迭代
  - mixing-beta 太小 → 收敛慢 → 需要更多迭代

- **[[mixing_type]]**: 混合方法
  - broyden: 通常收敛快
  - pulay: 复杂体系更好
  - plain: 简单但慢

---

## 常见问题

### SCF 未收敛就停止

**症状**:
```
SCF_IS_NOT_CONVERGED
```

**原因**:
- scf_nmax 太小
- 收敛困难

**解决方案**:

```
# 方案1: 增加迭代次数
scf_nmax          200

# 方案2: 调整混合参数
mixing_beta       0.2
mixing_type       pulay

# 方案3: 放宽收敛阈值（粗略计算）
scf_thr           1.0e-5
```

### 收敛太慢

**症状**:
- 每次迭代能量变化小
- 需要 > 100 次迭代

**解决方案**:
```
# 改进混合方法
mixing_type       broyden
mixing_beta       0.3

# 或使用 Kerker 预处理
mixing_gg0        1.0
```

---

## 迭代次数决策

### 正常收敛

```
Iteration    Energy (eV)      Delta E
    1        -1234.567890     
    2        -1234.890123     -0.322233
    3        -1234.901234     -0.011111
   ...
   50        -1234.987654     -0.000001  ✅ 收敛
```

### 未收敛

```
Iteration    Energy (eV)      Delta E
    1        -1234.567890     
    2        -1234.890123     -0.322233
   ...
  100        -1234.987654     -0.001234  ❌ 未收敛
```

---

## 示例配置

### 标准 SCF

```
INPUT_PARAMETERS
scf_nmax         100
scf_thr          1.0e-6
```

### 磁性材料

```
INPUT_PARAMETERS
scf_nmax         200
scf_thr          1.0e-6
nspin            2
mixing_beta      0.2
```

### 高精度计算

```
INPUT_PARAMETERS
scf_nmax         300
scf_thr          1.0e-7
```

---

## 来源

- [[abacus-docs-input-main]]: ABACUS 官方 INPUT 参数文档
- [[case-Fe2O3-relax-001]]: Fe₂O₃ 弛豫案例（scf_nmax=200）

---

*Created: 2026-04-06*
*Sources: 2*