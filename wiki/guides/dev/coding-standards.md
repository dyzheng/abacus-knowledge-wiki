# ABACUS 开发规范

> 代码风格、API 设计与错误处理

---

## 一、代码风格规范

### 1.1 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| **类名** | PascalCase | `HamiltLCAO`, `HContainer` |
| **函数名** | snake_case | `update_hk()`, `folding_hr()` |
| **变量名** | snake_case | `ecutwfc`, `scf_nmax` |
| **成员变量** | 带下划线后缀 | `hR_`, `current_spin_` |
| **常量** | 全大写 | `TWO_PI`, `MAX_ITER` |
| **枚举** | PascalCase | `calculation_type::lcao_fixed` |
| **命名空间** | snake_case | `hamilt`, `elecstate` |
| **模板参数** | 单个大写字母或 PascalCase | `T`, `TK`, `Device` |

### 1.2 文件组织

```
module_xxx/
├── CMakeLists.txt
├── xxx.h              # 公共头文件
├── xxx.cpp            # 实现
├── xxx_private.h      # 私有头文件（可选）
├── test/              # 单元测试
│   ├── CMakeLists.txt
│   └── test_xxx.cpp
└── docs/              # 文档（可选）
```

### 1.3 头文件规范

```cpp
#ifndef MODULE_HAMILT_LCAO_H
#define MODULE_HAMILT_LCAO_H

// 1. 标准库
#include <vector>
#include <complex>

// 2. 第三方库
#include <mpi.h>

// 3. 项目内部头文件
#include "module_base/matrix.h"
#include "module_hamilt_general/hamilt.h"

namespace hamilt
{

/**
 * @brief LCAO 哈密顿量类
 * 
 * 继承自 Hamilt 基类，实现 LCAO 基组的哈密顿量计算。
 * 
 * @tparam TK k空间矩阵类型 (double 或 complex<double>)
 * @tparam TR 实空间矩阵类型
 */
template <typename TK, typename TR = double>
class HamiltLCAO : public Hamilt<TK>
{
public:
    // 公共方法...
    
private:
    // 私有成员...
};

} // namespace hamilt

#endif // MODULE_HAMILT_LCAO_H
```

### 1.4 格式化配置

**.clang-format**:

```yaml
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 120
BreakBeforeBraces: Custom
BraceWrapping:
  AfterFunction: true
  AfterClass: true
AllowShortFunctionsOnASingleLine: Inline
SortIncludes: true
IncludeBlocks: Preserve
```

**使用方法**:

```bash
# 格式化单个文件
clang-format -i source.cpp

# 格式化整个目录
find source -name "*.cpp" -o -name "*.h" | xargs clang-format -i
```

---

## 二、API 设计原则

### 2.1 接口设计原则

**原则 1: 最小惊讶原则**

```cpp
// 好的设计：行为符合预期
class HContainer {
public:
    // 清晰的命名，明确的行为
    void set_zero();          // 清零
    void allocate();          // 分配内存
    bool is_allocated();      // 查询状态
};

// 不好的设计：容易误解
class HContainer {
public:
    void reset();   // 是清零？还是释放内存？还是重置大小？
};
```

**原则 2: 单一职责**

```cpp
// 好的设计：职责清晰
class MatrixStorage {
    void allocate() { /* 只负责分配 */ }
    void deallocate() { /* 只负责释放 */ }
};

class MatrixCompute {
    void multiply() { /* 只负责计算 */ }
};

// 不好的设计：职责混乱
class Matrix {
    void allocate() { /* ... */ }
    void multiply() { /* ... */ }
    void output() { /* ... */ }
    void compute_force() { /* ... */ }  // 职责不清
};
```

**原则 3: 依赖倒置**

```cpp
// 好的设计：高层依赖抽象
class ESolver {
    IHamiltonian* hamilt_;  // 接口
    ISolver* solver_;       // 接口
};

// 不好的设计：高层依赖具体实现
class ESolver {
    HamiltLCAO<double, double>* hamilt_;  // 具体类
    HSolverLCAO<double>* solver_;         // 具体类
};
```

### 2.2 参数传递规范

| 场景 | 传递方式 | 原因 |
|------|---------|------|
| **只读小对象** | `const T&` | 避免拷贝 |
| **只读大对象** | `const T&` 或 `const T*` | 避免拷贝 |
| **需要修改** | `T&` 或 `T*` | 明确意图 |
| **所有权转移** | `T&&` 或 `std::unique_ptr<T>` | 明确所有权 |
| **可选参数** | `const T* = nullptr` | 明确可选 |

```cpp
// 示例
class HContainer {
public:
    // 只读访问
    const AtomPair<T>& get_atom_pair(int i) const;
    
    // 修改操作
    void insert_pair(const AtomPair<T>& pair);  // 拷贝
    void insert_pair(AtomPair<T>&& pair);       // 移动
    
    // 可选参数
    void allocate(T* external_data = nullptr);
};
```

### 2.3 错误处理规范

**错误类型**:

```cpp
// 致命错误：立即退出
#define ABACUS_ERROR(msg) \
    ModuleBase::WARNING_QUIT("ABACUS", msg)

// 警告：继续执行
#define ABACUS_WARNING(msg) \
    ModuleBase::WARNING("ABACUS", msg)

// 断言：调试时检查
#ifdef DEBUG
#define ABACUS_ASSERT(cond) \
    do { if (!(cond)) ABACUS_ERROR(#cond); } while(0)
#else
#define ABACUS_ASSERT(cond) ((void)0)
#endif
```

**错误处理示例**:

```cpp
void HContainer::insert_pair(const AtomPair<T>& pair) {
    // 前置条件检查
    if (pair.get_atom_i() < 0 || pair.get_atom_i() >= nat_) {
        ABACUS_ERROR("Invalid atom index");
    }
    
    // 逻辑检查
    if (find_pair(pair.get_atom_i(), pair.get_atom_j()) != nullptr) {
        ABACUS_WARNING("Atom pair already exists, will overwrite");
    }
    
    // 执行操作
    atom_pairs_.push_back(pair);
    
    // 后置条件检查（调试模式）
    ABACUS_ASSERT(find_pair(pair.get_atom_i(), pair.get_atom_j()) != nullptr);
}
```

---

## 三、内存管理规范

### 3.1 RAII 原则

```cpp
// 好的设计：RAII
class HContainer {
public:
    HContainer() : data_(nullptr), size_(0) {}
    ~HContainer() { delete[] data_; }
    
    void allocate(size_t n) {
        delete[] data_;
        data_ = new double[n];
        size_ = n;
    }
    
private:
    double* data_;
    size_t size_;
};

// 更好的设计：使用智能指针
class HContainer {
public:
    void allocate(size_t n) {
        data_ = std::make_unique<double[]>(n);
        size_ = n;
    }
    
private:
    std::unique_ptr<double[]> data_;
    size_t size_ = 0;
};
```

### 3.2 内存所有权

```cpp
// 明确所有权
class HamiltLCAO {
public:
    // 方式 1: 拥有所有权
    HamiltLCAO() : hR_(new HContainer<double>()) {}
    
    // 方式 2: 不拥有所有权（引用）
    HamiltLCAO(HContainer<double>& hR) : hR_ref_(hR) {}
    
    // 方式 3: 共享所有权
    HamiltLCAO(std::shared_ptr<HContainer<double>> hR) : hR_(hR) {}
    
private:
    std::unique_ptr<HContainer<double>> hR_owned_;
    HContainer<double>* hR_ref_ = nullptr;
    std::shared_ptr<HContainer<double>> hR_shared_;
};
```

---

## 四、Git 工作流

### 4.1 分支策略

```
main
├── develop
│   ├── feature/new-solver
│   ├── feature/gpu-optimization
│   └── bugfix/scf-convergence
└── release/v3.0.0
```

### 4.2 提交信息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

**类型**:

| 类型 | 说明 |
|------|------|
| **feat** | 新功能 |
| **fix** | 修复 bug |
| **docs** | 文档更新 |
| **style** | 代码格式（不影响功能）|
| **refactor** | 重构（不增加功能、不修复 bug）|
| **perf** | 性能优化 |
| **test** | 测试相关 |
| **chore** | 构建、工具等 |

**示例**:

```
feat(hamilt): add GPU support for Gint module

- Implement gint_vl_gpu kernel
- Add CUDA memory management
- Add unit tests for GPU path

Closes #123
```

### 4.3 PR 规范

**PR 标题**:
```
[Module] Brief description
```

**PR 描述模板**:

```markdown
## 变更说明
简要描述这个 PR 的目的和实现方式。

## 变更类型
- [ ] 新功能
- [ ] Bug 修复
- [ ] 重构
- [ ] 性能优化
- [ ] 文档更新

## 测试
- [ ] 已添加单元测试
- [ ] 已通过集成测试
- [ ] 已测试边界条件

## 检查清单
- [ ] 代码符合风格规范
- [ ] 已更新文档
- [ ] 无内存泄漏
- [ ] 无性能退化
```

---

## 五、Code Review 清单

### 5.1 代码质量

```
□ 命名清晰，符合规范
□ 注释充分，特别是复杂逻辑
□ 无冗余代码
□ 无魔法数字（使用常量）
□ 函数长度合理（< 50 行）
□ 嵌套层次合理（< 4 层）
```

### 5.2 性能

```
□ 无不必要的内存分配
□ 无不必要的拷贝
□ 使用合适的容器
□ 并行化机会已利用
□ 缓存友好
```

### 5.3 健壮性

```
□ 输入参数检查
□ 边界条件处理
□ 错误处理完善
□ 无内存泄漏
□ 资源正确释放
```

### 5.4 可维护性

```
□ 模块职责清晰
□ 接口设计合理
□ 依赖关系清晰
□ 测试覆盖充分
□ 文档已更新
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 开发指南

---


*Created: 2026-04-07*
*Purpose: Development standards for ABACUS*