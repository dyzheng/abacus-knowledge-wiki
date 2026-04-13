# ABACUS 单元测试指南

> GoogleTest 框架与测试用例设计

---

## 一、测试框架配置

### 1.1 CMake 配置

```cmake
# CMakeLists.txt
option(BUILD_TESTING "Build unit tests" OFF)

if(BUILD_TESTING)
    enable_testing()
    
    # 查找 GoogleTest
    find_package(GTest REQUIRED)
    
    # 添加测试子目录
    add_subdirectory(test)
endif()
```

```cmake
# test/CMakeLists.txt
add_executable(abacus_tests
    test_hcontainer.cpp
    test_gint.cpp
    test_hamilt_lcao.cpp
)

target_link_libraries(abacus_tests
    GTest::gtest
    GTest::gtest_main
    abacus_lib
)

# 注册测试
include(GoogleTest)
gtest_discover_tests(abacus_tests)
```

### 1.2 运行测试

```bash
# 编译测试
cmake -B build -DBUILD_TESTING=ON
cmake --build build

# 运行所有测试
cd build
ctest --output-on-failure

# 运行单个测试
./abacus_tests --gtest_filter=HContainerTest.*

# 详细输出
./abacus_tests --gtest_print_time=0 --gtest_output=xml:test_results.xml
```

---

## 二、测试用例设计

### 2.1 基本结构

```cpp
#include <gtest/gtest.h>
#include "module_hamilt_lcao/module_hcontainer/hcontainer.h"

// 测试夹具
class HContainerTest : public ::testing::Test {
protected:
    void SetUp() override {
        // 测试前准备
        container_ = new HContainer<double>(nat_);
    }
    
    void TearDown() override {
        // 测试后清理
        delete container_;
    }
    
    HContainer<double>* container_;
    int nat_ = 10;
};

// 测试用例
TEST_F(HContainerTest, AllocateWorks) {
    container_->allocate(nullptr, true);
    EXPECT_TRUE(container_->is_allocated());
    EXPECT_GT(container_->get_nnr(), 0);
}

TEST_F(HContainerTest, InsertPairIncreasesSize) {
    int initial_size = container_->size_atom_pairs();
    
    AtomPair<double> pair(0, 1, paraV_);
    container_->insert_pair(pair);
    
    EXPECT_EQ(container_->size_atom_pairs(), initial_size + 1);
}
```

### 2.2 测试命名规范

```cpp
// 格式: MethodName_StateUnderTest_ExpectedBehavior

TEST(HContainerTest, Allocate_AlreadyAllocated_Throws) { ... }
TEST(HContainerTest, FindPair_PairExists_ReturnsPointer) { ... }
TEST(HContainerTest, FindPair_PairNotExists_ReturnsNullptr) { ... }
TEST(HContainerTest, SetZero_AllElementsAreZero) { ... }
```

### 2.3 参数化测试

```cpp
// 参数化测试类
class HContainerSizeTest : 
    public ::testing::TestWithParam<int> {
protected:
    void SetUp() override {
        nat_ = GetParam();
        container_ = new HContainer<double>(nat_);
    }
    
    int nat_;
    HContainer<double>* container_;
};

// 测试数据
INSTANTIATE_TEST_SUITE_P(
    DifferentSizes,
    HContainerSizeTest,
    ::testing::Values(10, 100, 1000)
);

// 参数化测试用例
TEST_P(HContainerSizeTest, MemorySizeMatchesAtomCount) {
    container_->insert_all_pairs();
    container_->allocate();
    
    size_t expected_min = nat_ * nat_;  // 至少 nat^2 个元素
    EXPECT_GE(container_->get_nnr(), expected_min);
}
```

---

## 三、测试分类

### 3.1 单元测试

**测试范围**: 单个函数或类

```cpp
// 测试单个函数
TEST(MathUtilsTest, InterpolateValueCorrect) {
    std::vector<double> x = {0, 1, 2, 3};
    std::vector<double> y = {0, 2, 4, 6};
    
    double result = interpolate(x, y, 1.5);
    
    EXPECT_NEAR(result, 3.0, 1e-10);
}

// 测试边界条件
TEST(MathUtilsTest, InterpolateOutOfRange) {
    std::vector<double> x = {0, 1, 2};
    std::vector<double> y = {0, 1, 2};
    
    EXPECT_THROW(interpolate(x, y, 3.0), std::out_of_range);
}
```

### 3.2 集成测试

**测试范围**: 多个模块协作

```cpp
class HamiltLCAOTest : public ::testing::Test {
protected:
    void SetUp() override {
        // 准备完整的测试环境
        setup_unitcell();
        setup_orbitals();
        setup_kpoints();
        
        hamilt_ = new HamiltLCAO<double, double>(ucell_, orb_, kv_);
    }
    
    UnitCell ucell_;
    LCAO_Orbitals orb_;
    K_Vectors kv_;
    HamiltLCAO<double, double>* hamilt_;
};

TEST_F(HamiltLCAOTest, UpdateHkChangesMatrix) {
    // 更新 k 点
    hamilt_->updateHk(0);
    
    // 获取矩阵
    MatrixBlock<double> hk, sk;
    hamilt_->matrix(hk, sk);
    
    // 验证矩阵非零
    double sum = 0;
    for (int i = 0; i < hk.n; i++) {
        sum += std::abs(hk.p[i]);
    }
    
    EXPECT_GT(sum, 0);
}
```

### 3.3 性能测试

```cpp
#include <chrono>

class PerformanceTest : public ::testing::Test {
protected:
    void measure_time(std::function<void()> func, double max_time_sec) {
        auto start = std::chrono::high_resolution_clock::now();
        func();
        auto end = std::chrono::high_resolution_clock::now();
        
        auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(end - start);
        
        EXPECT_LT(duration.count() / 1000.0, max_time_sec)
            << "Performance test took " << duration.count() << "ms";
    }
};

TEST_F(PerformanceTest, FoldingHRIsFastEnough) {
    HContainer<double> hr = create_large_hr(1000);
    std::complex<double> hk[1000 * 1000];
    
    measure_time([&]() {
        folding_HR(hr, hk, kvec, 1000, 0);
    }, 1.0);  // 最多 1 秒
}
```

---

## 四、Mock 技术

### 4.1 接口抽象

```cpp
// 抽象接口
class IHamiltonian {
public:
    virtual ~IHamiltonian() = default;
    virtual void update(int ik) = 0;
    virtual const Matrix& get_Hk() const = 0;
};

// Mock 实现
class MockHamiltonian : public IHamiltonian {
public:
    MOCK_METHOD(void, update, (int ik), (override));
    MOCK_METHOD(const Matrix&, get_Hk, (), (const, override));
};
```

### 4.2 使用 Mock 测试

```cpp
#include <gmock/gmock.h>

class SolverTest : public ::testing::Test {
protected:
    MockHamiltonian hamilt_;
    Solver solver_;
};

TEST_F(SolverTest, SolverCallsUpdate) {
    // 设置期望
    EXPECT_CALL(hamilt_, update(0))
        .Times(1);
    
    // 执行测试
    solver_.solve(&hamilt_);
}
```

---

## 五、测试覆盖率

### 5.1 启用覆盖率

```cmake
option(ENABLE_COVERAGE "Enable coverage build" OFF)

if(ENABLE_COVERAGE)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} --coverage -fprofile-arcs -ftest-coverage")
    set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} --coverage")
endif()
```

### 5.2 生成覆盖率报告

```bash
# 编译
cmake -B build -DENABLE_COVERAGE=ON
cmake --build build

# 运行测试
cd build
./abacus_tests

# 生成报告
gcov *.cpp
lcov --capture --directory . --output-file coverage.info
genhtml coverage.info --output-directory coverage_report
```

### 5.3 覆盖率目标

| 模块 | 行覆盖率 | 分支覆盖率 |
|------|---------|-----------|
| **核心模块** | > 80% | > 70% |
| **工具模块** | > 70% | > 60% |
| **IO 模块** | > 60% | > 50% |

---

## 六、ABACUS 特定测试

### 6.1 模块测试文件

```
module_hcontainer/test/
├── test_hcontainer.cpp        # 基础功能
├── test_hcontainer_complex.cpp # 复数版本
├── test_transfer.cpp          # 数据传输
└── test_func_folding.cpp      # folding 函数

module_gint/test/
├── test_sph.cpp               # 球谐函数
└── test_gint_interface.cpp    # 接口测试
```

### 6.2 典型测试用例

**HContainer 测试**:

```cpp
TEST(HContainerTest, InsertAndFind) {
    HContainer<double> hr(10);
    
    // 插入原子对
    AtomPair<double> pair(0, 1, paraV);
    hr.insert_pair(pair);
    
    // 查找
    AtomPair<double>* found = hr.find_pair(0, 1);
    ASSERT_NE(found, nullptr);
    EXPECT_EQ(found->get_atom_i(), 0);
    EXPECT_EQ(found->get_atom_j(), 1);
}

TEST(HContainerTest, FixGamma) {
    HContainer<double> hr(10);
    hr.insert_all_pairs();
    hr.allocate();
    
    // Gamma-only 模式
    hr.fix_gamma();
    
    // 验证 R 索引自动为 0
    for (int i = 0; i < hr.size_atom_pairs(); i++) {
        auto& ap = hr.get_atom_pair(i);
        EXPECT_EQ(ap.get_R_size(), 1);
        EXPECT_EQ(ap.get_R_index(0), Vector3<int>(0, 0, 0));
    }
}
```

**Gint 测试**:

```cpp
TEST(GintTest, RhoIntegration) {
    // 准备测试数据
    Gint_Gamma gint;
    setup_gint(&gint);
    
    // 准备密度矩阵
    HContainer<double> dmr = create_test_dmr();
    gint.transfer_DM2DtoGrid({&dmr});
    
    // 计算电荷密度
    std::vector<double> rho(nrxx, 0);
    Gint_inout inout(rho.data(), Gint_Tools::job_type::rho, 1);
    gint.cal_gint(&inout);
    
    // 验证电子数守恒
    double total = integrate_rho(rho);
    EXPECT_NEAR(total, nelec_, 1e-6);
}
```

---

## 七、测试最佳实践

### 7.1 AAA 模式

```cpp
TEST(HContainerTest, AllocateSetsCorrectSize) {
    // Arrange（准备）
    HContainer<double> hr(10);
    hr.insert_all_pairs();
    
    // Act（执行）
    hr.allocate();
    
    // Assert（断言）
    EXPECT_TRUE(hr.is_allocated());
    EXPECT_GT(hr.get_nnr(), 0);
}
```

### 7.2 测试独立性

```cpp
// 好的设计：每个测试独立
TEST_F(HContainerTest, Test1) {
    // 使用 SetUp() 准备的新鲜对象
    container_->insert_pair(pair1_);
}

TEST_F(HContainerTest, Test2) {
    // 同样使用新鲜对象，不受 Test1 影响
    container_->insert_pair(pair2_);
}

// 不好的设计：测试互相依赖
static HContainer<double>* shared_container;

TEST(HContainerTest, Test1) {
    shared_container = new HContainer<double>(10);
}

TEST(HContainerTest, Test2) {
    // 依赖 Test1 的结果！
    shared_container->allocate();
}
```

### 7.3 断言选择

| 断言 | 使用场景 |
|------|---------|
| `EXPECT_EQ` | 值相等，失败继续 |
| `ASSERT_EQ` | 值相等，失败停止 |
| `EXPECT_NEAR` | 浮点数近似 |
| `EXPECT_THROW` | 期望抛出异常 |
| `EXPECT_NO_THROW` | 期望不抛出异常 |
| `EXPECT_TRUE` | 布尔检查 |

---

## 八、CI 集成

```yaml
# .github/workflows/test.yml
- name: Run Unit Tests
  run: |
    cmake -B build -DBUILD_TESTING=ON
    cmake --build build -j4
    cd build
    ctest --output-on-failure --timeout 300
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 开发指南

---


*Created: 2026-04-07*
*Purpose: Unit testing guide for ABACUS developers*