# module_basis

> ABACUS 基组模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_basis/ |
| **功能** | 基组定义和管理 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 | 相关参数 |
|--------|------|---------|
| **module_pw** | 平面波基组 | basis_type = pw |
| **module_ao** | 原子轨道基组 | basis_type = lcao |
| **module_nao** | 数值原子轨道 | LCAO 专用 |

---

## basis_type 参数

| 值 | 说明 | 特点 |
|---|------|------|
| **pw** | 平面波 | 精确，计算量大 |
| **lcao** | 局域原子轨道 | 快速，适合大体系 |

---

## module_pw 子模块

平面波基组相关：

| 文件 | 功能 |
|------|------|
| fft.h | FFT 变换 |
| pw_basis.h | 平面波基组定义 |
| wf_basis.h | 波函数基组 |

**关键参数**：
- `ecutwfc`: 波函数截断能
- `ecutrho`: 电荷密度截断能
- `nx, ny, nz`: FFT 网格

---

## module_ao 子模块

原子轨道基组相关：

| 文件 | 功能 |
|------|------|
| orbital_elec_config.h | 轨道电子构型 |
| parallel_orbitals.h | 轨道并行 |
| read_orb.h | 读取轨道文件 |

**关键参数**：
- `lmaxmax`: 最大 l 通道
- `lcao_ecut`: LCAO 截断能
- `lcao_dk, lcao_dr, lcao_rmax`: 积分参数

---

## module_nao 子模块

数值原子轨道：

| 文件 | 功能 |
|------|------|
| numerical_basis.cpp | 数值基组 |
| bessel_basis.cpp | Bessel 基组 |

**关键参数**：
- `bessel_nao_ecut`: Bessel 基组截断能
- `bessel_nao_rcuts`: 截断半径
- `bessel_nao_tolerence`: 容差

---

## 与其他模块的关系

```
module_basis
    ↓ 提供基组
module_hamilt_pw (PW 哈密顿量)
module_hamilt_lcao (LCAO 哈密顿量)
    ↓ 求解
module_hsolver
```

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_basis` 对应源码 `source_basis`

- 主目录: `source/source_basis/` 或 `source/module_basis/`
- 关键文件:
  - `pw_basis.h/cpp` - 平面波基组
  - `ao_basis.h/cpp` - 原子轨道基组

### AST 数据

- `graphify-out/source_basis_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*