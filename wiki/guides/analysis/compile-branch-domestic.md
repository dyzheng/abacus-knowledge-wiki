# 国产硬件编译分支详情

> P1 级知识 — DCU/DSP 国产硬件分支

---

## 一、宏定义树

```
国产加速层
├── __CUDA_ON_DCU (USE_CUDA_ON_DCU=ON)
│   └── CUDA 兼容层
│   └── 可复用 CUDA kernel
├── __DSP (USE_DSP=ON)
│   └── 禁用 LCAO ⚠️
│   └── 禁用 ELPA ⚠️
└── 无国产宏
    └── 标准路径
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束2-3

---

## 二、关键约束

```cmake
# DSP 与 LCAO 互斥
if(USE_DSP)
  set(USE_ELPA OFF)      # ELPA 禁用
  set(ENABLE_LCAO OFF)   # LCAO 禁用 ⚠️
endif()

# DCU 复用 CUDA 路径
# 不需要单独分支代码
```

来源：`wiki/synthesis/build-options-test-coverage.md` 约束2

---

## 三、求解器选择

| 硬件 | 宏条件 | LCAO 支持 | 求解器 |
|------|--------|----------|--------|
| **DCU** | `__CUDA_ON_DCU` | ✅ 支持 | cusolver |
| **DSP** | `__DSP` | ❌ 禁用 | DSP 专用 |

来源：`wiki/synthesis/build-options-test-coverage.md` 约束2 + 求解器表

---

## 四、开发判断

```
场景: 开发 DCU 代码
判断: DCU 复用 CUDA 路径
      → 检查 CUDA 分支即可
      → 无需单独 DCU 分支

场景: 开发 DSP 代码
判断: DSP 禁用 LCAO
      → 只影响 PW 路径
      → 检查 DSP 专用求解器
```

---

## 五、CI 状态

| 配置 | CI 覆盖 | 需手动测试 |
|------|---------|-----------|
| DCU | ❌ 未覆盖 | 国产硬件环境 |
| DSP | ❌ 未覆盖 | 国产硬件环境 |

来源：`wiki/synthesis/ci-workflow-compile-overview.md` Section 四

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P1*
*Confidence: 中（CMake 约束明确，但 CI 未覆盖）*