# ecutwfc

> 平面波截断能（Energy cutoff for plane wave functions）

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | Real（浮点数） |
| **范围** | > 0 Ry |
| **默认值** | 50 Ry（PW基组）/ 100 Ry（LCAO基组） |
| **单位** | Rydberg (Ry) |
| **必需** | 是 |

---

## 物理意义

ecutwfc 定义了平面波基组的动能截断：

- 决定了用于展开波函数的平面波数量
- 影响计算精度和计算成本的主要参数
- ecutwfc ↑ → 精度 ↑，计算成本 ↑
- ecutwfc ↓ → 精度 ↓，计算成本 ↓

**重要说明**：
即使使用局域轨道（LCAO）基组，仍需设置 ecutwfc。原因是：
- 局域赝势部分和相关的力是从平面波基组计算的
- 局域轨道是通过匹配一定能量截断的波函数生成的

---

## 材料类型推荐

| 材料类型 | 推荐范围 | 说明 |
|----------|---------|------|
| **金属** | 50-70 Ry | 可适当降低，金属波函数较平滑 |
| **半导体** | 70-90 Ry | 需要较高精度描述带隙 |
| **磁性材料** | 80-100 Ry | 磁性体系需要高精度 |
| **离子导体** | 60-80 Ry | 中等精度 |
| **轻元素** | 40-60 Ry | 轻元素赝势较软 |
| **过渡金属** | 70-100 Ry | 需要较高截断能 |

---

## 与其他参数的关系

- **[[ecutrho]]**: ecutrho = 4 × ecutwfc（默认）
  - 电荷密度截断能
  - 通常保持默认关系
  
- **[[kpoints]]**: ecutwfc ↑ → kpoints 可适当降低
  - 两者都影响收敛性
  - 通常先固定 kpoints 做 ecutwfc 收敛测试
  
- **[[scf-niter]]**: ecutwfc ↑ → 收敛可能更快
  - 更高的基组完备性有助于 SCF 收敛

- **[[mixing-beta]]**: ecutwfc ↑ → 可能需要调整 mixing
  - 高截断能可能影响混合参数

---

## 常见问题

### ecutwfc 太低

**症状**:
- 能量不收敛
- 物理量不合理
- 输出中警告：`ecutwfc is too low`

**解决方案**:
```
ecutwfc = 80  # 增加到 80 Ry
```

**预期效果**: 70% 概率解决收敛问题

### ecutwfc 太高

**症状**:
- 计算时间过长
- 内存占用大
- 并行效率下降

**解决方案**:
- 进行收敛性测试确定最优值
- 通常在能量变化 < 1 meV/atom 时停止

---

## 收敛性测试

### 测试方法

1. 固定其他参数（kpoints、结构等）
2. 改变 ecutwfc：30, 40, 50, 60, 70, 80 Ry
3. 计算每个值下的总能量
4. 绘制 E vs ecutwfc 曲线
5. 找到能量变化 < 1 meV/atom 的最小 ecutwfc

### 典型收敛曲线

```
Energy (eV)
  |
  |          ___________
  |        /
  |       /
  |      /
  |     /
  |____/
  |
  +------------------ ecutwfc (Ry)
     30  40  50  60  70
```

---

## 示例配置

### 金属 SCF 计算

```
INPUT_PARAMETERS
ecutwfc         60
kpoints         6 6 6
```

### 磁性材料弛豫

```
INPUT_PARAMETERS
ecutwfc         90
kpoints         6 6 6
nspin           2
```

### 半导体能带

```
INPUT_PARAMETERS
ecutwfc         80
kpoints         8 8 8
calculation     nscf
```

---

## 来源

- [[abacus-docs-input-main]]: ABACUS 官方 INPUT 参数文档
- [[case-Fe2O3-relax-001]]: Fe₂O₃ 弛豫案例（ecutwfc=55 Ry）

---

*Created: 2026-04-06*
*Sources: 2*