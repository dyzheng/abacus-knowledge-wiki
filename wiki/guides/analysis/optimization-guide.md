# ABACUS 计算优化建议大全

> 基于知识库的系统化优化指南

---

## 一、SCF 收敛优化

### 问题诊断流程

```
SCF 不收敛?
    │
    ├── drho 震荡?
    │       └── 检查 mixing_beta (↓)
    │
    ├── drho 不下降?
    │       └── 检查初始电荷、结构
    │
    ├── 能量震荡?
    │       └── 检查 mixing_type, mixing_beta
    │
    └── 完全发散?
            └── 检查结构合理性、赝势
```

### 参数优化

| 参数 | 问题 | 推荐调整 |
|------|------|---------|
| **mixing_beta** | drho 震荡 | 0.1 → 0.05 → 0.01 |
| **mixing_ndim** | 收敛慢 | 8 → 12 → 16 |
| **scf_nmax** | 不收敛 | 100 → 200 → 500 |
| **scf_thr** | 精度不够 | 1e-6 → 1e-7 → 1e-8 |
| **mixing_type** | 金属体系 | plain → broyden → pulay |

### 体系类型推荐

```
# 金属体系
mixing_type       broyden
mixing_beta       0.1
smearing_method   mp
smearing_sigma    0.02

# 半导体/绝缘体
mixing_type       pulay
mixing_beta       0.4
scf_thr           1e-7

# 磁性材料
nspin             2
mixing_beta       0.2
mixing_beta_mag   1.6

# 表面/界面
mixing_beta       0.1
scf_nmax          200
```

---

## 二、结构优化优化

### 弛豫参数

| 参数 | 快速预弛豫 | 标准弛豫 | 高精度弛豫 |
|------|-----------|---------|-----------|
| **force_thr_ev** | 0.05 | 0.01 | 0.001 |
| **relax_nmax** | 30 | 50 | 100 |
| **relax_method** | sd | cg | cg |
| **relax_new** | false | true | true |

### 方法选择

| 体系特征 | relax_method | 原因 |
|---------|-------------|------|
| **接近极小** | bfgs | 利用 Hessian 信息，收敛快 |
| **远离极小** | sd | 稳定但慢 |
| **通用** | cg | 平衡稳定和效率 |
| **复杂势能面** | cg | 避免陷入局部极小 |

### 晶胞优化

```
# cell-relax 推荐设置
calculation       cell-relax
stress_thr        0.5
relax_nmax        100
relax_method      cg
fixed_axes        None  # 或 volume, shape, area
```

---

## 三、精度优化

### 截断能选择

| 体系类型 | ecutwfc (Ry) | ecutrho (Ry) | 说明 |
|---------|-------------|--------------|------|
| **快速测试** | 30 | 120 | 预览结果 |
| **标准计算** | 50 | 200 | 大多数情况 |
| **高精度** | 80 | 320 | 能量精度要求高 |
| **极高精度** | 100 | 400 | 极高精度需求 |

### k 点网格

```
# 经验公式
k_grid ≈ (2π / (a × resolution))^3

# 推荐
绝缘体: resolution = 0.04 Å⁻¹
金属:   resolution = 0.02 Å⁻¹

# 示例 (10 Å 晶胞)
绝缘体: 6×6×6
金属:   12×12×12
```

### 收敛测试

```
# 能量收敛测试脚本
for ecut in 40 50 60 70 80; do
    # 修改 ecutwfc
    # 运行计算
    # 记录能量
done

# k 点收敛测试
for nk in 4 6 8 10 12; do
    # 修改 KPT
    # 运行计算
    # 记录能量
done
```

---

## 四、性能优化

### 求解器选择

| 体系大小 | 推荐求解器 | 说明 |
|---------|-----------|------|
| **< 500 原子** | genelpa | 最快 |
| **500-2000 原子** | genelpa + 多进程 | 并行加速 |
| **2000-5000 原子** | scalapack_gvx | 稳定 |
| **> 5000 原子** | pexsi | 避免对角化 |

### 并行参数

```
# MPI 并行
mpirun -np 64 abacus

# KPAR 设置 (多 k 点并行)
# 推荐: KPAR = np / (合适的对角化进程数)
# 例如: np=64, 对角化需要 16 进程 → KPAR=4

# LCAO 并行
KPAR_LCAO        4  # k 点并行数
```

### 内存优化

```
# 减少内存占用
nb2d             16   # (默认自动设置)
search_radius    15   # (限制原子对搜索)

# 大体系内存估算
HR 内存 ≈ nlocal² × (邻居比例) × sizeof(double)
      ≈ 10000² × 0.01 × 8 ≈ 800 MB
```

### GPU 加速

```
# GPU 参数
device           gpu
ks_solver        cusolver

# 网格积分 GPU
bx, by, bz       2, 2, 2
nstream          4  # CUDA 流数量
```

---

## 五、特定体系优化

### 金属体系

```
# INPUT
calculation       scf
smearing_method   mp
smearing_sigma    0.02
mixing_beta       0.1
mixing_type       broyden
ecutwfc           50
# KPT: 密 k 点网格
```

### 磁性材料

```
# INPUT
nspin             2
mixing_beta       0.2
mixing_beta_mag   1.6
# STRU: 设置初始磁矩
```

### 表面/界面

```
# INPUT
mixing_beta       0.1
scf_nmax          200
# STRU: 真空层 > 15 Å
```

### 大体系

```
# INPUT
ks_solver         pexsi
nb2d              32
search_radius     12
# 减小 k 点密度
```

### 强关联体系 (DFT+U)

```
# INPUT
dft_plus_u        1
hubbard_u         Fe 4.0
mixing_beta       0.1
scf_nmax          200
```

---

## 六、常见问题解决

### SCF 不收敛

| 症状 | 可能原因 | 解决方案 |
|------|---------|---------|
| **drho 震荡** | mixing_beta 太大 | 减小到 0.1 以下 |
| **drho 不下降** | 初始电荷差 | 使用原子电荷或读取电荷 |
| **能量跳变** | 欠收敛 | 减小 diag_ethr |
| **完全发散** | 结构不合理 | 检查键长、角度 |

### 弛豫不收敛

| 症状 | 可能原因 | 解决方案 |
|------|---------|---------|
| **力不收敛** | 阈值太严 | 放宽 force_thr |
| **能量上升** | 步长太大 | 减小 trust_radius |
| **结构扭曲** | 初始结构差 | 分步弛豫 |

### 能量异常

| 症状 | 可能原因 | 解决方案 |
|------|---------|---------|
| **能量偏高** | 未收敛 | 增加 scf_nmax |
| **能量不对称** | k 点不足 | 加密 k 点 |
| **带隙错误** | functional 限制 | 使用 hybrid 或 GW |

---

## 七、输入文件模板

### 标准 SCF

```bash
INPUT_PARAMETERS
calculation       scf
ecutwfc           50
scf_nmax          100
scf_thr           1.0e-6
mixing_beta       0.3
mixing_type       pulay
```

### 结构优化

```bash
INPUT_PARAMETERS
calculation       relax
ecutwfc           50
force_thr_ev      0.01
relax_nmax        50
relax_method      cg
relax_new         true
```

### 能带计算

```bash
INPUT_PARAMETERS
calculation       nscf
ecutwfc           50
bands             1
nbands            20
# KPT: 能带路径
```

### 态密度

```bash
INPUT_PARAMETERS
calculation       nscf
ecutwfc           50
dos_nao           1
dos_emin_ev       -15
dos_emax_ev       5
dos_edelta_ev     0.01
dos_sigma         0.1
# KPT: 密 k 点网格
```

---

## 八、性能基准

### 典型体系计算时间

| 体系 | 原子数 | CPU 核数 | SCF 时间 |
|------|--------|---------|---------|
| Si 超胞 | 64 | 16 | ~2 min |
| Fe 晶胞 | 2 | 4 | ~10 s |
| 表面模型 | 100 | 32 | ~10 min |
| 大体系 | 1000 | 64 | ~1 hour |

### 加速比

| 并行核数 | 加速比 | 效率 |
|---------|--------|------|
| 1 | 1.0 | 100% |
| 4 | 3.5 | 88% |
| 16 | 12 | 75% |
| 64 | 40 | 63% |

---

## 九、诊断检查清单

### SCF 前检查

- [ ] 结构合理（键长、角度）
- [ ] 赝势正确
- [ ] ecutwfc 足够
- [ ] k 点足够

### SCF 过程检查

- [ ] drho 单调下降
- [ ] 能量收敛
- [ ] 无 NaN/Inf

### 结果验证

- [ ] 能量合理
- [ ] 磁矩正确（磁性材料）
- [ ] 力接近零（弛豫后）

---

## 十、参考文献

### 官方文档

- ABACUS 官方文档: https://abacus.deepmodeling.com
- DeepModeling 社区: https://github.com/deepmodeling

### 理论基础

- DFT 理论: Kohn-Sham 方程
- SCF 方法: Pulay mixing
- 基组: LCAO 方法

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-07*
*Purpose: Comprehensive optimization guide*