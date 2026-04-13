# kpoints / kspacing

> K 点采样参数

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | KPT 文件 或 kspacing 参数 |
| **默认值** | 自动生成 |
| **单位** | 无（网格点数）或 Å⁻¹（kspacing） |

---

## 物理意义

K 点采样决定了 Brillouin 区的积分精度：

- kpoints ↑ → 精度 ↑，计算成本 ↑
- 金属需要密集 k 点
- 半导体/绝缘体可用较稀疏 k 点

---

## 设置方式

### 方式 1：KPT 文件

```
K_POINTS
0
Gamma
4 4 4 0 0 0
```

格式说明：
- 第1行：方法（0 = 自动生成）
- 第2行：是否包含 Gamma 点
- 第3行：网格 + 偏移

### 方式 2：kspacing 参数

```python
# INPUT
kspacing = 0.5  # Å^-1
```

自动计算：nk = 2π / (kspacing × a)

---

## 材料类型推荐

| 材料类型 | 推荐网格 | kspacing |
|----------|---------|----------|
| **金属** | [8,8,8] - [12,12,12] | 0.3-0.5 Å⁻¹ |
| **半导体** | [4,4,4] - [6,6,6] | 0.5-0.8 Å⁻¹ |
| **绝缘体** | [2,2,2] - [4,4,4] | 0.8-1.0 Å⁻¹ |
| **表面** | [4,4,1] - [8,8,1] | 视体系 |

---

## 与 ecutwfc 的关系

经验法则：ecutwfc ↑ → kpoints 可适当降低

收敛测试顺序：
1. 固定 kpoints，测试 ecutwfc 收敛
2. 固定 ecutwfc，测试 kpoints 收敛

---

## 常见问题

### K 点太少

**症状**:
- 能量震荡
- 金属收敛困难

**解决方案**:
```
# 增加网格
4 4 4 → 6 6 6
```

### Gamma-only 计算

**适用**:
- 大超胞
- 分子计算

```python
# INPUT
gamma_only = true
```

节省计算时间，但仅适用于 Gamma 点。

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数使用**: `module_cell/klist.cpp`（AST 提取）

### 文档来源

- [[extracted/modules/abacus-module-cell]]] - K 点模块
- [[abacus-docs-input-main]] - 官方文档



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*