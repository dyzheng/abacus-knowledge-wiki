# smearing_method / smearing_sigma

> 展宽方法和参数

---

## 参数规格

### smearing_method

| 属性 | 值 |
|------|-----|
| **类型** | String |
| **可选值** | gauss, gaussian, fd, fermi-dirac, fixed, mp, mp2, mp3, marzari-vanderbilt, cold, mv |
| **默认值** | "gauss" |

> 源码位置：`module_io/read_input_item_elec_stru.cpp` L360-373

### smearing_sigma

| 属性 | 值 |
|------|-----|
| **类型** | Real |
| **范围** | 0.001 - 0.1 |
| **默认值** | 0.015 (Ry) |
| **单位** | Ry |

> 源码位置：`module_parameter/input_parameter.h` L106

---

## 物理意义

展宽用于处理 Fermi 面附近的占据数平滑过渡：

- 金属必须使用展宽
- 展宽值应足够小，避免影响物理结果
- 常见值：0.01-0.02 Ry

---

## 展宽方法

| 方法 | 名称 | 适用场景 |
|------|------|---------|
| **gauss** | Gaussian | 通用，推荐 |
| **mp** | Methfessel-Paxton | 金属，精确积分 |
| **mv** | Marzari-Vanderbilt | 金属，冷展宽 |
| **fd** | Fermi-Dirac | 有限温度 |

---

## 材料类型推荐

| 材料类型 | method | sigma (Ry) |
|----------|--------|-----------|
| **金属** | gauss / mp | 0.01-0.02 |
| **半导体** | gauss | 0.01 |
| **绝缘体** | gauss | 0.01 或不使用 |

---

## 常见问题

### sigma 太大

**症状**:
- 能量偏高
- 占据数异常

**解决方案**:
```
smearing_sigma = 0.01
```

### 金属未使用展宽

**症状**:
- SCF 不收敛
- 能量震荡

**解决方案**:
```
smearing_method = gauss
smearing_sigma = 0.015
```

---

## 来源

- [[abacus-module-parameter]] - 参数定义
- [[abacus-docs-input-main]] - 官方文档

---

## 来源

> **置信度**: INFERRED (0.7)
> **分类**: 参数说明

---


*Created: 2026-04-06*