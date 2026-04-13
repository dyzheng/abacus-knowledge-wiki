# GPU 代码检查清单

> P2 级知识 — GPU 代码开发时的具体检查点

---

## 一、编译兼容性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 1 | GPU 分支有 CPU fallback 路径 | `wiki/sources/abacus-module-hsolver-deep.md` 求解器表 |
| 2 | `__CUDA` 与 `__ROCM` 互斥检查 | `wiki/synthesis/build-options-test-coverage.md` 约束3 |
| 3 | GPU kernel 有 CPU 实现备用 | `wiki/synthesis/code-level-optimization.md` Section 3.3 |

---

## 二、求解器选择检查

| # | 检查点 | 来源 |
|---|-------|------|
| 4 | `__CUDA` 分支有 `cusolver` | `wiki/sources/abacus-module-hsolver-deep.md` 求解器表 |
| 5 | 无 GPU 时 fallback 到 `genelpa` 或 `lapack` | 同上 |

---

## 三、常见错误模式

```cpp
// ❌ 错误: 无 CPU fallback
#ifdef __CUDA
    gpu_kernel(...);
#endif
// 无 GPU 时无法编译或运行

// ✅ 正确: 有 fallback
#ifdef __CUDA
    gpu_kernel(...);
#else
    cpu_kernel(...);  // 必须有
#endif

// ❌ 错误: CUDA/ROCM 同时定义
#if defined(__CUDA) && defined(__ROCM)
    // 编译错误
#endif
```

来源：`wiki/synthesis/compile-branch-gpu.md` Section 三

---

## 四、检查命令

```bash
# 查找无 fallback 的 GPU 分支
grep -n "#ifdef __CUDA" source.cpp | grep -v "#else"
```

---

## 五、代码范例入口

编写 GPU 代码时，参考：`wiki/synthesis/code-style-guide.md` Section 二

---

## 来源

> **置信度**: GUIDE
> **分类**: 检查清单

---


*Created: 2026-04-10*
*Layer: P2*
*Items: 5 条精简检查点*