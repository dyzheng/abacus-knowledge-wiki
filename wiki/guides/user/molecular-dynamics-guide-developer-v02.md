# ABACUS 分子动力学指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.4, Pages 164-179
> **提取日期**: 2026-04-13

---

## 章节结构

| 章节 | 页面 | 内容 |
|------|------|------|
| 2.4 | 164 | 分子动力学概述 |
| 2.4.1 | 164-170 | ABACUS分子动力学使用教程 |
| 2.4.2 | 174-176 | ABACUS+DeePMD-kit 机器学习分子动力学 |
| 2.4.3 | 176-179 | ABACUS+DPA-3 基于Bohrium平台 |

---

## ABACUS MD 使用教程 (Pages 164-170)

### 关键参数
| 参数 | 说明 | 典型值 |
|------|------|--------|
| calculation | 计算类型 | md |
| md_type | MD类型 | nve/nvt/npt |
| md_nstep | MD步数 | 1000-10000 |
| md_dt | 时间步长 (fs) | 1.0-2.0 |
| md_tfirst | 初始温度 (K) | 300 |
| md_tlast | 终止温度 (K) | 300 |
| md_tfreq | 温度耦合频率 | 0.025 |
| md_tchain | Nose-Hoover链长度 | 2-5 |
| cal_force | 计算受力 | 1 |
| cal_stress | 计算应力 | 1 (NPT时需要) |

### NVT MD 示例
```
calculation    md
md_type        nvt
md_nstep       1000
md_dt          1.0
md_tfirst      300
md_tlast       300
md_tfreq       0.025
md_tchain      3
cal_force      1
```

### NPT MD 示例
```
calculation    md
md_type        npt
md_nstep       1000
md_dt          1.0
md_tfirst      300
cal_stress     1
cal_force      1
msst_vis       0.028
```

### FIRE 算法 (结构优化)
```
calculation    md
md_type        fire
md_nstep       100
md_dt          1.0
```

## DeePMD-kit MLMD (Pages 174-176)

### 工作流
1. 用DFT生成训练数据
2. 用DeePMD-kit训练势函数
3. 用训练好的势函数进行MD

### 精度对比
- DeePMD势函数精度接近DFT
- 速度提升3-6个数量级

## DPA-3 模型 (Pages 176-179)

### 基于Bohrium平台
- 预训练大原子模型
- 开箱即用
- 支持微调

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.4, Pages 164-179*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
