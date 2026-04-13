# ABACUS 代码规范与范例

> P2 级知识 — 统一代码风格与典型代码模板

---

## 一、命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 类名 | PascalCase | `HamiltLCAO` |
| 函数名 | snake_case | `update_hk()` |
| 成员变量 | 带下划线后缀 | `hR_` |
| 宏定义 | 全大写 | `__MPI`, `__CUDA` |

来源：`wiki/development/coding-standards.md` Section 1.1

---

## 二、条件编译范例

### MPI 代码模板

```cpp
// ✅ 标准 MPI 分支模板
void parallel_compute() {
    int rank = 0;  // 默认值，串行版也能运行
    int size = 1;
    
#ifdef __MPI
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
#endif

    // 核心逻辑（串行/并行共用）
    compute_core(rank, size);

#ifdef __MPI
    MPI_Bcast(&result, 1, MPI_DOUBLE, 0, MPI_COMM_WORLD);
#endif
}
```

### GPU 代码模板

```cpp
// ✅ 标准 GPU 分支模板
void gpu_compute() {
#ifdef __CUDA
    if (use_gpu) {
        gpu_kernel(...);
        return;  // GPU 路径完成
    }
#endif

    // CPU fallback（必须有）
    cpu_kernel(...);
}

// ❌ 错误模板：无 fallback
#ifdef __CUDA
    gpu_kernel(...);  // 无 GPU 时无法运行
#endif
```

来源：`wiki/synthesis/code-check-mpi.md` + `wiki/synthesis/code-check-gpu.md`

---

## 三、求解器选择模板

```cpp
// ✅ 标准求解器选择模板
void choose_solver() {
    std::string method = get_solver_method();
    
#ifdef __CUDA
    if (method == "cusolver") {
        DiagoCusolver<T>().diag(...);
        return;
    }
#endif

#ifdef __ELPA
    if (method == "genelpa") {
        DiagoElpa<T>().diag(...);
        return;
    }
#endif

#ifdef __MPI
    if (method == "scalapack_gvx") {
        DiagoScalapack<T>().diag(...);
        return;
    }
#endif

    // 最终 fallback
    DiagoLapack<T>().diag(...);  // 串行版必走这里
}
```

来源：`wiki/sources/abacus-module-hsolver-deep.md` 源码选择逻辑

---

## 四、错误处理模板

```cpp
// ✅ 错误处理模板
void safe_operation() {
    // 前置检查
    if (size <= 0) {
        ModuleBase::WARNING_QUIT("module", "Invalid size");
    }
    
    // 核心操作
    data_ = new double[size];
    
    // 后置检查（调试模式）
#ifdef DEBUG
    ABACUS_ASSERT(data_ != nullptr);
#endif
}
```

来源：`wiki/development/coding-standards.md` Section 2.3

---

## 五、文件组织模板

```
module_xxx/
├── xxx.h              # 公共头文件（含 #ifdef 保护）
├── xxx.cpp            # 实现
└── test/
    └── test_xxx.cpp   # 单元测试
```

来源：`wiki/development/coding-standards.md` Section 1.2

---

## 六、LibXC/LibRI 范例

### LibXC 模板

```cpp
// ✅ LibXC 标准模板
void compute_xc() {
#ifdef __LIBXC
    xc_func_type func;
    xc_func_init(&func, XC_PBE, nspin);
    xc_calc(&func, ...);
    xc_func_end(&func);
#else
    // 内置泛函 fallback
    builtin_pbe(...);
#endif
}
```

来源：`wiki/synthesis/code-check-libxc.md` Section 三

### LibRI 模板

```cpp
// ✅ LibRI 标准模板
void compute_exx() {
#ifdef __LIBRI
#ifdef __MPI  // LibRI 必需 MPI
    LibRI::Exx_LRI<double> exx;
    exx.compute(...);
#else
    ModuleBase::WARNING_QUIT("LibRI", "LibRI requires MPI");
#endif
#else
    // 无 EXX 功能
    ModuleBase::WARNING("EXX", "LibRI not enabled, EXX unavailable");
#endif
}
```

来源：`wiki/synthesis/code-check-libri.md` Section 三

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-10*
*Layer: P2*
*Purpose: 统一代码风格，便于维护*