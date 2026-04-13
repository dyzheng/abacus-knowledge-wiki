# DFPT 实现测试规划

> 确保代码可靠性的单元测试和集成测试详细规划

---

## 一、测试概览

### 1.1 测试目标

| 目标 | 说明 |
|------|------|
| 正确性 | 计算结果与理论/参考代码一致 |
| 稳定性 | 边界条件、数值稳定性 |
| 性能 | 并行效率、内存使用 |
| 可维护性 | 回归测试覆盖 |

### 1.2 测试统计

| 测试类型 | 数量 | 覆盖模块 | 预计工作量 |
|---------|------|---------|-----------|
| 单元测试 | **68** | 所有核心函数 | 2 周 |
| 集成测试 | **24** | 完整流程 | 1 周 |
| 系统测试 | **12** | 实际材料 | 1 周 |
| 回归测试 | **20** | 历史问题 | 持续 |
| **总计** | **124** | - | **4 周** |

---

## 二、单元测试规划（68 个）

### 2.1 数据结构测试（12 个）

#### ResponsePsi 测试（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-RPSI-01 | 内存分配/释放 | 构造、析构 | 无内存泄漏 |
| UT-RPSI-02 | 复数运算 | 复数加减乘除 | 精度 < 1e-14 |
| UT-RPSI-03 | 波函数归一化 | ‖ψ‖ = 1 | |‖ψ‖ - 1| < 1e-10 |
| UT-RPSI-04 | 投影操作 | ⟨ψ₁\|ψ₂⟩ | 精度 < 1e-12 |

#### ResponseCharge 测试（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-RCHG-01 | 电荷守恒 | ∫Δρ = 0 | |∫Δρ| < 1e-12 |
| UT-RCHG-02 | FFT变换 | R↔G变换可逆 | 误差 < 1e-10 |
| UT-RCHG-03 | 电荷混合 | Broyden混合 | 收敛加速 |
| UT-RCHG-04 | 对称化 | 对称操作应用 | 对称性满足 |

#### DynamicalMatrix 测试（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-DMAT-01 | 矩阵构造 | 分配、初始化 | 正确维度 |
| UT-DMAT-02 | 对角化 | 本征值/本征矢 | 误差 < 1e-10 |
| UT-DMAT-03 | 声学求和规则 | ΣD = 0 | |ΣD| < 1e-8 |
| UT-DMAT-04 | 对称性 | D的对称约束 | 满足对称性 |

---

### 2.2 Sternheimer 求解器测试（16 个）

#### 线性方程求解（8 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-STERN-01 | CG收敛 | 标准系统 | 残差 < 1e-10 |
| UT-STERN-02 | 预条件CG | 带预条件 | 收敛更快 |
| UT-STERN-03 | 奇点处理 | 简并态 | 无NaN/Inf |
| UT-STERN-04 | 投影正确性 | P_c作用 | ⟨ψ\|Δψ⟩ = 0 |
| UT-STERN-05 | 边界条件 | Γ点 | 正确处理 |
| UT-STERN-06 | 金属处理 | 费米面附近 | 稳定收敛 |
| UT-STERN-07 | 大系统 | 100+原子 | 内存可控 |
| UT-STERN-08 | 精度控制 | 不同阈值 | 线性收敛 |

#### 响应波函数验证（8 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-DPSI-01 | 基本正确性 | 与有限差分对比 | 误差 < 1e-6 |
| UT-DPSI-02 | 对称性 | 等价原子 | 相同结果 |
| UT-DPSI-03 | 能量守恒 | ‖Δψ‖稳定性 | 数值稳定 |
| UT-DPSI-04 | 多微扰 | 3方向位移 | 独立正确 |
| UT-DPSI-05 | 复数响应 | 复数微扰 | 正确处理 |
| UT-DPSI-06 | q点响应 | q≠0 | 正确相位 |
| UT-DPSI-07 | USPP处理 | Q矩阵贡献 | 正确 |
| UT-DPSI-08 | 自旋极化 | 自旋响应 | 正确分离 |

---

### 2.3 势能计算测试（12 个）

#### 响应势（8 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-DV-01 | Hartree势响应 | ΔV_H计算 | 与解析解一致 |
| UT-DV-02 | XC势响应 | ΔV_xc计算 | GGA正确 |
| UT-DV-03 | 总响应势 | ΔV_total | 各项贡献正确 |
| UT-DV-04 | 非局域势响应 | ΔV_NL | 正确导数 |
| UT-DV-05 | 应变响应 | ΔV_ε | 压电相关 |
| UT-DV-06 | 电场响应 | ΔV_E | 介电相关 |
| UT-DV-07 | 自旋响应 | ΔV_spin | 磁性相关 |
| UT-DV-08 | USPP响应 | Q矩阵项 | 正确 |

#### 响应电荷密度（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-DRHO-01 | 基本计算 | Δρ = 2Σψ*Δψ | 精度正确 |
| UT-DRHO-02 | 归一化 | ∫Δρ = 0 | 守恒 |
| UT-DRHO-03 | 对称性 | 等价原子 | 相同 |
| UT-DRHO-04 | k点求和 | 多k点 | 正确加权 |

---

### 2.4 动力学矩阵测试（12 个）

#### 矩阵计算（8 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-DYN-01 | 电子贡献 | D_elec计算 | 与QE一致 |
| UT-DYN-02 | Ewald贡献 | D_Ewald | 解析正确 |
| UT-DYN-03 | 非解析项 | D_NA | LO-TO正确 |
| UT-DYN-04 | 总矩阵 | D_total | 各项正确 |
| UT-DYN-05 | 对称化 | 对称操作 | 满足约束 |
| UT-DYN-06 | q点 | D(q) | 正确相位 |
| UT-DYN-07 | 傅里叶 | D(q)↔Φ(R) | 可逆 |
| UT-DYN-08 | 力常数 | Φ计算 | 正确范围 |

#### 频率计算（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-FREQ-01 | 对角化 | ω²本征值 | 正定性 |
| UT-FREQ-02 | 声学模 | Γ点零频 | < 1 cm⁻¹ |
| UT-FREQ-03 | 光学模 | Si频率 | 与文献一致 |
| UT-FREQ-04 | 本征矢 | 归一化 | 正确模式 |

---

### 2.5 Born 电荷和介电测试（10 个）

#### Born 有效电荷（6 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-ZSTAR-01 | 定义验证 | Z* = ∂P/∂u | 与有限差分一致 |
| UT-ZSTAR-02 | 对称性 | 点群约束 | 满足 |
| UT-ZSTAR-03 | 求和规则 | ΣZ* = 0 | |ΣZ*| < 0.01 |
| UT-ZSTAR-04 | 电荷中性 | ΣZ* = Z_val | 满足 |
| UT-ZSTAR-05 | Berry Phase | 极化计算 | 正确 |
| UT-ZSTAR-06 | USPP | 增广修正 | 正确 |

#### 介电张量（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-EPS-01 | 电子介电 | ε^∞计算 | 与文献一致 |
| UT-EPS-02 | 离子介电 | ε^ion计算 | 与声子一致 |
| UT-EPS-03 | 总介电 | ε^total | 满足 |
| UT-EPS-04 | 对称性 | 点群约束 | 满足 |

---

### 2.6 特殊体系测试（6 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| UT-SPEC-01 | 金属声子 | Al声子 | 与QE一致 |
| UT-SPEC-02 | USPP声子 | Cu声子 | 正确 |
| UT-SPEC-03 | 磁性声子 | Fe声子 | 正确 |
| UT-SPEC-04 | 低维体系 | 表面声子 | 正确模式 |
| UT-SPEC-05 | 金属收敛 | 费米面处理 | 稳定 |
| UT-SPEC-06 | 展宽测试 | 不同σ | 线性响应 |

---

## 三、集成测试规划（24 个）

### 3.1 基础功能集成（8 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| IT-BASE-01 | Si Γ点声子 | 完整流程 | 频率正确 |
| IT-BASE-02 | Si 色散 | 多q点 | 色散正确 |
| IT-BASE-03 | GaAs Born电荷 | 完整流程 | 与文献一致 |
| IT-BASE-04 | NaCl 介电 | 完整流程 | 与文献一致 |
| IT-BASE-05 | Al 金属声子 | 完整流程 | 与QE一致 |
| IT-BASE-06 | Fe 磁性声子 | 完整流程 | 正确 |
| IT-BASE-07 | 石墨 低维 | 完整流程 | 正确 |
| IT-BASE-08 | 压电系数 | ZnO | 与文献一致 |

### 3.2 并行计算集成（6 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| IT-PARA-01 | q点并行 | 4进程 | 结果一致 |
| IT-PARA-02 | k点并行 | 4进程 | 结果一致 |
| IT-PARA-03 | 混合并行 | q+k | 结果一致 |
| IT-PARA-04 | 大规模并行 | 32进程 | 线性加速 |
| IT-PARA-05 | MPI正确性 | 通信验证 | 无死锁 |
| IT-PARA-06 | GPU加速 | CUDA | 5x加速 |

### 3.3 I/O 集成（4 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| IT-IO-01 | 输入解析 | INPUT/STRU/KPT | 正确解析 |
| IT-IO-02 | 输出格式 | dynmat/freq | 格式正确 |
| IT-IO-03 | Checkpoint | 断点续算 | 正确恢复 |
| IT-IO-04 | HDF5输出 | 大文件 | 正确写入 |

### 3.4 特殊功能集成（6 个）

| 测试ID | 测试名称 | 测试内容 | 验证标准 |
|--------|---------|---------|---------|
| IT-SPEC-01 | USPP完整流程 | Cu声子 | 与QE一致 |
| IT-SPEC-02 | PAW完整流程 | 声子 | 正确 |
| IT-SPEC-03 | 自旋极化 | Fe声子 | 正确 |
| IT-SPEC-04 | 非共线磁 | Cr声子 | 正确 |
| IT-SPEC-05 | DFT+U声子 | NiO声子 | 正确 |
| IT-SPEC-06 | 杂化泛函 | 声子 | 正确 |

---

## 四、系统测试规划（12 个）

### 4.1 标准材料测试（6 个）

| 测试ID | 材料 | 测试内容 | 参考值 |
|--------|------|---------|--------|
| ST-MAT-01 | Si | 声子色散 | QE/Phonopy |
| ST-MAT-02 | GaAs | Born电荷+介电 | 文献 |
| ST-MAT-03 | Al | 金属声子 | QE |
| ST-MAT-04 | NaCl | LO-TO分裂 | 文献 |
| ST-MAT-05 | ZnO | 压电系数 | 文献 |
| ST-MAT-06 | Fe | 磁性声子 | 文献 |

### 4.2 边界条件测试（3 个）

| 测试ID | 测试内容 | 验证标准 |
|--------|---------|---------|
| ST-EDGE-01 | 大系统(1000原子) | 内存可控、收敛 |
| ST-EDGE-02 | 高精度计算 | 截断收敛 |
| ST-EDGE-03 | 极端参数 | 无崩溃 |

### 4.3 性能测试（3 个）

| 测试ID | 测试内容 | 目标 |
|--------|---------|------|
| ST-PERF-01 | 单核性能 | 与QE相当 |
| ST-PERF-02 | 并行效率 | >80%效率(16核) |
| ST-PERF-03 | 内存使用 | <16GB(100原子) |

---

## 五、回归测试规划（20 个）

### 5.1 历史问题覆盖

| 测试ID | 问题类型 | 测试内容 |
|--------|---------|---------|
| RT-01 | 声学模非零 | 强制求和规则 |
| RT-02 | 负频率 | 结构弛豫检查 |
| RT-03 | LO-TO错误 | 非解析项正确 |
| RT-04 | Born电荷异常 | 求和规则验证 |
| RT-05 | 介电张量错误 | 对称性验证 |
| RT-06 | 金属不收敛 | 展宽处理 |
| RT-07 | USPP错误 | Q矩阵处理 |
| RT-08 | 内存泄漏 | 长时间运行 |
| RT-09 | 并行错误 | 多进程一致性 |
| RT-10 | I/O错误 | 大文件处理 |

### 5.2 版本兼容性（10 个）

| 测试ID | 测试内容 |
|--------|---------|
| RT-11 | 输入格式向后兼容 |
| RT-12 | 输出格式向后兼容 |
| RT-13 | 赝势格式兼容 |
| RT-14 | 精度一致 |
| RT-15 | 并行结果一致 |
| RT-16 | 平台一致(Linux/Mac) |
| RT-17 | 编译器一致(GCC/Intel) |
| RT-18 | MPI库一致(OpenMPI/MPICH) |
| RT-19 | 精度模式一致 |
| RT-20 | 旧算例通过 |

---

## 六、测试实现框架

### 6.1 测试目录结构

```
tests/dfpt/
├── unit/
│   ├── CMakeLists.txt
│   ├── test_response_psi.cpp
│   ├── test_response_charge.cpp
│   ├── test_dynamical_matrix.cpp
│   ├── test_sternheimer.cpp
│   ├── test_potential_response.cpp
│   ├── test_born_charge.cpp
│   └── test_dielectric.cpp
│
├── integration/
│   ├── CMakeLists.txt
│   ├── test_si_phonon.cpp
│   ├── test_gaas_born.cpp
│   ├── test_al_metallic.cpp
│   ├── test_parallel.cpp
│   └── test_io.cpp
│
├── system/
│   ├── test_materials/
│   │   ├── Si/
│   │   ├── GaAs/
│   │   ├── Al/
│   │   └── ...
│   └── test_performance/
│
├── regression/
│   ├── test_issues/
│   └── test_compatibility/
│
└── scripts/
    ├── run_all_tests.sh
    ├── generate_report.py
    └── compare_with_qe.py
```

### 6.2 测试框架代码

```cpp
// test_sternheimer.cpp
#include <gtest/gtest.h>
#include "module_dfpt/sternheimer.h"

class SternheimerTest : public ::testing::Test {
protected:
    void SetUp() override {
        // 初始化测试数据
        setup_simple_system();
    }
    
    void TearDown() override {
        // 清理
    }
    
    Sternheimer sternheimer;
};

TEST_F(SternheimerTest, Convergence) {
    // 测试 CG 收敛
    sternheimer.set_threshold(1e-10);
    sternheimer.solve();
    
    EXPECT_LT(sternheimer.get_residual(), 1e-10);
}

TEST_F(SternheimerTest, Projection) {
    // 测试投影正确性
    sternheimer.solve();
    
    auto& psi = sternheimer.get_ground_state_psi();
    auto& dpsi = sternheimer.get_response_psi();
    
    // ⟨ψ|Δψ⟩ 应该为 0
    for (int n = 0; n < nbands; n++) {
        double overlap = compute_overlap(psi[n], dpsi[n]);
        EXPECT_NEAR(overlap, 0.0, 1e-12);
    }
}

TEST_F(SternheimerTest, Accuracy) {
    // 与有限差分对比
    auto dpsi_dfpt = sternheimer.get_response_psi();
    auto dpsi_fd = compute_finite_difference();
    
    for (int n = 0; n < nbands; n++) {
        double error = compute_difference(dpsi_dfpt[n], dpsi_fd[n]);
        EXPECT_LT(error, 1e-6);
    }
}
```

### 6.3 集成测试脚本

```bash
#!/bin/bash
# run_integration_tests.sh

set -e

echo "Running DFPT Integration Tests..."

# Si phonon test
echo "Test: Si phonon at Gamma"
cd tests/dfpt/integration/Si_gamma
abacus INPUT > output.log
python3 compare_freq.py output.log reference.json
if [ $? -eq 0 ]; then
    echo "✅ PASS: Si Gamma point phonon"
else
    echo "❌ FAIL: Si Gamma point phonon"
fi

# GaAs Born charge test
echo "Test: GaAs Born effective charge"
cd ../GaAs_born
abacus INPUT > output.log
python3 compare_zstar.py output.log reference.json
if [ $? -eq 0 ]; then
    echo "✅ PASS: GaAs Born charge"
else
    echo "❌ FAIL: GaAs Born charge"
fi

# ... more tests
```

---

## 七、测试工作量估算

### 7.1 工作量分布

| 阶段 | 工作内容 | 人天 |
|------|---------|------|
| **单元测试开发** | 68个测试用例 | 10 |
| **集成测试开发** | 24个测试用例 | 5 |
| **系统测试开发** | 12个测试用例 | 3 |
| **回归测试开发** | 20个测试用例 | 2 |
| **测试框架搭建** | CMake, 脚本 | 3 |
| **测试执行** | 运行、调试 | 5 |
| **报告生成** | 覆盖率、报告 | 2 |
| **总计** | - | **30人天** |

### 7.2 时间线

```
Week 1: 测试框架搭建 + 单元测试开发 (40%)
Week 2: 单元测试完成 + 集成测试开发 (80%)
Week 3: 集成测试完成 + 系统测试 (100%)
Week 4: 回归测试 + 报告生成 (100%)
```

---

## 八、测试覆盖率目标

### 8.1 代码覆盖率

| 模块 | 行覆盖率目标 | 分支覆盖率目标 |
|------|-------------|---------------|
| sternheimer.cpp | 90% | 85% |
| dynamical_matrix.cpp | 90% | 85% |
| born_charge.cpp | 90% | 85% |
| dielectric.cpp | 90% | 85% |
| response_charge.cpp | 85% | 80% |
| **平均** | **85%** | **80%** |

### 8.2 功能覆盖率

| 功能类别 | 覆盖率目标 |
|---------|-----------|
| 核心算法 | 100% |
| 数据结构 | 100% |
| I/O | 90% |
| 并行 | 80% |
| 特殊体系 | 70% |

---

## 九、持续集成配置

### 9.1 GitHub Actions

```yaml
# .github/workflows/dfpt-tests.yml
name: DFPT Tests

on: [push, pull_request]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build
        run: |
          mkdir build && cd build
          cmake .. -DENABLE_DFPT=ON -DBUILD_TESTING=ON
          make -j4
      - name: Run Unit Tests
        run: |
          cd build
          ctest -L unit --output-on-failure
      - name: Upload Coverage
        uses: codecov/codecov-action@v2

  integration-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run Integration Tests
        run: |
          cd build
          ctest -L integration --output-on-failure
```

---

## 十、测试报告模板

### 10.1 每日报告

```markdown
# DFPT 测试日报 - 2026-04-09

## 测试统计
- 单元测试: 68/68 通过 (100%)
- 集成测试: 22/24 通过 (91.7%)
- 失败测试: 2

## 失败详情
1. IT-PARA-04: 大规模并行测试
   - 原因: MPI通信超时
   - 状态: 调查中

2. IT-SPEC-05: DFT+U声子
   - 原因: 收敛参数需调整
   - 状态: 已修复

## 代码覆盖率
- 行覆盖率: 87.3%
- 分支覆盖率: 82.1%

## 下一步
- 修复并行测试问题
- 增加DFT+U测试用例
```

---

## 十一、总结

### 11.1 测试数量汇总

| 类型 | 数量 | 覆盖目标 |
|------|------|---------|
| 单元测试 | 68 | 核心函数 100% |
| 集成测试 | 24 | 主要流程 100% |
| 系统测试 | 12 | 典型材料 6种 |
| 回归测试 | 20 | 历史问题覆盖 |
| **总计** | **124** | - |

### 11.2 质量保证

```
┌─────────────────────────────────────────────┐
│ DFPT 测试质量保证体系                        │
├─────────────────────────────────────────────┤
│                                             │
│  单元测试 (68个)                             │
│  ├── 数据结构: 12                           │
│  ├── Sternheimer: 16                        │
│  ├── 势能计算: 12                           │
│  ├── 动力学矩阵: 12                         │
│  └── Born/介电: 10 + 6                      │
│                                             │
│  集成测试 (24个)                             │
│  ├── 基础功能: 8                            │
│  ├── 并行计算: 6                            │
│  ├── I/O: 4                                 │
│  └── 特殊功能: 6                            │
│                                             │
│  系统测试 (12个)                             │
│  回归测试 (20个)                             │
│                                             │
│  总计: 124 个测试                            │
│  预计工作量: 30 人天 (4 周)                  │
│  覆盖率目标: 代码 85%, 功能 95%              │
└─────────────────────────────────────────────┘
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 讨论/计划

---


*Created: 2026-04-09*
*Category: DFPT Testing*
*Importance: ⭐⭐⭐⭐⭐*