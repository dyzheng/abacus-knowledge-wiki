# ABACUS 后处理指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.7, Pages 223-293
> **提取日期**: 2026-04-13

---

## 章节结构

| 章节 | 页面 | 内容 |
|------|------|------|
| 2.7.1 | 223-229 | Atomkit计算态密度和能带 |
| 2.7.2 | 230-233 | 计算PDOS |
| 2.7.3 | 234-242 | 电荷密度和波函数及可视化 |
| 2.7.4 | 243-250 | 电子局域函数ELF |
| 2.7.5 | 251-254 | Bader charge分析 |
| 2.7.6 | 255-262 | pymatgen计算弹性常数 |
| 2.7.7 | 263-268 | Phonopy计算声子谱 |
| 2.7.8 | 268-269 | Phonopy计算热力学性质 |
| 2.7.9 | 269-272 | ShengBTE计算晶格热导率 |
| 2.7.10 | 273-275 | Wannier90使用教程 |
| 2.7.11 | 276-286 | Candela使用教程 |
| 2.7.12 | 286-287 | USPEX接口教程 |
| 2.7.13 | 287-293 | Hefei NAMD使用教程 |

---

## 态密度和能带 (Pages 223-233)

### ABACUS+Atomkit
- 使用`out_wfc_lcao`参数输出波函数
- 用Atomkit工具后处理计算DOS和能带

### 关键参数
| 参数 | 说明 | 值 |
|------|------|------|
| out_wfc_lcao | 输出LCAO波函数 | 1 |
| out_chg | 输出电荷密度 | 1 |
| cal_dos | 计算态密度 | 1 |
| cal_band | 计算能带 | 1 |

### PDOS计算 (Pages 230-233)
- 投影态密度
- 按原子和轨道分解

## 电荷密度和波函数可视化 (Pages 234-242)

### 输出格式
- cube格式
- xsf格式

### 可视化软件
- VESTA
- VMD
- PyMOL

## ELF (Pages 243-250)

电子局域函数计算，用于分析化学键和电子局域性。

## Bader Charge (Pages 251-254)

### 流程
1. ABACUS输出电荷密度
2. 用Bader程序分析
3. 得到原子电荷

### 结果解读
- ACF.dat包含Bader电荷分析结果
- CHARGE列是Bader电荷
- 与赝势z_valence相减得到净电荷

## 弹性常数 (Pages 255-262)

### ABACUS+pymatgen
- 用pymatgen生成变形结构
- ABACUS计算各变形下的应力
- 拟合得到弹性常数

## 声子谱 (Pages 263-268)

### ABACUS+Phonopy
- Phonopy生成超胞和位移结构
- ABACUS计算受力
- Phonopy构建力常数矩阵
- 计算声子谱

## 晶格热导率 (Pages 269-272)

### ABACUS+ShengBTE
- 需要二阶和三阶力常数
- 计算声子散射率
- 求解BTE得到热导率

## Wannier90 (Pages 273-275)

紧束缚模型构建和能带反折叠。

## Candela (Pages 276-286)

### 功能
- 电子/热导率计算
- 基于随机波函数DFT方法

### 关键参数
| 参数 | 说明 |
|------|------|
| dr | 时间步长 |
| msd_t | 总时间 |
| msd_dt | 时间间隔 |
| ele_select | 电子选择参数 |

## Hefei NAMD (Pages 287-293)

非绝热分子动力学模拟。

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.7, Pages 223-293*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
