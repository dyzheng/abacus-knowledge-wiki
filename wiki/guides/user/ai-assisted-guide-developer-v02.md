# ABACUS AI辅助功能指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.5, Pages 180-204
> **提取日期**: 2026-04-13

---

## 章节结构

| 章节 | 页面 | 内容 |
|------|------|------|
| 2.5 | 180 | AI辅助功能概述 |
| 2.5.1 | 180-188 | ABACUS+DPGEN 使用教程 |
| 2.5.2 | 189-198 | DeePKS-ES 介绍及使用教程 |
| 2.5.3 | 199-204 | DeePKS案例教程：Rh(111)表面CO吸附 |

---

## DPGEN 使用教程 (Pages 180-188)

### DPGEN 工作流
1. **初始化**: 生成初始构型
2. **训练**: 训练DeePMD势函数
3. **探索**: 用势函数进行MD探索构型空间
4. **标注**: 用DFT计算新构型的能量和受力
5. **迭代**: 重复训练-探索-标注直到收敛

### 关键参数
| 参数 | 说明 | 典型值 |
|------|------|--------|
| type_map | 原子类型 | ['Si', 'O'] |
| numbs | 原子数 | [64] |
| scale | 晶胞缩放 | [0.8, 1.2] |
| init_fp_iters | 初始化DFT迭代 | 100 |
| train_fp_iters | 训练DFT迭代 | 100 |

## DeePKS-ES (Pages 189-198)

### 概述
DeePKS-ES (Deep Learning Kit for ab-initio Kohn-Sham - Electron Structure) 是基于深度学习的电子结构计算方法。

### 核心思想
- 用神经网络修正DFT的交换关联泛函
- 提高DFT精度，接近高精度方法（如杂化泛函）

### 使用流程
1. 准备训练数据（高精度参考）
2. 训练DeePKS模型
3. 在ABACUS中使用训练好的模型

### 示例参数
```
scf_thr        1e-8
mixing_type    broyden
cal_force      1
```

## DeePKS 案例：Rh(111)表面CO吸附 (Pages 199-204)

### 案例概述
- 体系：Rh(111)表面CO吸附
- 目标：用DeePKS提高吸附能精度
- 参考：高精度DFT计算结果

### 结果
- DeePKS显著改善吸附能精度
- 计算代价远低于杂化泛函

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.5, Pages 180-204*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
