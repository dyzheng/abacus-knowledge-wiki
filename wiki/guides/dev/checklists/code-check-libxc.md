# LibXC 代码检查清单

> P2 级知识 — LibXC 泛函代码开发检查点

---

## 一、编译兼容性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 1 | LibXC 调用有 `#ifdef __LIBXC` 保护 | `wiki/synthesis/build-options-test-coverage.md` Section 1.1 |
| 2 | 无 LibXC 时有内置泛函 fallback | 同上 |
| 3 | 泛函名称检查是否在 LibXC 支持列表 | LibXC 官方文档 |

---

## 二、运行一致性检查

| # | 检查点 | 来源 |
|---|-------|------|
| 4 | LibXC 开启/关闭 结果能量一致（同泛函） | `wiki/synthesis/build-options-test-coverage.md` Section 4.2 |
| 5 | 串行版 LibXC 功能正常（无 MPI 依赖） | 同上 Section 1.1 |

---

## 三、常见错误模式

```cpp
// ❌ 错误: 无内置泛函 fallback
#ifdef __LIBXC
    xc_func_init(&func, XC_PBE, XC_UNPOLARIZED);
#else
    // 无 fallback，编译失败
#endif

// ✅ 正确: 有 fallback
#ifdef __LIBXC
    xc_func_init(&func, XC_PBE, XC_UNPOLARIZED);
#else
    use_builtin_pbe();  // 内置泛函
#endif
```

---

## 四、检查命令

```bash
# 查找 LibXC 调用
grep -n "xc_" source.cpp

# 检查 fallback
grep -n "#ifdef __LIBXC" source.cpp | grep -v "#else"
```

---

## 五、代码范例入口

编写 LibXC 代码时，参考：`wiki/synthesis/code-style-guide.md` Section 六

---

## 来源

> **置信度**: GUIDE
> **分类**: 检查清单

---


*Created: 2026-04-10*
*Layer: P2*
*Items: 5 条精简检查点*