# module_hamilt_general

> ABACUS 通用哈密顿量模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_general/ |
| **功能** | 通用哈密顿量组件 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **module_xc** | 交换相关泛函 |
| **module_vdw** | 范德华修正 |
| **module_ewald** | Ewald 求和 |
| **module_surchem** | 溶剂模型 |

---

## module_xc

交换相关泛函：

### 支持的泛函

| 类型 | 泛函 |
|------|------|
| **LDA** | PZ, PW, HL |
| **GGA** | PBE, PW91, BLYP |
| **meta-GGA** | SCAN, TPSS |
| **Hybrid** | HSE06, PBE0 |
| **DFT+U** | +U 修正 |

### 关键参数

```python
# INPUT
dft_functional = pbe
```

### +U 参数

```python
# INPUT
dft_plus_u = true
hubbard_u = Fe 4.0  # eV
```

---

## module_vdw

范德华修正：

### 支持的方法

| 方法 | 参数值 | 说明 |
|------|--------|------|
| **DFT-D2** | d2 | Grimme D2 |
| **DFT-D3** | d3_0 | Grimme D3 |
| **DFT-D3(BJ)** | d3_bj | Becke-Johnson 阻尼 |

### 关键参数

```python
# INPUT
vdw_method = d3_bj
vdw_s6 = 1.0
vdw_s8 = 0.7875
```

---

## module_ewald

Ewald 求和计算离子-离子相互作用：

- 处理长程库仑相互作用
- 计算能量和力
- 自动应用于带电体系

---

## module_surchem

隐式溶剂模型：

### 方法

- **类液体模型**
- **介电连续模型**

### 关键参数

```python
# INPUT
imp_solvent = true
eb_k = 80.0    # 介电常数
tau = 1.0e-4   # 收敛参数
```

---

## 与其他模块的关系

```
module_hamilt_general
    ├── module_xc → 交换相关
    ├── module_vdw → 范德华
    ├── module_ewald → Ewald
    └── module_surchem → 溶剂

    ↓ 组装
module_hamilt_pw / module_hamilt_lcao
```

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_hamilt_general` 对应源码 `source_hamilt`

- 主目录: `source/source_hamilt/module_hamilt_general/` 或 `source/module_hamilt_general/`
- 关键文件:
  - `xc.h/cpp` - 交换相关泛函
  - `vdw.h/cpp` - 范德华修正

### AST 数据

- `graphify-out/source_hamilt_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*