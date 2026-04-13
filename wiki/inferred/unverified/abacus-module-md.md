# module_md

> ABACUS 分子动力学模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_md/ |
| **功能** | 分子动力学模拟 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 核心功能

### 支持的 MD 类型

| 类型 | 参数值 | 说明 |
|------|--------|------|
| **NVE** | nve | 微正则系综 |
| **NVT** | nvt | 正则系综 |
| **NPT** | npt | 等温等压系综 |
| **MSST** | msst | 冲击波模拟 |

---

## 关键参数

### 基本参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **md_type** | nvt | MD 类型 |
| **md_nstep** | 10 | MD 步数 |
| **md_dt** | 1.0 | 时间步长（fs） |
| **md_tfirst** | 300 | 初始温度（K） |
| **md_tlast** | 300 | 最终温度（K） |

### 控温参数

| 参数 | 说明 |
|------|------|
| **md_thermostat** | 控温方法 |
| **md_tfreq** | 控温频率 |
| **md_tchain** | 控温链长度 |

### 控压参数

| 参数 | 说明 |
|------|------|
| **md_pmode** | 控压模式 |
| **md_pcouple** | 压力耦合 |
| **md_pfirst** | 初始压力 |
| **md_plast** | 最终压力 |

---

## 控温方法

| 方法 | 参数值 | 说明 |
|------|--------|------|
| **Nose-Hoover** | nh | 标准 |
| **Langevin** | langevin | 随机 |
| **Anderson** | anderson | 随机碰撞 |

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **md_base.cpp** | MD 基类 |
| **md_func.cpp** | MD 工具函数 |
| **fire.cpp** | FIRE 优化 |
| **langevin.cpp** | Langevin 控温 |
| **msst.cpp** | MSST 冲击波 |

---

## 输出文件

| 文件 | 内容 |
|------|------|
| **MD_dump** | 轨迹 |
| **Position_*.txt** | 原子位置 |
| **Velocity_*.txt** | 原子速度 |
| **Force_*.txt** | 原子力 |

---

## 使用示例

### NVT 分子动力学

```python
# INPUT
calculation = md
md_type = nvt
md_nstep = 1000
md_dt = 1.0
md_tfirst = 300
md_thermostat = nh
```

### 结构优化（FIRE）

```python
# INPUT
calculation = md
md_type = fire
md_nstep = 500
md_dt = 1.0
```

---

## 与其他模块的关系

```
module_md
    ↓ 每步调用
module_esolver (SCF 计算)
    ↓ 更新位置
module_cell
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*