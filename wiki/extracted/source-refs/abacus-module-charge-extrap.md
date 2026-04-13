# module_charge_extrap

> 电荷外推模块 - MD/Relax计算中电荷密度的预测

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_elecstate/module_charge/ |
| **功能** | 根据离子位置变化外推电荷密度 |
| **重要性** | ⭐⭐⭐⭐⭐（MD计算关键）|

---

## 核心功能

### 外推原理

当离子位置更新后，电荷密度也应该相应变化。电荷外推根据：
- 当前离子位置
- 上一步离子位置
- 上一步电荷密度

预测当前步的初始电荷密度，减少SCF迭代次数。

### 关键函数

```cpp
// esolver_ks_lcao.cpp:51-58
if (ucell.ionic_position_updated)
{
    this->CE.update_all_dis(ucell);       // 更新位移
    this->CE.extrapolate_charge(...);     // 执行外推
}
```

---

## 触发机制

### ionic_position_updated 标记

**初始化**：默认为 `false`

**设置为 true 的位置**：

| 模块 | 文件 | 行号 | 触发时机 |
|------|------|------|---------|
| MD | md_base.cpp | 67 | setup() 结束后 |
| Relax | relax.cpp | 490 | 每个relax step |
| Relax Old | bfgs.cpp | 39 | 每个relax step |

**重置为 false 的位置**：

| 模块 | 文件 | 行号 | 触发时机 |
|------|------|------|---------|
| Relax Old | relax_old.cpp | 36 | relax step 开始 |

---

## 外推方法

### 支持的外推类型（chg_extrap 参数）

| 方法 | 值 | 说明 |
|------|-----|------|
| **None** | none | 不外推，使用上一步电荷 |
| **Atomic** | atomic | 原子电荷重新叠加 |
| **First-order** | first-order | 线性外推 |
| **Second-order** | second-order | 二阶外推 |

### 外推公式

**First-order**:
$$\rho_{\text{new}}(\mathbf{r}) \approx \rho_{\text{old}}(\mathbf{r} - \Delta\mathbf{r})$$

**Second-order**:
$$\rho_{\text{new}}(\mathbf{r}) \approx 2\rho_{\text{old}}(\mathbf{r} - \Delta\mathbf{r}) - \rho_{\text{old-2}}(\mathbf{r} - 2\Delta\mathbf{r})$$

---

## 对能量计算的影响

### E_xc 差异的根源

**关键发现**：

$$E_{xc}[\rho]$$ 依赖于电荷密度 $\rho$

**外推前**：
- 电荷密度 = 上一步SCF收敛电荷

**外推后**：
- 电荷密度 = 外推预测电荷 ≠ 上一步收敛电荷

**这导致**：
- E_xc 计算起点不同
- 即使SCF收敛到相同能量，中间迭代过程能量不同

---

## 调试建议

### 检查外推状态

```cpp
// 在 before_scf() 中
std::cout << "ionic_position_updated: " << ucell.ionic_position_updated << std::endl;
std::cout << "chg_extrap: " << PARAM.inp.chg_extrap << std::endl;

// 在外推前后
double rho_sum_before = accumulate_charge(pelec->charge);
CE.extrapolate_charge(...);
double rho_sum_after = accumulate_charge(pelec->charge);
std::cout << "rho sum: " << rho_sum_before << " → " << rho_sum_after << std::endl;
```

### 检查E_xc变化

```cpp
// 在 update_pot() 后
std::cout << "etxc: " << *(this->pelec->pot->etxc_) * Ry_to_eV << " eV" << std::endl;
```

---

## 与其他模块的关系

```
MD/Relax Step
    ↓
ionic_position_updated = true
    ↓
before_scf()
    ↓
Charge_Extrapolation::extrapolate_charge()
    ↓
charge->rho 被修改
    ↓
pot->update_from_charge(chg) → 计算新势能 V_xc
    ↓
E_xc = etxc 从新电荷计算
```

---

## 常见问题

### Q1: 为什么MD计算第二个电子步E_xc不同？

**原因**：
- 第一个电子步使用原子叠加电荷
- 第二个电子步使用混合后电荷
- 如果MD和SCF的电荷状态不同（可能因外推），E_xc不同

### Q2: 如何禁用电荷外推？

```python
# INPUT
chg_extrap = none
```

### Q3: 外推对收敛速度的影响？

- **启用外推**：初始电荷更接近收敛状态 → SCF迭代更少
- **禁用外推**：初始电荷偏离 → SCF迭代更多

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `charge_extrapolation.h` | 外推类定义 |
| `charge_extrapolation.cpp` | 外推实现 |
| `esolver_ks_lcao.cpp` | 外推触发 |
| `esolver_fp.cpp` | CE初始化 |

---

## 来源

### 源码位置

- 主目录: `source/module_elecstate/module_charge/`
- 关键文件:
  - `charge_extrapolation.h/cpp` - 外推类定义和实现
  - `esolver_ks_lcao.cpp` - 外推触发逻辑

### AST 数据

- `graphify-out/module_elecstate_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-08*
*Issue: MD vs SCF energy difference*
*Sources: ABACUS source code*