# nspin

> 自旋极化设置（Spin polarization）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Integer |
| **可选值** | 1, 2, 4 |
| **默认值** | 1 |
| **单位** | 无 |

> 源码位置：`module_io/read_input_item_elec_stru.cpp` L308-323

---

## 物理意义

nspin 定义自旋处理方式：

| nspin | 含义 | 适用场景 |
|-------|------|---------|
| **1** | 自旋非极化 | 非磁性材料 |
| **2** | 自旋极化（collinear） | 磁性材料、铁磁/反铁磁 |
| **4** | 非共线自旋（noncollinear） | 自旋螺旋、复杂磁性 |

---

## 自动设置规则

源码中 nspin 会根据其他参数自动调整：

```cpp
// L313-317
if (para.input.noncolin || para.input.lspinorb)
{
    para.input.nspin = 4;
}
```

即：
- `noncolin = true` → nspin = 4
- `lspinorb = true` → nspin = 4（自旋轨道耦合）

---

## 与 mixing_beta 的关系

nspin 影响 mixing_beta 的默认值（源码 L380-397）：

| nspin | mixing_beta 默认值 | mixing_beta_mag 默认值 |
|-------|-------------------|----------------------|
| **1** | 0.8 | - |
| **2** | 0.4 | 1.6 |
| **4** | 0.4 | 1.6 |

---

## 材料类型推荐

| 材料类型 | nspin | 说明 |
|----------|-------|------|
| **非磁性金属** | 1 | Cu, Al, Au 等 |
| **半导体** | 1 | Si, GaAs 等 |
| **铁磁材料** | 2 | Fe, Co, Ni |
| **反铁磁材料** | 2 | Fe₂O₃, NiO |
| **自旋螺旋** | 4 | 复杂磁性结构 |
| **SOC 计算** | 4 | 重元素体系 |

---

## 常见问题

### 磁性材料使用 nspin=1

**症状**:
- 能量偏高
- 磁矩为零
- 与实验不符

**解决方案**:
```
nspin           2
```

### nspin 与 noncolin 冲突

**症状**:
```
WARNING: nspin reset to 4 due to noncolin
```

**原因**: noncolin 会强制设置 nspin=4

**解决方案**:
- 让程序自动设置即可
- 不要手动指定 nspin=2 与 noncolin=true

---

## 示例配置

### 铁磁材料

```
INPUT_PARAMETERS
nspin           2
mixing_beta     0.4
mixing_beta_mag 1.6
```

### SOC 计算

```
INPUT_PARAMETERS
lspinorb        true
noncolin        true
# nspin 自动设置为 4
```

### 反铁磁材料

```
INPUT_PARAMETERS
nspin           2
# 需要在 STRU 中设置初始磁矩方向
```

---

## 源码检查逻辑

```cpp
// L319-323
if (para.input.nspin != 1 && para.input.nspin != 2 && para.input.nspin != 4)
{
    ModuleBase::WARNING_QUIT("ReadInput", "nspin should be 1, 2 or 4.");
}
```

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数检查**: `module_io/read_input_item_elec_stru.cpp` L308-323（AST 提取）

### 文档来源

- [[abacus-source-input-parameter-h]] - 参数定义
- [[abacus-source-read-input-item-elec-stru]] - 读取和检查逻辑



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Sources: ABACUS source code*