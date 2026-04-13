# ABACUS 编译指南汇总 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1, Pages 18-90
> **提取日期**: 2026-04-13

---

## 编译方式概览

| 编译方式 | 页面 | 适用场景 |
|---------|------|---------|
| GCC 编译 | 18-20 | 通用Linux环境 |
| Intel oneAPI 2024/2025 | 21-25 | Intel新一代编译器 |
| Intel oneAPI (旧版) | 26-37 | 老版本Intel编译器 |
| Toolchain - GCC | 38-40 | 自动化工具链(GCC) |
| Toolchain - Intel | 41-52 | 自动化工具链(Intel) |
| Toolchain - AMD | 53-62 | 自动化工具链(AMD) |
| Nvidia GPU | 63-66 | GPU加速计算 |
| LCAO GPU | 67-75 | LCAO基组GPU加速 |
| 超算环境建议 | 76-83 | 超算集群编译 |
| 曙光DCU/AMD | 84-90 | 国产超算环境 |
| -i/-I/--info功能 | 79-80 | 编译信息查询 |

## GCC 编译 (Pages 18-20)

### Ubuntu 20.04 示例
```bash
# 安装依赖
sudo apt install build-essential cmake libblas-dev liblapack-dev libscalapack-mpi-dev libfftw3-dev libelpa-dev

# 编译
mkdir build && cd build
cmake ..
make -j
```

## Intel oneAPI 2024/2025 (Pages 21-25)

### 重要变更
- **2024.0** 开始使用新目录布局，环境配置方式改变
- 使用 `setvars.sh` 和 `oneapi-vars.sh` 配置环境
- **2024.0** 开始，原先的classical编译器停止使用

### 环境配置
```bash
source /opt/intel/oneapi/setvars.sh
# 或使用
source /opt/intel/oneapi/compiler/latest/env/vars.sh
```

### 编译器
- `icx` / `icpx` - C/C++编译器
- `ifx` - Fortran编译器

## Toolchain 编译 (Pages 38-62)

Toolchain是ABACUS提供的自动化编译脚本，自动下载和编译所有依赖。

### Toolchain (1) - GCC
- 适用于通用Linux环境
- 自动编译所有依赖库

### Toolchain (2) - Intel (Pages 41-52)
- 使用Intel编译器
- 利用Intel MKL等优化库

### Toolchain (3) - AMD (Pages 53-62)
- 使用AMD编译器和AOCL库
- 支持AMD GPU (ROCm)

## Nvidia GPU 编译 (Pages 63-66)

### 要求
- Nvidia GPU (支持CUDA)
- CUDA Toolkit
- cuBLAS, cuSOLVER等CUDA库

## LCAO GPU 版本 (Pages 67-75)

LCAO基组GPU版本使用说明，包括配置示例和性能对比。

### 性能对比示例
| 体系 | CPU时间 | GPU时间 | 加速比 |
|------|---------|---------|--------|
| 示例体系 | - | - | ~5-10x |

## 超算环境编译建议 (Pages 76-83)

- 使用超算提供的编译环境
- 注意MPI库的兼容性
- 建议使用Toolchain简化依赖管理

## -i/-I/--info 功能 (Pages 79-80)

ABACUS的-i/-I/--info功能用于查看编译信息和配置参数。

```bash
./abacus -i    # 显示编译信息
./abacus -I    # 显示详细信息
./abacus --info # 显示所有信息
```

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1, Pages 18-90*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
