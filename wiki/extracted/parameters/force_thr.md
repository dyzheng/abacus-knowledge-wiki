# force_thr / force_thr_ev

> 力收敛阈值（Force convergence threshold）

---

## 参数规格

### force_thr

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **默认值** | 1.0e-3 |
| **单位** | Ry/Bohr |

### force_thr_ev

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **默认值** | 0.0257（自动换算） |
| **单位** | eV/Å |

> 源码位置：`module_io/read_input_item_relax.cpp` L88-110

---

## 单位换算

源码中的换算公式：

```cpp
// L98-99
para.input.force_thr_ev = para.input.force_thr * 13.6058 / 0.529177;
```

即：
- 1 Ry/Bohr = 25.7 eV/Å
- 1.0e-3 Ry/Bohr ≈ 0.0257 eV/Å

---

## 物理意义

力阈值定义了结构优化的收敛标准：

- 最大原子力 < force_thr → 弛豫收敛
- 影响弛豫精度和迭代次数

---

## 默认值设置逻辑

源码 L92-106：

```cpp
if (para.input.force_thr == -1 && para.input.force_thr_ev == -1)
{
    para.input.force_thr = 1.0e-3; // default value
    para.input.force_thr_ev = para.input.force_thr * 13.6058 / 0.529177;
}
else if (para.input.force_thr == -1 && para.input.force_thr_ev != -1)
{
    para.input.force_thr = para.input.force_thr_ev / 13.6058 * 0.529177;
}
else
{
    // if both are set, use force_thr
    para.input.force_thr_ev = para.input.force_thr * 13.6058 / 0.529177;
}
```

---

## 推荐值

| 计算精度 | force_thr_ev (eV/Å) | 说明 |
|----------|---------------------|------|
| **粗略** | 0.05 | 快速预弛豫 |
| **标准** | 0.01（默认） | 一般计算 |
| **高精度** | 0.001 | 精确结构 |
| **超高精度** | 0.0001 | 能量精确计算 |

---

## 常见问题

### 力无法收敛

**症状**:
- 弛豫步数超过 relax_nmax
- 力仍在阈值之上

**解决方案**:
```
# 放宽阈值（粗略计算）
force_thr_ev       0.05

# 或增加弛豫步数
relax_nmax         100
```

### 弛豫后能量异常

**症状**:
- 弛豫后能量比初始高
- 结构不合理

**解决方案**:
- 检查初始结构合理性
- 使用更严格的阈值重新弛豫

---

## 示例配置

### 标准弛豫

```
INPUT_PARAMETERS
calculation       relax
force_thr_ev      0.01
relax_nmax        50
```

### 高精度弛豫

```
INPUT_PARAMETERS
calculation       relax
force_thr_ev      0.001
relax_nmax        100
```

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数解析**: `module_io/read_input_item_relax.cpp`（AST 提取）

### 文档来源

- [[abacus-source-read-input-item-relax]] - 参数定义和检查逻辑



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Sources: ABACUS source code*