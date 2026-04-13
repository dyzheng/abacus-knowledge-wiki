# mixing_beta

> SCF 电荷密度混合参数（Mixing parameter for charge density）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real（浮点数） |
| **范围** | 0.0 - 1.0 |
| **默认值** | 自动（见下表） |
| **单位** | 无 |

### 默认值（源码定义）

根据 `module_io/read_input_item_elec_stru.cpp` L380-397：

| nspin | mixing_beta | mixing_beta_mag | mixing_gg0_mag |
|-------|-------------|-----------------|----------------|
| **1** | 0.8 | - | - |
| **2** | 0.4 | 1.6 | 0.0 |
| **4** | 0.4 | 1.6 | 0.0 |

> 注意：mixing_beta < 0 时触发自动设置

---

## 物理意义

mixing_beta 控制新旧电荷密度的混合比例：

```
ρ_new = β × ρ_out + (1-β) × ρ_old
```

- β 大（如 0.7）→ 快速更新 → 可能震荡
- β 小（如 0.1）→ 慢速更新 → 稳定但慢

---

## 材料类型推荐

| 材料类型 | 推荐值 | 说明 |
|----------|--------|------|
| **简单金属** | 0.5-0.7 | 容易收敛，可用大 β |
| **半导体** | 0.3-0.5 | 中等难度 |
| **磁性材料** | 0.1-0.3 | 收敛困难，小 β |
| **复杂体系** | 0.1-0.2 | 小 β 保证稳定性 |
| **表面/界面** | 0.2-0.4 | 中等 β |

---

## 与其他参数的关系

- **[[mixing_type]]**: 混合方法
  - broyden: β 可稍大
  - pulay: β 适中
  - plain: β 需小

- **[[extracted/parameters/scf_nmax]]]**: β 小 → 需要更多迭代

- **[[extracted/parameters/ecutwfc]]]**: 高截断能可能需要调整 β

---

## 常见问题

### SCF 震荡

**症状**:
- 能量上下波动
- 无法收敛

**解决方案**:
```
mixing_beta       0.2
mixing_type       pulay
```

### 收敛太慢

**症状**:
- 每步变化很小
- 需要很多迭代

**解决方案**:
```
mixing_beta       0.4
mixing_type       broyden
```

---

## 示例配置

### 磁性材料

```
INPUT_PARAMETERS
mixing_type      broyden
mixing_beta      0.2
scf_nmax         200
nspin            2
```

### 简单金属

```
INPUT_PARAMETERS
mixing_type      broyden
mixing_beta      0.5
scf_nmax         100
```

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **默认值设置**: `module_io/read_input_item_elec_stru.cpp` L380-397（AST 提取）

### 文档来源

- [[abacus-docs-input-main]]: ABACUS 官方 INPUT 参数文档
- [[case-Fe2O3-relax-001]]: Fe₂O₃ 弛豫案例（mixing_beta=0.4）



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*
*Sources: 2*