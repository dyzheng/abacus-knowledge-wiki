# ABACUS 后处理详细指南 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 2.7, Pages 223-293
> **提取日期**: 2026-04-13

---

## 2.7.1 Atomkit 计算态密度和能带 (pp.223-229)

### 输入参数设置
```
calculation    nscf
out_wfc_lcao   1
out_chg        1
```

### 后处理步骤
1. 运行SCF计算得到电荷密度
2. 运行NSCF计算得到波函数
3. 用Atomkit处理输出文件计算DOS和能带

---

## 2.7.2 PDOS计算 (pp.230-233)

### 参数设置
```
out_wfc_lcao   1
cal_dos        1
```

---

## 2.7.3 电荷密度和波函数可视化 (pp.234-242)

### 输出设置
```
out_chg        1        # 输出电荷密度
out_wfc_pw     1        # 输出PW波函数
out_wfc_lcao   1        # 输出LCAO波函数
```

### 可视化软件
- VESTA (推荐)
- VMD
- PyMOL

---

## 2.7.4 ELF电子局域函数 (pp.243-250)

### 参数设置
```
calculation    nscf
out_chg        1
```

---

## 2.7.5 Bader Charge (pp.251-254)

### 流程
1. ABACUS输出电荷密度
2. 用Bader程序分析
3. 得到原子电荷

### 结果解读
- ACF.dat包含Bader电荷
- CHARGE列是Bader电荷
- 与赝势z_valence相减得到净电荷

---

## 2.7.6 弹性常数 (pp.255-262)

### ABACUS+pymatgen流程
1. 用pymatgen生成变形结构
2. ABACUS计算各变形下的应力
3. 拟合得到弹性常数矩阵

---

## 2.7.7 Phonopy声子谱 (pp.263-268)

### 流程
1. Phonopy生成超胞和位移结构
2. ABACUS计算受力
3. Phonopy构建力常数矩阵
4. 计算声子谱

### 关键命令
```bash
phonopy -d --dim="2 2 2"    # 生成位移结构
phonopy -f FORCE_SETS        # 读取受力
phonopy -p band.conf         # 计算声子谱
```

---

## 2.7.8 Phonopy热力学性质 (pp.268-269)

- 吉布斯自由能
- 热容
- 熵

---

## 2.7.9 ShengBTE晶格热导率 (pp.269-272)

### 需要
- 二阶力常数 (Phonopy)
- 三阶力常数

---

## 2.7.10 Wannier90 (pp.273-275)

### 用途
- 紧束缚模型构建
- 能带反折叠

---

## 2.7.11 Candela (pp.276-286)

### 功能
- 电子/热导率计算
- 基于随机波函数DFT方法

### 关键参数
```
dr           时间步长
msd_t        总时间
msd_dt       时间间隔
ele_select   电子选择参数
```

---

## 2.7.12 USPEX接口 (pp.286-287)

结构预测接口。

---

## 2.7.13 Hefei NAMD (pp.287-293)

非绝热分子动力学模拟。

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 2.7, Pages 223-293*


## 来源

> **置信度**: GUIDE
> **分类**: 通用

---
