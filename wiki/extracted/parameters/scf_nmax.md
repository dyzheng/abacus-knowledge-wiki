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

> **置信度标签**: 来源标注遵循三级置信度系统（见 [[schema/AGENTS.md]]）

### 确定性关系（EXTRACTED, 1.0）

- **[[scf_thr]]** (EXTRACTED, 1.0)
  - 关系：收敛阈值配对使用
  - 来源：module_parameter/input_parameter.h（AST 提取）
  - 物理意义：定义 SCF 收敛条件

### 推断关系（INFERRED, 0.7-0.9）

- **[[extracted/parameters/mixing_beta]]]** (INFERRED, 0.8)
  - 推断：mixing_beta 太大 → 震荡 → 需要更多迭代
  - 推断：mixing_beta 太小 → 收敛慢 → 需要更多迭代
  - 建议：根据体系调整，典型值 0.2-0.4

- **[[mixing_type]]** (INFERRED, 0.7)
  - 推断：不同混合方法影响收敛速度
  - 经验：broyden 通常快，pulay 对复杂体系更好
  - 建议：收敛困难时尝试不同方法

- **[[extracted/parameters/ecutwfc]]]** (INFERRED, 0.7)
  - 推断：ecutwfc ↑ → 基组完备性 ↑ → 收敛可能更快
  - 注意：取决于体系特性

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

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数解析**: `module_parameter/parameter.cpp`（AST 提取）
- **参数使用**: `module_esolver`（ESolver_KS::iter_count）（AST 提取）

### 文档来源

- [[abacus-docs-input-main]]: ABACUS 官方 INPUT 参数文档
- [[case-Fe2O3-relax-001]]: Fe₂O₃ 弛豫案例（scf_nmax=200）

### AST 数据位置

- `graphify-out/abacus_ast_v2.json` - 完整 AST 数据（1655 nodes）
- `wiki/data/ast-extraction-summary.md` - 提取摘要



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*
*Sources: 2*