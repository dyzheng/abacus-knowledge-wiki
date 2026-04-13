# ABACUS 编译详细步骤 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1
> **提取日期**: 2026-04-13

---

## GCC 编译 (pp.15-20)

### 基本要求
- GCC 编译器
- CMake 构建系统
- 基础依赖库 (BLAS, LAPACK, ScaLAPACK, FFTW, ELPA等)

### 编译步骤
```bash
# 安装依赖 (Ubuntu)
sudo apt install build-essential cmake libblas-dev liblapack-dev \
    libscalapack-mpi-dev libfftw3-dev libelpa-dev libxc-dev

# 编译
mkdir build && cd build
cmake ..
make -j
```

---

## Intel oneAPI 2024/2025 编译 (pp.18-25)

### 重要变更
- **2024.0** 开始使用新目录布局
- 使用 `setvars.sh` 和 `oneapi-vars.sh` 配置环境
- **2024.0** 开始，原先的classical编译器停止使用

### 环境配置
```bash
# Intel oneAPI 2024+ 环境配置
source /opt/intel/oneapi/setvars.sh
# 或
source /opt/intel/oneapi/compiler/latest/env/vars.sh
```

### 编译器
- `icx` / `icpx` - C/C++编译器
- `ifx` - Fortran编译器

---

## Intel oneAPI 旧版编译 (pp.26-37)

### 适用场景
- 使用2024.0之前的Intel编译器版本
- 需要classical编译器 (icc/ifort)

### 环境配置
```bash
# Intel oneAPI 旧版环境配置
source /opt/intel/bin/compilervars.sh intel64
```

---

## Toolchain 编译 - Intel (pp.38-52)

### 概述
Toolchain是ABACUS提供的自动化编译脚本，自动下载和编译所有依赖。

### 使用方法
```bash
# 进入toolchain目录
cd tools/toolchain/

# 运行Intel toolchain
bash build_abacus_intel.sh
```

### 自动编译的依赖
- BLAS/LAPACK
- ScaLAPACK
- FFTW
- ELPA
- LibXC
- LibRI (可选)

---

## Toolchain 编译 - AMD (pp.53-62)

### 概述
使用AMD编译器和AOCL库进行编译。

### 使用方法
```bash
cd tools/toolchain/
bash build_abacus_amd.sh
```

### 支持的GPU
- AMD GPU (ROCm)

---

## Nvidia GPU 编译 (pp.63-66)

### 要求
- Nvidia GPU (支持CUDA)
- CUDA Toolkit
- cuBLAS, cuSOLVER等CUDA库

### 编译选项
```bash
cmake -DENABLE_CUDA=ON ..
make -j
```

---

## LCAO GPU 版本 (pp.64-72)

### 概述
LCAO基组GPU版本使用说明。

### 性能提升
- LCAO计算在GPU上可显著加速
- 适合大体系计算

---

## 超算环境编译建议 (pp.73-78)

### 建议
- 使用超算提供的编译环境
- 注意MPI库的兼容性
- 建议使用Toolchain简化依赖管理
- 评估并行效率后再提交大规模计算

---

## 曙光DCU/AMD 编译 (pp.79-83)

### 概述
在曙光DCU集群和AMD显卡上的编译与使用方法。

---

## -i/-I/--info 功能 (pp.79-80)

### 使用说明
```bash
./abacus -i      # 显示编译信息
./abacus -I      # 显示详细信息
./abacus --info  # 显示所有信息
```

### 显示内容
- 编译选项
- 依赖库版本
- 支持的加速方式
- Git版本信息

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1, Pages 15-90*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
