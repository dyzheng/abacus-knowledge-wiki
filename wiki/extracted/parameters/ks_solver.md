# ks_solver

> Kohn-Sham 求解器类型

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | String |
| **可选值** | cg, dav, genelpa, elpa, scalapack, cusolver, cusolvermp |
| **默认值** | "cg" (LCAO), "cg" (PW) |

> 源码位置：`module_parameter/input_parameter.h`（AST 提取）

---

## 求解器类型

| 类型 | 说明 | 适用场景 |
|------|------|---------|
| **cg** | 共轭梯度 | 通用，默认 |
| **dav** | Davidson | 大体系，更快 |
| **genelpa** | ELPA | 大规模并行 |
| **elpa** | ELPA (旧接口) | 并行 |
| **scalapack** | ScaLAPACK | MPI 并行 |
| **cusolver** | CUDA Solver | GPU |
| **cusolvermp** | CUDA Solver MP | GPU 多进程 |

---

## 来源

### AST 源码追溯（EXTRACTED, 1.0）

- **参数定义**: `module_parameter/input_parameter.h`（AST 提取）
- **参数检查**: `module_io/read_input_item_elec_stru.cpp`（AST 提取）



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-13*