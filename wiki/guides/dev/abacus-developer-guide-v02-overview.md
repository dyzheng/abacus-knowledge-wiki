# ABACUS 开发者手册 V0.2 概览

> **来源**: `_ABACUS_Developer_V0p2.pdf` (435页, 北京大学, 2026年2月)
> **提取日期**: 2026-04-13

---

## 文档基本信息

- **标题**: 原子算筹（ABACUS）软件使用和开发手册 V0.2
- **作者**: ABACUS 爱好者
- **组织**: 北京大学
- **日期**: 2026年2月6日
- **页数**: 435页
- **素材来源**: [ABACUS线上中文文档](https://mcresearch.github.io/abacus-user-guide/)

## 文档结构

| 章节 | 页码范围 | 内容概述 | 主要子章节 |
|------|---------|---------|-----------|
| 第1章 介绍 | 4-17 | 基本介绍、新闻稿、版本说明 | 1.1 基本介绍, 1.2 新闻稿 |
| 第2章 用户 | 18-293 | 编译、建模、DFT、MD、后处理 | 2.1 编译, 2.2 建模, 2.3 KS-DFT, 2.4 MD, 2.5 AI辅助, 2.6 特色功能, 2.7 后处理 |
| 第3章 教程 | 294-314 | 表面计算专题 | 3.1 表面计算（六部分） |
| 第4章 测试 | 315-327 | 典型算例 | 4.1.1 10个典型算例 |
| 第5章 开发 | 328-434 | 开发规范、模块介绍 | 5.1 基础规范, 5.2 模块介绍, 5.3 Pyabacus |

## 常用缩写

| 缩写 | 全称 | 说明 |
|------|------|------|
| PW | Plane Wave | 平面波基组 |
| NAO | Numerical Atomic Orbitals | 数值原子轨道 |
| LCAO | Linear Combination of Atomic Orbitals | 线性组合原子轨道，ABACUS中指NAO |
| SCF | Self-Consistent Field | 自洽场计算 |
| MD | Molecular Dynamics | 分子动力学 |
| TDDFT | Time-Dependent DFT | 含时密度泛函理论 |

## 关键资源链接

| 资源 | 链接 |
|------|------|
| 官网 | http://abacus.ustc.edu.cn/ |
| GitHub | https://github.com/deepmodeling/abacus-develop |
| Gitee镜像 | https://gitee.com/deepmodeling/abacus-develop |
| 线上文档 | https://abacus.deepmodeling.com/en/latest/ |
| 中文文档 | https://mcresearch.github.io/abacus-user-guide/ |
| 社区讨论 | https://github.com/deepmodeling/abacus-develop/issues |
| QQ群 | 759914681 |

## 计算前准备清单

### PW计算需要的文件
1. **INPUT** - 计算参数控制
2. **STRU** - 晶胞、原子信息和赝势
3. **KPT** - 布里渊区K点信息

### LCAO计算额外需要的文件
4. **数值原子轨道文件** - 下载地址: https://abacus.ustc.edu.cn/pseudo/list.htm
   - 注意：轨道文件要和对应的赝势相匹配

## 关键单位换算

| 转换 | 关系 |
|------|------|
| 长度 | 1 Å = 1.8897259886 Bohr |
| 能量 | 1 Ry = 13.605703976 eV |
| VASP→ABACUS | eV → Ry（能量截断值） |

## 基组选择建议

| 场景 | 推荐基组 | 说明 |
|------|---------|------|
| 小体系固体（<50原子） | PW | 效率较高 |
| 大体系（>50原子） | LCAO | 效率更高 |
| 小分子 | 需要BSSE修正 | 局域轨道有BSSE误差 |
| 固体 | LCAO可用较短轨道 | 近邻原子使基组更完备 |

### LCAO基组注意事项
- LCAO局域轨道长度一般在6-10 au之间
- 截断越长精度越高，但计算量和内存显著增加
- SZ（single zeta）结果一般不收敛，至少需要DZP
- LCAO的Ecut只增加格点积分精度，不增加基组完备性

## 常见问题速查

| 问题 | 答案 |
|------|------|
| ABACUS和ABAQUS的关系？ | ABACUS=原子算筹（算盘），DFT软件；ABAQUS=有限元分析软件 |
| 是否收费？ | 软件开源免费，需自备计算资源 |
| 谁可以成为开发者？ | 所有人，代码修改记录完全公开 |
| KPT什么时候不适用？ | DPGEN建议用kspacing；LCAO gamma_only时KPT不起作用 |
| 换赝势后需重测什么？ | 能量截断值Ecut收敛性 |
| 换晶胞后需重测什么？ | K点收敛性 |
| 换泛函后需重测什么？ | K点不需要重测 |
| 如何验证不同软件结构一致？ | 对比Ewald能量（精确到小数点后10位） |

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 1, Pages 4-17*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
