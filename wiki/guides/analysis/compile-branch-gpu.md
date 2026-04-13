# GPU 编译分支详情

> P1 级知识 — GPU 加速分支的宏定义与求解器

---

## 一、宏定义树

```
GPU 加速层（互斥）
├── __CUDA (USE_CUDA=ON)
│   ├── __CUSOLVERMP (多 GPU)
│   └── 需要 CPU fallback
├── __ROCM (USE_ROCM=ON)
│   └── AMD GPU
│   └── 与 __CUDA 互斥
└── 无 GPU 宏
    └── CPU 路径
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束3

---

## 二、求解器选择

| 求解器 | 宏条件 | GPU 类型 | 适用场景 |
|--------|--------|---------|---------|
| **cusolver** | `__CUDA` | NVIDIA 单卡 | GPU 加速 |
| **cusolvermp** | `__CUSOLVERMP` | NVIDIA 多卡 | 多 GPU |
| **genelpa** | 无 GPU 宏 | CPU | CPU fallback |
| **lapack** | 无 `__MPI` | CPU | 串行 fallback |

来源：`wiki/sources/abacus-module-hsolver-deep.md` 求解器表

---

## 三、关键约束

```cmake
# CUDA 与 ROCm 互斥
if(USE_CUDA AND USE_ROCM)
  message(FATAL_ERROR "CUDA and ROCm cannot be enabled together")
endif()

# GPU 路径需要 CPU fallback
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束3

---

## 四、代码分支示例

```cpp
// 求解器选择
#ifdef __CUDA
    if (method == "cusolver") {
        DiagoCusolver<T>().diag(...);
    }
#ifdef __CUSOLVERMP
    else if (method == "cusolvermp") {
        DiagoCusolverMP<T>().diag(...);
    }
#endif
#endif

// CPU fallback（必须有）
#ifdef __ELPA
    else if (method == "genelpa") {
        DiagoElpa<T>().diag(...);
    }
#endif
```

来源：`wiki/sources/abacus-module-hsolver-deep.md` 源码选择逻辑

---

## 五、P2 检查点入口

开发 GPU 代码时，加载：`wiki/synthesis/code-check-gpu.md`

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P1*
*Confidence: 高（直接从 CMake + 源码总结）*