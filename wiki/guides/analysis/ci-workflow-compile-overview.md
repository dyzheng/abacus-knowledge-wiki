# CI Workflow 编译配置概览

> P0 级知识 — 开发前必读，判断涉及哪些编译分支

---

## 一、CI Workflow 列表

| Workflow | 编译配置 | 触发频率 |
|----------|---------|---------|
| `test.yml` | MPI + LCAO + OpenMP + ELPA + DeePKS + LibXC + LibRI + PAW | 每个 PR |
| `cuda.yml` | CUDA + MPI + LCAO | 每个 PR |
| `dynamic.yml` | MPI + ASAN + DeePKS + LibXC | 每周日 |
| `coverage.yml` | MPI + 覆盖率 | 每个 PR |

**未覆盖配置**（需手动测试）：
- 串行版（ENABLE_MPI=OFF）
- ROCm
- DCU
- DSP
- PEXSI

来源：`wiki/synthesis/build-options-test-coverage.md` Section 4.1

---

## 二、编译配置层级图

```
                    ┌─────────────────────────────────┐
                    │   P0: 判断开发涉及哪些编译分支   │
                    └─────────────────────────────────┘
                                    ↓
        ┌──────────┬──────────┬──────────┬──────────┐
        │   MPI    │   GPU    │   DCU    │   DSP    │
        │  并行层  │  加速层  │ 国产层1  │ 国产层2  │
        └──────────┴──────────┴──────────┴──────────┘
             ↓          ↓          ↓          ↓
        ┌─────────────────────────────────────────┐
        │   P1: 加载对应分支的宏依赖知识           │
        │   例: GPU → __CUDA, __CUSOLVERMP        │
        │   例: MPI → __MPI, __ELPA               │
        └─────────────────────────────────────────┘
                                    ↓
        ┌─────────────────────────────────────────┐
        │   P2: 加载具体代码检查点                 │
        │   例: __CUDA 分支需要 CPU fallback      │
        │   例: __MPI 调用需要 #ifdef 保护        │
        └─────────────────────────────────────────┘
```

---

## 三、判断流程

**开发前判断**：

```
1. 本次代码改动涉及哪些模块？
   └─→ 查 module 索引（wiki/index.md）

2. 这些模块在哪些编译配置下被调用？
   └─→ 查本表

3. 对应的 CI workflow 是否覆盖？
   └─→ 是 → 该配置已有 CI 测试，风险低
   └─→ 否 → 需手动验证或补充 CI
```

**示例**：

```
场景: 开发 GPU kernel 代码

判断:
1. 模块: module_hamilt_lcao/module_gint
2. 编译配置: CUDA
3. CI 覆盖: cuda.yml ✅
4. 需加载知识:
   - P1: GPU 编译分支 → wiki/sources/abacus-module-hsolver-deep.md 求解器表
   - P2: GPU 检查点 → CPU fallback 是否存在

结论: CUDA 配置有 CI，但需确认 CPU fallback
```

---

## 四、编译配置分支速查

| 分支 | 宏定义 | 依赖关系 | CI 状态 | 检查文档 |
|------|--------|---------|---------|---------|
| **MPI** | `__MPI` | ELPA/DeePKS 依赖 MPI | ✅ test.yml | `wiki/debugging/mpi-debugging.md` |
| **串行** | 无 `__MPI` | 只能用 lapack 求解器 | ❌ 未覆盖 | `wiki/synthesis/build-options-test-coverage.md` 约束1 |
| **GPU(CUDA)** | `__CUDA` | 需要 CPU fallback | ✅ cuda.yml | `wiki/sources/abacus-module-hsolver-deep.md` 求解器表 |
| **GPU(ROCm)** | `__ROCM` | 与 CUDA 互斥 | ❌ 未覆盖 | 同上 |
| **DCU** | `__CUDA_ON_DCU` | CUDA 兼容层 | ❌ 未覆盖 | 同上 |
| **DSP** | `__DSP` | 禁用 LCAO | ❌ 未覆盖 | `wiki/synthesis/build-options-test-coverage.md` 约束2 |
| **ELPA** | `__ELPA` | 依赖 `__MPI` | ✅ test.yml | 同上 约束1 |
| **PEXSI** | `__PEXSI` | 大体系求解器 | ❌ 未覆盖 | `wiki/sources/abacus-module-hsolver-deep.md` 求解器表 |

来源：`wiki/synthesis/build-options-test-coverage.md` Section 1.1 + 约束条件

---

## 五、使用方式

**查询流程**：

```
用户问: CI 测试编译部分的代码 check 点？

Step 1: 加载本页（P0）
        → 判断涉及哪些编译配置
        
Step 2: 根据开发场景选择分支
        例: GPU 开发 → 加载 GPU 分支知识
        
Step 3: 加载 P1/P2 具体检查点
        → 返回精简答案
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Confidence: P0 (直接从 GitHub workflow 总结)*
*Purpose: 开发前判断编译配置覆盖*