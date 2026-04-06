# Fe₂O₃ 弛豫案例

> 来源类型: 计算案例
> 来源路径: abacus-skill-iteration/demo-case/iteration-1/
> 来源日期: 2026-04-06

---

## 案例摘要

Fe₂O₃（三氧化二铁）结构弛豫计算案例，展示磁性材料的典型参数配置。

---

## 计算配置

| 参数 | 值 | 说明 |
|------|-----|------|
| **材料** | Fe₂O₃ | 磁性氧化物 |
| **计算类型** | relax | 结构优化 |
| **ecutwfc** | 55 Ry | 中等截断能 |
| **scf_nmax** | 200 | 较多迭代次数 |
| **relax_nmax** | 50 | 弛豫步数 |
| **mixing_type** | broyden | 混合方法 |
| **mixing_beta** | 0.4 | 混合参数 |
| **nspin** | 2 | 自旋极化 |

---

## INPUT 文件

```
INPUT_PARAMETERS
#Parameters (1.General)
suffix                  Fe2O3
calculation             relax
ntype                   2
nbands                  80
symmetry                1

#Parameters (2.Iteration)
ecutwfc                 55
scf_thr                 1.0e-6
scf_nmax                200
relax_nmax              50

#Parameters (3.Basis)
basis_type              pw

#Parameters (4.Smearing)
smearing_method         gaussian
smearing_sigma          0.01

#Parameters (5.Mixing)
mixing_type             broyden
mixing_beta             0.4

#Parameters (6.Magnetism)
nspin                   2
```

---

## 经验总结

### 参数分析

1. **ecutwfc = 55 Ry**: 
   - 对于 Fe₂O₃ 可能偏低
   - 建议增加到 80-100 Ry

2. **mixing_beta = 0.4**:
   - 对于磁性体系偏高
   - 建议降低到 0.2-0.3

3. **scf_nmax = 200**:
   - 足够的迭代次数
   - 适合收敛困难的体系

---

## 关联 wiki 页面

- [[Fe]]: 铁元素参数推荐
- [[ecutwfc]]: 截断能参数说明
- [[scf_nmax]]: SCF 迭代次数说明
- [[mixing_beta]]: 混合参数说明

---

*Created: 2026-04-06*