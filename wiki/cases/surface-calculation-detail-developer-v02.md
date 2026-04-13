# ABACUS 表面计算详细参数 (V0.2)

> **来源**: `_ABACUS_Developer_V0p2.pdf` Chapter 3.1, Pages 291-314
> **提取日期**: 2026-04-13

---

## 3.1.1 静电势和功函数 (pp.291-293)

### 关键参数
```
out_pot    1    # 输出静电势
```

### 计算步骤
1. 构建表面模型（加真空层）
2. 计算平面平均静电势
3. 真空能级减去费米能级得到功函数

---

## 3.1.2 偶极修正 (pp.294-296)

### 关键参数
```
dipole_corr    1    # 开启偶极修正
dipole_dir     3    # 偶极方向 (垂直于表面)
```

---

## 3.1.3 表面能计算 (pp.297-299)

### 公式
```
E_surface = (E_slab - n * E_bulk) / (2 * A)
```

---

## 3.1.4 表面缺陷能和吸附能 (pp.300-302)

### 缺陷能
```
E_defect = E_slab_defect - E_slab_perfect + E_atom
```

### 吸附能
```
E_ads = E_slab+adsorbate - E_slab - E_adsorbate
```

---

## 3.1.5 外加电场 (pp.303-307)

### 关键参数
```
efield_pos_dec    0.95    # 电场位置
efield_amp        0.1     # 电场强度
```

---

## 3.1.6 补偿电荷 (pp.308-314)

### 关键参数
```
efield_pos_max    0.0019440124
efield_pos_dec    0.95
nelec             0.7     # 补偿电子数
```

---

*Source: `_ABACUS_Developer_V0p2.pdf` Chapter 3.1, Pages 291-314*


## 来源

> **置信度**: INFERRED (0.8)

---
