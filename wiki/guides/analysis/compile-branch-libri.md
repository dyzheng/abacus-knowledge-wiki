# LibRI 编译分支详情

> P1 级知识 — LibRI 精确交换分支

---

## 一、宏定义树

```
__LIBRI (ENABLE_LIBRI=ON)
    ├── 精确交换（EXX）计算
    ├── 需要 __LIBCOMM 配合
    └── 需要 MPI 支持 ⚠️
    
无 __LIBRI 时
    └── 无精确交换功能
    └── 标准 DFT 计算
```

来源：`wiki/synthesis/build-options-test-coverage.md` Section 1.1

---

## 二、CI 覆盖状态

| Workflow | 覆盖 | 说明 |
|----------|------|------|
| test.yml | ✅ | 标准 CPU 测试 |
| cuda.yml | ❌ | GPU 未覆盖 |
| dynamic.yml | ❌ | ASAN 未覆盖 |
| coverage.yml | ❌ | 覆盖率未覆盖 |

来源：`wiki/synthesis/build-options-test-coverage.md` Section 4.2

---

## 三、关键约束

```cmake
# LibRI 需要 LibComm
if(ENABLE_LIBRI)
  set(ENABLE_LIBCOMM ON)  # 自动启用
endif()

# LibRI 需要 MPI
if(ENABLE_LIBRI AND NOT ENABLE_MPI)
  message(WARNING "LibRI requires MPI")
endif()
```

来源：`wiki/synthesis/build-options-test-coverage.md` 泛函扩展层

---

## 四、使用场景

```
场景: 精确交换计算（HSE、PBE0）
判断: ENABLE_LIBRI=ON
      → 需要 MPI 环境
      → 加载 LibRI 分支

场景: 标准 DFT（无 EXX）
判断: LibRI 不需要
      → 关闭可减少编译依赖
```

---

## 五、P2 检查点入口

开发 LibRI 代码时，加载：`wiki/synthesis/code-check-libri.md`

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P1*
*Confidence: 高（CMake 约束明确）*