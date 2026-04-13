# LibRI 代码检查清单

> P2 级知识 — LibRI 精确交换代码开发检查点

---

## 一、编译兼容性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 1 | LibRI 调用有 `#ifdef __LIBRI` 保护 | `wiki/synthesis/build-options-test-coverage.md` Section 1.1 |
| 2 | LibRI 依赖 `__MPI` 检查 | 同上 泛函扩展层 |
| 3 | LibRI 与 LibComm 同时启用 | 同上 |

---

## 二、运行一致性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 4 | EXX 计算结果与参考值对比 | `wiki/synthesis/build-options-test-coverage.md` Section 7.1 |
| 5 | MPI 并行 EXX 结果一致（np=1,2,4） | `wiki/debugging/mpi-debugging.md` Section 4.2 |

---

## 三、常见错误模式

```cpp
// ❌ 错误: 无 MPI 检查
#ifdef __LIBRI
    libri_compute_exx(...);  // 需要 MPI 但未检查
#endif

// ✅ 正确: 有 MPI 检查
#ifdef __LIBRI
#ifdef __MPI  // LibRI 依赖 MPI
    libri_compute_exx(...);
#else
    ModuleBase::WARNING_QUIT("LibRI", "LibRI requires MPI");
#endif
#endif
```

---

## 四、检查命令

```bash
# 查找 LibRI 调用
grep -n "libri_" source.cpp

# 检查 MPI 依赖
grep -B2 "#ifdef __LIBRI" source.cpp | grep "__MPI"
```

---

## 五、代码范例入口

编写 LibRI 代码时，参考：`wiki/synthesis/code-style-guide.md` Section 六

---

## 来源

> **置信度**: GUIDE
> **分类**: 检查清单

---


*Created: 2026-04-10*
*Layer: P2*
*Items: 5 条精简检查点*