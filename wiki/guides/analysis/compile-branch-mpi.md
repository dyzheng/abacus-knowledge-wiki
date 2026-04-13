# MPI 编译分支详情

> P1 级知识 — MPI 并行分支的宏依赖与求解器选择

---

## 一、宏定义树

```
__MPI (ENABLE_MPI=ON)
    ├── __ELPA (USE_ELPA=ON) ← 依赖 __MPI
    ├── __DEEPKS (ENABLE_DEEPKS=ON) ← 依赖 __MPI
    └── 无 __MPI 时
        └── 只能用 lapack 求解器
        └── ELPA/DeePKS 禁用
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束1

---

## 二、求解器选择

| 求解器 | 宏条件 | MPI 必需 | 适用场景 |
|--------|--------|---------|---------|
| **genelpa** | `__ELPA` | ✅ 必需 | 通用最快 |
| **scalapack_gvx** | `__MPI` | ✅ 必需 | 标准 MPI |
| **lapack** | 无 `__MPI` | ❌ 禁止 | 串行版本 |
| **pexsi** | `__PEXSI` | ✅ 必需 | 大体系 |

来源：`wiki/sources/abacus-module-hsolver-deep.md` 求解器表

---

## 三、关键约束

```cmake
# CMake 约束
if(NOT ENABLE_MPI)
  set(USE_ELPA OFF)      # ELPA 依赖 MPI
  set(ENABLE_DEEPKS OFF) # DeePKS 依赖 MPI
endif()
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束1

---

## 四、代码分支示例

```cpp
// 求解器选择逻辑
#ifdef __MPI
    if (method == "scalapack_gvx") {
        DiagoScalapack<T>().diag(...);
    }
#ifdef __ELPA
    else if (method == "genelpa") {
        DiagoElpa<T>().diag(...);
    }
#endif
#endif

// 串行版 fallback
    if (method == "lapack") {
        DiagoLapack<T>().diag(...);
    }
```

来源：`wiki/sources/abacus-module-hsolver-deep.md` 源码选择逻辑

---

## 五、P2 检查点入口

开发 MPI 代码时，加载：`wiki/synthesis/code-check-mpi.md`

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P1*
*Confidence: 高（直接从 CMake + 源码总结）*