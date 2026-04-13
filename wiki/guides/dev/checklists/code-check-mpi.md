# MPI 代码检查清单

> P2 级知识 — MPI 代码开发时的具体检查点

---

## 一、编译兼容性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 1 | 每个 MPI 调用有 `#ifdef __MPI` 保护 | `wiki/debugging/mpi-debugging.md` Section 6.1 |
| 2 | 无 `__MPI` 时求解器 fallback 到 `lapack` | `wiki/sources/abacus-module-hsolver-deep.md` 求解器表 |
| 3 | 并行变量 `rank/size` 有默认值初始化 | `wiki/debugging/mpi-debugging.md` Section 4.1 |

---

## 二、运行一致性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 4 | `np=1 MPI 版` vs `串行版` 结果一致 | `wiki/synthesis/build-options-test-coverage.md` Section 5.2 |
| 5 | 不同进程数 `np=1,2,4` 结果一致 | `wiki/debugging/mpi-debugging.md` Section 4.2 |

---

## 三、常见错误模式

```cpp
// ❌ 错误: MPI 调用无保护
MPI_Bcast(&data, n, MPI_DOUBLE, 0, MPI_COMM_WORLD);

// ✅ 正确: 有宏保护
#ifdef __MPI
    MPI_Bcast(&data, n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
#endif

// ❌ 错误: rank 无默认值
int rank;
#ifdef __MPI
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
#endif
// rank 未初始化，串行版可能出错

// ✅ 正确: 有默认值
int rank = 0;  // 默认值
#ifdef __MPI
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
#endif
```

来源：`wiki/debugging/mpi-debugging.md` Section 6.2

---

## 四、检查命令

```bash
# 查找未保护的 MPI 调用
grep -n "MPI_" source.cpp | grep -v "#ifdef __MPI"
```

---

## 五、代码范例入口

编写 MPI 代码时，参考：`wiki/synthesis/code-style-guide.md` Section 二

---

## 来源

> **置信度**: GUIDE
> **分类**: 检查清单

---


*Created: 2026-04-10*
*Layer: P2*
*Items: 5 条精简检查点*