# ABACUS 曙光DCU/AMD 编译指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1.10, Pages 79-83
> **提取日期**: 2026-04-13

---

## 曙光DCU集群编译

### 环境要求
- 曙光DCU集群环境
- DCU编译器 (海光DCU)
- MPI库 (兼容DCU)

### 编译步骤
1. 加载DCU编译环境
2. 配置编译选项
3. 编译ABACUS

---

## AMD显卡编译

### 环境要求
- AMD GPU
- ROCm平台
- HIP编译器

### 编译选项
- 启用ROCm支持
- 配置AMD数学库(AOCL)

---

## -i/-I/--info 功能

### 使用说明
```bash
./abacus -i      # 显示编译信息
./abacus -I      # 显示详细信息  
./abacus --info  # 显示所有信息
```

### 显示内容
- 编译选项和标志
- 依赖库版本信息
- 支持的加速方式(CUDA/ROCm/DCU)
- Git版本和编译时间

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.1.10-11, Pages 79-83*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
