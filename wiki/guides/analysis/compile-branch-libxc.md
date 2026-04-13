# LibXC 编译分支详情

> P1 级知识 — LibXC 泛函库分支

---

## 一、宏定义树

```
__LIBXC (ENABLE_LIBXC=ON)
    ├── 交换相关泛函扩展
    ├── 支持 500+ 泛函类型
    └── 无依赖 MPI（可与串行版共存）
    
无 __LIBXC 时
    └── 使用 ABACUS 内置泛函
    └── 泛函种类有限
```

来源：`wiki/synthesis/build-options-test-coverage.md` Section 1.1

---

## 二、CI 覆盖状态

| Workflow | 覆盖 | 说明 |
|----------|------|------|
| test.yml | ✅ | 标准 CPU 测试 |
| cuda.yml | ❌ | GPU 未覆盖 |
| dynamic.yml | ✅ | ASAN 测试 |
| coverage.yml | ✅ | 覆盖率测试 |

来源：`wiki/synthesis/build-options-test-coverage.md` Section 4.2

---

## 三、关键特性

| 特性 | LibXC 开启 | LibXC 关闭 |
|------|-----------|-----------|
| 泛函种类 | 500+ | 内置少数 |
| 精度 | 高精度泛函可用 | 基础泛函 |
| MPI 依赖 | ❌ 无依赖 | - |

来源：`wiki/synthesis/build-options-test-coverage.md` Section 1.1

---

## 四、使用场景

```
场景: 需要特殊泛函（如 SCAN、r2SCAN）
判断: ENABLE_LIBXC=ON
      → 加载 LibXC 分支
      → 检查泛函名称是否支持

场景: 基础计算（PBE、LDA）
判断: LibXC 可选
      → 内置泛函已足够
```

---

## 五、P2 检查点入口

开发 LibXC 代码时，加载：`wiki/synthesis/code-check-libxc.md`

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P1*
*Confidence: 高（CI 覆盖明确）*