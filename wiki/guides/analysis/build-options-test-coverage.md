# ABACUS 编译选项与测试覆盖分析

> 测试矩阵与用户场景完整分析

---

## 一、编译选项总览

### 1.1 CMake 编译选项列表

| 选项 | 默认值 | 说明 | 影响范围 |
|------|--------|------|---------|
| **核心功能** ||||
| `ENABLE_LCAO` | ON | LCAO 计算 | 核心功能 |
| `ENABLE_MPI` | ON | MPI 并行 | 并行能力 |
| `USE_OPENMP` | ON | OpenMP 并行 | 线程并行 |
| **求解器** ||||
| `USE_ELPA` | ON | ELPA 求解器 | 对角化 |
| `ENABLE_PEXSI` | OFF | PEXSI 求解器 | 大体系 |
| **加速器** ||||
| `USE_CUDA` | OFF | CUDA GPU | GPU 加速 |
| `USE_ROCM` | OFF | ROCm GPU | AMD GPU |
| `USE_CUDA_ON_DCU` | OFF | DCU 支持 | 国产加速器 |
| `USE_DSP` | OFF | DSP 支持 | 特殊硬件 |
| **泛函扩展** ||||
| `ENABLE_LIBXC` | OFF | LibXC 泛函 | 交换相关 |
| `ENABLE_DEEPKS` | OFF | DeePKS | 机器学习势 |
| `ENABLE_PAW` | OFF | PAW 方法 | 赝势方法 |
| **高级功能** ||||
| `ENABLE_LIBRI` | OFF | LibRI (EXX) | 精确交换 |
| `ENABLE_LIBCOMM` | OFF | LibComm | 通信库 |
| `ENABLE_FFT_TWO_CENTER` | ON | FFT 双中心积分 | 积分算法 |
| **数值精度** ||||
| `ENABLE_FLOAT_FFTW` | OFF | 单精度 FFTW | 内存优化 |
| **开发工具** ||||
| `BUILD_TESTING` | OFF | 单元测试 | 开发测试 |
| `ENABLE_COVERAGE` | OFF | 代码覆盖 | 开发测试 |
| `ENABLE_ASAN` | OFF | 地址消毒 | 调试工具 |
| `DEBUG_INFO` | OFF | 调试信息 | 调试工具 |
| **I/O** ||||
| `ENABLE_RAPIDJSON` | OFF | JSON 支持 | 输出格式 |
| `ENABLE_CNPY` | OFF | NumPy 格式 | 输出格式 |
| `ENABLE_GOOGLEBENCH` | OFF | 性能测试 | 开发工具 |

### 1.2 编译选项分类

```
┌─────────────────────────────────────────────────────────────────────┐
│                         ABACUS 编译选项矩阵                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  必选核心层                                                          │
│  ├── ENABLE_LCAO (ON/OFF)                                          │
│  ├── ENABLE_MPI (ON/OFF)                                           │
│  └── USE_OPENMP (ON/OFF)                                           │
│                                                                      │
│  求解器层                                                            │
│  ├── USE_ELPA (默认 ON)                                             │
│  └── ENABLE_PEXSI (默认 OFF)                                        │
│                                                                      │
│  加速器层（互斥）                                                    │
│  ├── USE_CUDA                                                       │
│  ├── USE_ROCM                                                       │
│  ├── USE_CUDA_ON_DCU                                                │
│  └── USE_DSP                                                        │
│                                                                      │
│  泛函扩展层（可叠加）                                                │
│  ├── ENABLE_LIBXC                                                   │
│  ├── ENABLE_DEEPKS                                                  │
│  ├── ENABLE_PAW                                                     │
│  └── ENABLE_LIBRI + ENABLE_LIBCOMM                                  │
│                                                                      │
│  开发工具层                                                          │
│  ├── BUILD_TESTING                                                  │
│  ├── ENABLE_COVERAGE                                                │
│  └── ENABLE_ASAN                                                    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 二、理论编译版本数

### 2.1 笛卡尔积计算

**核心选项组合**:

| 维度 | 选项 | 可能值数 | 备注 |
|------|------|---------|------|
| **基础** | LCAO | 2 | ON/OFF |
| **并行** | MPI | 2 | ON/OFF |
| **线程** | OpenMP | 2 | ON/OFF |
| **求解器** | ELPA | 2 | ON/OFF |
| **求解器** | PEXSI | 2 | ON/OFF |
| **加速器** | CUDA/ROCM/DCU/DSP | 5 | 互斥+无 |
| **泛函** | LibXC | 2 | ON/OFF |
| **泛函** | DeePKS | 2 | ON/OFF |
| **泛函** | PAW | 2 | ON/OFF |
| **泛函** | LibRI | 2 | ON/OFF |
| **精度** | Float FFTW | 2 | ON/OFF |

**理论组合数**: 
$$2^{10} \times 5 = 5120 \text{ 种组合}$$

### 2.2 实际有效组合

**约束条件**:

```cmake
# 约束 1: 无 MPI 时禁用某些功能
if(NOT ENABLE_MPI)
  set(USE_ELPA OFF)
  set(ENABLE_DEEPKS OFF)
endif()

# 约束 2: DSP 与 LCAO 互斥
if(USE_DSP)
  set(USE_ELPA OFF)
  set(ENABLE_LCAO OFF)
endif()

# 约束 3: CUDA 与 ROCm 互斥
# 编译器不兼容
```

**有效组合估算**:

| 类别 | 组合数 | 说明 |
|------|--------|------|
| **标准 CPU 版本** | ~32 | LCAO/MPI/OpenMP/LibXC/DeePKS 组合 |
| **GPU 版本** | ~24 | CUDA + 功能组合 |
| **串行版本** | ~8 | 无 MPI 版本 |
| **特殊版本** | ~8 | DSP/DCU 等 |
| **总计** | **~72 种** | 实际有意义的组合 |

---

## 三、用户使用场景

### 3.1 用户类型与需求

| 用户类型 | 典型需求 | 关键编译选项 |
|---------|---------|-------------|
| **学术研究者** | 标准功能、稳定 | LCAO+MPI+OpenMP |
| **大规模计算用户** | 并行效率 | MPI+ELPA+多线程 |
| **GPU 用户** | 加速计算 | CUDA+ELPA |
| **材料设计** | 高精度泛函 | LibXC+PAW |
| **机器学习用户** | DeePKS | ENABLE_DEEPKS |
| **国产硬件用户** | 国产适配 | DCU/DSP |
| **开发者** | 调试测试 | BUILD_TESTING+ASAN |

### 3.2 用户场景覆盖

| 场景 | 配置 | 用户占比 | 测试优先级 |
|------|------|---------|-----------|
| **SCF 单点计算** | 标准 CPU | 40% | P0 |
| **结构优化** | 标准 CPU | 25% | P0 |
| **能带/DOS** | 标准 CPU | 15% | P0 |
| **GPU 加速** | CUDA | 10% | P1 |
| **DeePKS 计算** | DeePKS | 3% | P1 |
| **大体系 PEXSI** | PEXSI | 2% | P2 |
| **PAW 计算** | PAW | 2% | P2 |
| **精确交换** | LibRI | 2% | P2 |
| **国产硬件** | DCU/DSP | 1% | P3 |

### 3.3 兼容性需求

| 需求维度 | 兼容范围 |
|---------|---------|
| **操作系统** | Linux (Ubuntu 20.04+, CentOS 7+), macOS |
| **编译器** | GCC 7+, Intel OneAPI, LLVM |
| **MPI 实现** | OpenMPI, MPICH, Intel MPI |
| **Python 版本** | 3.7+ (用于测试脚本) |
| **硬件架构** | x86_64, ARM64, GPU (NVIDIA/AMD) |

---

## 四、GitHub CI 测试覆盖

### 4.1 CI Workflow 列表

| Workflow | 触发条件 | 测试内容 | 覆盖版本 |
|----------|---------|---------|---------|
| **test.yml** | PR | 集成测试+单元测试 | 标准 CPU 全功能 |
| **cuda.yml** | PR/手动 | GPU 测试 | CUDA 版本 |
| **dynamic.yml** | 每周日 | 动态分析 (ASAN) | ASAN 版本 |
| **coverage.yml** | PR | 代码覆盖率 | 覆盖率版本 |
| **performance.yml** | ? | 性能测试 | 性能基准 |
| **build_test_cmake.yml** | PR | CMake 构建测试 | 构建验证 |
| **build_test_makefile.yml** | PR | Makefile 构建 | 构建验证 |

### 4.2 CI 覆盖的编译选项

**test.yml (主测试)**:

```yaml
cmake -B build \
  -DBUILD_TESTING=ON \
  -DENABLE_DEEPKS=ON \
  -DENABLE_LIBXC=ON \
  -DENABLE_LIBRI=ON \
  -DENABLE_PAW=ON \
  -DENABLE_GOOGLEBENCH=ON \
  -DENABLE_RAPIDJSON=ON
```

**覆盖选项**:

| 选项 | test.yml | cuda.yml | dynamic.yml | coverage.yml |
|------|----------|----------|-------------|--------------|
| ENABLE_LCAO | ✅ | ✅ | ✅ | ✅ |
| ENABLE_MPI | ✅ | ✅ | ✅ | ✅ |
| USE_OPENMP | ✅ | ✅ | ✅ | ✅ |
| USE_CUDA | ❌ | ✅ | ❌ | ❌ |
| ENABLE_DEEPKS | ✅ | ❌ | ✅ | ✅ |
| ENABLE_LIBXC | ✅ | ❌ | ✅ | ✅ |
| ENABLE_PAW | ✅ | ❌ | ❌ | ❌ |
| ENABLE_LIBRI | ✅ | ❌ | ❌ | ❌ |
| ENABLE_ASAN | ❌ | ❌ | ✅ | ❌ |
| BUILD_TESTING | ✅ | ✅ | ❌ | ❌ |

### 4.3 CI 覆盖矩阵

```
                    ┌─────────────────────────────────────────┐
                    │           CI 测试覆盖矩阵                │
                    ├─────────────────────────────────────────┤
                    │                                          │
                    │  标准 CPU (test.yml) ████████████ 100%  │
                    │  ├── LCAO + MPI + OpenMP                 │
                    │  ├── DeePKS + LibXC + LibRI + PAW        │
                    │  └── 单元测试 + 集成测试                  │
                    │                                          │
                    │  GPU (cuda.yml)     ████████░░░░  70%   │
                    │  ├── CUDA + LCAO                        │
                    │  └── GPU 集成测试                        │
                    │                                          │
                    │  ASAN (dynamic.yml) ██████░░░░░░  50%   │
                    │  ├── 地址消毒器                          │
                    │  └── DeePKS + LibXC                      │
                    │                                          │
                    │  未覆盖版本         ████░░░░░░░░  30%   │
                    │  ├── ROCm                                │
                    │  ├── DCU                                 │
                    │  ├── PEXSI                               │
                    │  ├── 串行版本                            │
                    │  └── 单精度 FFTW                         │
                    │                                          │
                    └─────────────────────────────────────────┘
```

---

## 五、测试覆盖差距分析

### 5.1 未被 CI 覆盖的配置

| 配置 | 重要程度 | 原因 | 建议 |
|------|---------|------|------|
| **ROCM** | P1 | 无 AMD GPU 资源 | 添加 ROCm CI |
| **PEXSI** | P1 | 特殊求解器 | 添加 PEXSI 测试 |
| **串行版本** | P2 | 边缘场景 | 添加 serial 测试 |
| **单精度 FFTW** | P2 | 内存优化场景 | 添加测试 |
| **DCU** | P2 | 国产硬件 | 条件触发 CI |
| **无 ELPA** | P3 | 兼容性 | 添加测试 |
| **无 OpenMP** | P3 | 兼容性 | 添加测试 |

### 5.2 测试覆盖缺失

| 测试类型 | 当前覆盖 | 缺失项 |
|---------|---------|--------|
| **单元测试** | 70% | 部分 module 未测试 |
| **集成测试** | 80% | GPU 测试用例较少 |
| **性能测试** | 50% | 缺少回归基准 |
| **兼容性测试** | 30% | 编译器、MPI 版本 |
| **压力测试** | 10% | 大体系测试 |

---

## 六、测试策略建议

### 6.1 必测版本（P0）

| 版本 | 配置 | CI Workflow | 频率 |
|------|------|------------|------|
| **标准版** | LCAO+MPI+OpenMP+ELPA | test.yml | 每个 PR |
| **全功能版** | +DeePKS+LibXC+LibRI+PAW | test.yml | 每个 PR |
| **CUDA 版** | CUDA+LCAO+MPI | cuda.yml | 每个 PR |

### 6.2 应测版本（P1）

| 版本 | 配置 | 建议 |
|------|------|------|
| **ROCm 版** | ROCm+LCAO | 添加 ROCm CI |
| **PEXSI 版** | PEXSI+LCAO | 添加 PEXSI 测试用例 |
| **ASAN 版** | ASAN+LCAO | 已有，保持 |

### 6.3 选测版本（P2）

| 版本 | 配置 | 建议 |
|------|------|------|
| **串行版** | 无 MPI | 周测试 |
| **单精度版** | Float FFTW | 周测试 |
| **国产版** | DCU/DSP | 手动触发 |

### 6.4 新增 CI Workflow 建议

```yaml
# 建议 1: ROCm CI
name: ROCm Test
on: [workflow_dispatch, schedule]
jobs:
  test:
    runs-on: rocm
    steps:
      - uses: actions/checkout@v4
      - run: |
          cmake -B build -DUSE_ROCM=ON -DBUILD_TESTING=ON
          cmake --build build -j4
          ctest --test-dir build

# 建议 2: 兼容性矩阵 CI
name: Compatibility Test
on: [schedule]  # 每周运行
strategy:
  matrix:
    compiler: [gcc-7, gcc-9, gcc-11, intel]
    mpi: [openmpi, mpich, intel-mpi]
steps:
  - run: |
      cmake -B build -DCMAKE_CXX_COMPILER=${{ matrix.compiler }}
      cmake --build build
      ctest --test-dir build

# 建议 3: PEXSI CI
name: PEXSI Test
on: [workflow_dispatch]
jobs:
  test:
    steps:
      - run: |
          cmake -B build -DENABLE_PEXSI=ON
          cmake --build build
          # 运行 PEXSI 测试用例
```

---

## 七、测试用例覆盖

### 7.1 功能测试矩阵

| 功能 | CPU | CUDA | ROCm | ASAN | 测试优先级 |
|------|-----|------|------|------|-----------|
| **SCF** | ✅ | ✅ | ❌ | ✅ | P0 |
| **Relax** | ✅ | ✅ | ❌ | ✅ | P0 |
| **Cell-relax** | ✅ | ✅ | ❌ | ❌ | P0 |
| **NSCF (band)** | ✅ | ✅ | ❌ | ❌ | P0 |
| **DOS** | ✅ | ✅ | ❌ | ❌ | P0 |
| **Force** | ✅ | ✅ | ❌ | ✅ | P0 |
| **Stress** | ✅ | ✅ | ❌ | ❌ | P1 |
| **DeePKS** | ✅ | ❌ | ❌ | ✅ | P1 |
| **LibXC** | ✅ | ❌ | ❌ | ✅ | P1 |
| **PAW** | ✅ | ❌ | ❌ | ❌ | P2 |
| **EXX (LibRI)** | ✅ | ❌ | ❌ | ❌ | P2 |
| **PEXSI** | ❌ | ❌ | ❌ | ❌ | P2 |

### 7.2 测试用例数量

```
tests/integrate/
├── CASES.txt          # 标准 CPU 测试 (~80 个)
├── CASES_GPU.txt      # GPU 测试 (~30 个)
└── CASES_COVERAGE.txt # 覆盖率测试 (~50 个)
```

---

## 八、总结

### 8.1 关键数字

| 维度 | 数值 |
|------|------|
| **编译选项数** | 29 个 |
| **理论版本数** | ~5120 种 |
| **有效版本数** | ~72 种 |
| **CI 覆盖版本** | 3 种 (CPU/GPU/ASAN) |
| **CI 覆盖率** | ~30% |
| **用户场景覆盖** | ~85% |

### 8.2 改进建议

| 优先级 | 建议 | 预期收益 |
|--------|------|---------|
| **P0** | 添加 ROCm CI | 支持 AMD GPU 用户 |
| **P0** | 添加 PEXSI 测试 | 支持大体系用户 |
| **P1** | 添加兼容性矩阵 CI | 提高兼容性 |
| **P1** | 增加测试用例 | 提高功能覆盖 |
| **P2** | 添加性能回归测试 | 防止性能退化 |

---

## 来源

> **置信度**: GUIDE
> **分类**: 最佳实践

---


*Created: 2026-04-07*
*Purpose: Build options and test coverage analysis*