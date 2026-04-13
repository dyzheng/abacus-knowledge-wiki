# module_hamilt_lcao

> ABACUS LCAO 哈密顿量模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_lcao/ |
| **功能** | 局域轨道基组哈密顿量 |
| **重要性** | ⭐⭐⭐⭐ |

---

## 子模块

| 子模块 | 功能 |
|--------|------|
| **hamilt_lcaodft** | 标准 LCAO DFT |
| **module_deepks** | DeePKS 机器学习 |
| **module_dftu** | DFT+U |
| **module_gint** | 网格积分 |
| **module_hcontainer** | 哈密顿量容器 |
| **module_deltaspin** | 非共线自旋约束 |
| **module_tddft** | 时间依赖 DFT |

---

## hamilt_lcaodft

标准 LCAO DFT 哈密顿量：

### 矩阵元计算

| 矩阵 | 说明 |
|------|------|
| **H(k)** | 哈密顿矩阵 |
| **S(k)** | 重叠矩阵 |
| **T** | 动能矩阵 |
| **Vnl** | 非局域势矩阵 |

### 核心文件

| 文件 | 功能 |
|------|------|
| **hamilt_lcao.cpp** | LCAO 哈密顿量主类 |
| **operator_lcao.cpp** | 算符 |
| **dm_2d.cpp** | 2D 密度矩阵 |

---

## module_deepks

DeePKS 机器学习修正：

### 功能

- 从机器学习模型计算 V_delta
- 训练数据和标签输出
- 支持能量和力标签

### 关键参数

```python
# INPUT
deepks_scf = true        # 启用 DeePKS
deepks_model = model.pt # 模型文件
deepks_out_labels = true # 输出标签
```

---

## module_dftu

DFT+U 强关联修正：

### 功能

- 处理 d/f 电子强关联
- 支持 LDA+U, PBE+U
- 支持自旋极化

### 关键参数

```python
# INPUT
dft_plus_u = true
hubbard_u = Fe 4.0  # eV
```

---

## module_gint

网格积分：

### 功能

- 实空间积分
- 电荷密度计算
- 力计算

### 关键参数

```python
# INPUT
bx, by, bz = 2  # 网格划分
```

---

## module_hcontainer

哈密顿量容器：

### 功能

- 存储 H(R) 矩阵
- 稀疏矩阵优化
- 并行分发

---

## 关键参数

| 参数 | 说明 |
|------|------|
| **lcao_ecut** | LCAO 截断能 |
| **lcao_dk** | k 点间隔 |
| **lcao_dr** | r 点间隔 |
| **lcao_rmax** | 最大 r |
| **search_radius** | 搜索半径 |
| **search_pbc** | 周期性搜索 |

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_hamilt_lcao` 对应源码 `source_lcao`

- 主目录: `source/source_lcao/` 或 `source/module_hamilt_lcao/`
- 关键文件:
  - `hamilt_lcao.h/cpp` - LCAO 哈密顿量
  - `operator_lcao.h/cpp` - 算符

### AST 数据

- `graphify-out/source_lcao_ast.json` (EXTRACTED)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-06*