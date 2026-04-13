# module_elecstate

> ABACUS 电子态模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_elecstate/ |
| **功能** | 电子态、电荷密度、势能管理 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **module_charge** | 电荷密度 |
| **module_dm** | 密度矩阵 |
| **potentials** | 势能 |

---

## 核心类

### elecstate

电子态类，管理：
- 波函数 ψ
- 占据数
- 费米能级
- 电荷密度 ρ

---

## module_charge

电荷密度管理：

| 功能 | 说明 |
|------|------|
| **初始化** | 从原子叠加或文件读取 |
| **混合** | SCF 迭代中更新 |
| **对称化** | 应用晶体对称性 |
| **输出** | 写入 CHG 文件 |

**关键参数**：
- `init_chg`: 初始电荷密度来源
- `chg_extrap`: 电荷外推方法
- `out_chg`: 输出控制

---

## module_dm

密度矩阵（LCAO 基组）：

| 功能 | 说明 |
|------|------|
| **计算** | 从波函数构建 |
| **混合** | SCF 迭代中更新 |
| **输出** | 写入 DM 文件 |

**关键参数**：
- `out_dm`: 输出密度矩阵
- `out_dm1`: 多 k 点 DM

---

## potentials

势能计算：

| 势能类型 | 文件 |
|---------|------|
| **Hartree** | hartree.cpp |
| **XC** | 从 module_xc |
| **Local PP** | local_pot.cpp |
| **Nonlocal PP** | nonlocal_pot.cpp |

---

## 占据数

### smearing 展宽

```python
# Gauss 展宽
smearing_method = gauss
smearing_sigma = 0.015  # Ry

# Methfessel-Paxton
smearing_method = mp
```

### 固定占据

```python
# INPUT
nelec = 10.0      # 总电子数
ocp = true        # 固定占据
ocp_kb = [...]    # 能级占据
```

---

## 与其他模块的关系

```
module_elecstate
    ↓ 提供电荷密度
module_hamilt_* (构建哈密顿量)
    ↓ 求解
module_hsolver
    ↓ 更新
module_elecstate (更新电荷)
```

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_elecstate` 对应源码 `source_estate`

- 主目录: `source/source_estate/` 或 `source/module_elecstate/`
- 关键文件:
  - `elecstate.h/cpp` - 电子态管理
  - `charge.h/cpp` - 电荷密度

### AST 数据

- `graphify-out/source_estate_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*