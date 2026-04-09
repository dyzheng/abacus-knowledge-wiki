# symmetry 参数

> 电荷密度对称化控制 - MD 和 SCF 的关键差异点

---

## 参数定义

| 属性 | 值 |
|------|-----|
| **类型** | string |
| **默认值** | "default" |
| **可选值** | "-1", "0", "1", "default" |

---

## 默认值逻辑

**源码位置**：`read_input_item_system.cpp:145-162`

```cpp
if (para.input.symmetry == "default")
{
    if (gamma_only || calculation == "nscf" || calculation == "get_S"
        || calculation == "get_pchg" || calculation == "get_wf")
    {
        para.input.symmetry = "0";
    }
    else
    {
        para.input.symmetry = "1";  // SCF 默认
    }
}
if (para.input.calculation == "md")
{
    para.input.symmetry = "0";  // MD 强制设为 0
}
```

| 计算类型 | symmetry 实际值 |
|---------|----------------|
| SCF | **1** |
| MD | **0** |
| NSCF | 0 |
| gamma_only | 0 |
| efield | 0 |
| berry_phase | -1 |

---

## 值的含义

| 值 | 含义 | 效果 |
|----|------|------|
| **1** | 启用对称性 | 执行 rho_symmetry，k 点约化 |
| **0** | 禁用对称性 | 不执行 rho_symmetry，k 点不约化 |
| **-1** | 仅禁用 k 点约化 | 特殊用途 |

---

## 对计算的影响

### rho_symmetry 的执行

**源码位置**：`symmetry_rho.cpp:19-43`

```cpp
void Symmetry_rho::begin(...) {
    if (ModuleSymmetry::Symmetry::symm_flag != 1) {
        return;  // symmetry = 0 时直接返回
    }
    // symmetry = 1 时执行：
    real2recip(rho, rhog);    // FFT: 实空间 → 倒空间
    psymmg(rhog);             // 对称化
    recip2real(rhog, rho);    // FFT: 倒空间 → 实空间
}
```

**影响**：
- `symmetry = 1`：rho 被对称化，局域分布改变
- `symmetry = 0`：rho 保持原样

### 对能量的影响

| symmetry | rho 状态 | E_hartree | E_xc |
|----------|---------|-----------|------|
| 1 | 对称化 | 可能略有变化 | **变化** |
| 0 | 原始 | 原始值 | 原始值 |

**关键**：
- `rho_symmetry` 修改 rho 的局域分布
- E_xc 对局域分布敏感
- 导致 MD 和 SCF 的 E_xc 不同

---

## 典型问题

### 问题：MD 和 SCF 的 E_xc 不同

**原因**：
- SCF 默认 `symmetry = 1`，执行 rho_symmetry
- MD 强制 `symmetry = 0`，不执行 rho_symmetry

**解决方案**：
```python
# INPUT 文件
symmetry = 0  # SCF 也关掉对称性
```

---

## 相关代码位置

| 文件 | 功能 |
|------|------|
| `read_input_item_system.cpp` | 参数默认值设置 |
| `symmetry_rho.cpp` | rho 对称化实现 |
| `esolver_ks_lcao.cpp:774-778` | 调用 Symmetry_rho |
| `input_conv.cpp:225` | 设置 symm_flag |

---

*Created: 2026-04-08*
*Issue: MD vs SCF E_xc difference root cause*