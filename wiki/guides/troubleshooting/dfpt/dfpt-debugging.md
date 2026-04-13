# DFPT 调试问题指南

> 常见错误诊断和解决方案

---

## 一、收敛问题

### 1.1 SCF 不收敛

**现象**：基态计算不收敛

**诊断**：
```
检查输出：
- 是否有 charge density 不收敛警告？
- mixing_beta 是否太大？
- 是否需要 Kerker 预处理？
```

**解决**：

| 方法 | 参数调整 |
|------|---------|
| 减小混合参数 | mixing_beta: 0.1 → 0.05 |
| 增加 SCF 步数 | scf_nmax: 100 → 200 |
| 使用 Kerker | mixing_type: kerker |
| 更好的初始猜测 | 从相近结构开始 |

### 1.2 Sternheimer 不收敛

**现象**：响应波函数求解不收敛

**诊断**：
```
检查输出：
- CG 求解器残差是否下降？
- 是否有简并态？
- 截断能是否足够？
```

**解决**：

| 方法 | 说明 |
|------|------|
| 调整阈值 | 增加精度要求 |
| 更好的预条件 | 改进预条件子 |
| 处理简并态 | 特殊投影 |
| 增加截断能 | ecutwfc + 20% |

---

## 二、数值问题

### 2.1 负频率

**现象**：动力学矩阵对角化出现负频率

**诊断**：

| 原因 | 检查方法 |
|------|---------|
| 结构不稳定 | 检查基态力 |
| 数值误差 | 增加精度 |
| 求和规则违反 | 检查声学模 |
| 自旋不稳定 | 检查磁态 |

**解决**：

```python
def diagnose_negative_frequency(dynmat, forces):
    """诊断负频率"""
    # 1. 检查基态力
    max_force = np.max(np.abs(forces))
    if max_force > 0.01:
        print("警告：基态力较大，结构可能未弛豫")
    
    # 2. 检查声学模
    acoustic_freq = dynmat.eigenvalues[:3]
    if np.max(acoustic_freq) > 1e-6:
        print("警告：声学模不为零，求和规则违反")
    
    # 3. 建议解决方案
    print("建议：")
    print("- 重新弛豫结构")
    print("- 增加基态精度")
    print("- 检查 DFPT 参数")
```

### 2.2 大频率异常

**现象**：频率远高于预期

**原因**：
- 截断能不足
- q 点采样不足
- 赝势问题

**解决**：
```bash
# 增加截断能
ecutwfc = 80  # 原 60

# 更密 q 点网格
nq1, nq2, nq3 = 8, 8, 8  # 原 4, 4, 4

# 更好的赝势
使用 harder 赝势
```

### 2.3 Born 有效电荷异常

**现象**：$Z^*$ 值异常大或小

**诊断**：

| 检查 | 方法 |
|------|------|
| 对称性 | 是否违反对称约束 |
| 求和规则 | Σ Z* = 0 |
| 电荷中性 | Σ Z* = Σ Z_val |

**解决**：
```python
def check_born_charge(Zstar, nat, Z_val):
    """检查 Born 有效电荷"""
    # 1. 求和规则
    sum_Z = np.sum(Zstar, axis=0)
    if np.max(np.abs(sum_Z)) > 0.1:
        print("警告：求和规则违反")
    
    # 2. 电荷中性
    total_Z = np.sum(Z_val)
    sum_Zstar = np.sum(Zstar[:, :, :].flatten())
    if abs(sum_Zstar - total_Z) > 0.1:
        print("警告：电荷中性违反")
    
    # 3. 对称化
    Zstar_sym = symmetrize(Zstar)
```

---

## 三、精度问题

### 3.1 频率精度不足

**现象**：频率与文献不符

**检查清单**：

```
□ 基态收敛是否足够？
□ 截断能是否足够？
□ k 点是否足够？
□ q 点是否足够？
□ 赝势是否正确？
□ 结构是否弛豫？
```

### 3.2 LO-TO 分裂错误

**现象**：Γ 点 LO-TO 分裂不正确

**原因**：
- Born 有效电荷误差
- 介电张量误差
- 非解析项计算错误

**解决**：
```python
def check_lo_to_splitting(freq_TO, freq_LO, Zstar, epsilon):
    """检查 LO-TO 分裂"""
    # 理论值
    Delta_LO_TO = 4 * np.pi / Omega * Zstar**2 / epsilon
    
    # 实际值
    actual_split = freq_LO - freq_TO
    
    if abs(Delta_LO_TO - actual_split) > threshold:
        print("警告：LO-TO 分裂不符")
        print("检查 Z* 和 ε")
```

---

## 四、性能问题

### 4.1 计算慢

**诊断**：

```python
def profile_dfpt_calculation():
    """性能分析"""
    timing = {
        'SCF': 30,
        'Sternheimer': 40,
        'FFT': 20,
        'IO': 10
    }
    
    print("时间分布：")
    for key, val in timing.items():
        print(f"{key}: {val}%")
    
    # 建议
    if timing['FFT'] > 30:
        print("建议：使用 GPU 加速 FFT")
    if timing['Sternheimer'] > 50:
        print("建议：优化预条件子")
```

### 4.2 内存不足

**诊断**：

| 数据 | 内存估算 |
|------|---------|
| 波函数 | $N_b \times N_{pw} \times 16$ byte |
| 响应波函数 | $N_{pert} \times$ 波函数 |

**解决**：
```bash
# 减少并行度（增加内存）
mpirun -np 4  # 原 -np 8

# 分批计算微扰
compute_perturbations_batch(batch_size=1)
```

---

## 五、输入错误

### 5.1 常见输入错误

| 错误 | 现象 | 解决 |
|------|------|------|
| calculation 类型错误 | 程序崩溃 | 设为 "phonon" |
| q 点路径错误 | 频率异常 | 检查 KPT |
| 赝势缺失 | 初始化失败 | 检查文件 |
| 参数范围错误 | 计算失败 | 检查 INPUT |

### 5.2 参数检查

```python
def validate_dfpt_input(input_params):
    """验证 DFPT 输入参数"""
    errors = []
    
    # 检查 calculation
    if input_params['calculation'] != 'phonon':
        errors.append("calculation 必须为 phonon")
    
    # 检查截断能
    if input_params['ecutwfc'] < 30:
        errors.append("ecutwfc 过小")
    
    # 检查 q 点
    if input_params['nq1'] < 2:
        errors.append("q 点网格过小")
    
    return errors
```

---

## 六、输出解读

### 6.1 正常输出

```
========================================
DFPT Calculation Summary
========================================
Number of q points: 8
Number of atoms: 2
Number of modes: 6

Gamma point frequencies (cm^-1):
  Mode 1: 0.00   (acoustic)
  Mode 2: 0.00   (acoustic)
  Mode 3: 0.00   (acoustic)
  Mode 4: 150.2  (optical)
  Mode 5: 150.2  (optical)
  Mode 6: 300.5  (optical)

Born effective charges:
  Atom 1: Z* = [[2.0, 0, 0], ...]
  Atom 2: Z* = [[-2.0, 0, 0], ...]

Dielectric tensor:
  epsilon = [[12.0, 0, 0], ...]
========================================
```

### 6.2 异常输出识别

| 输出 | 问题 |
|------|------|
| "SCF not converged" | 基态问题 |
| "Sternheimer not converged" | 响应求解问题 |
| "Negative frequency" | 结构不稳定 |
| "Large acoustic freq" | 求和规则违反 |

---

## 七、调试技巧

### 7.1 逐步验证

```
1. 基态 SCF 是否收敛？
   → 检查能量和力

2. Born 有效电荷是否合理？
   → 检查求和规则

3. 介电张量是否合理？
   → 检查对称性

4. 声子频率是否合理？
   → 检查声学模

5. 与文献对比？
   → 验证整体结果
```

### 7.2 简化问题

```python
# 先计算简单体系
test_system = "Si"  # 简单体系
phonon = compute_phonon(test_system)

# 确认方法正确后再计算复杂体系
target_system = "complex_material"
phonon = compute_phonon(target_system)
```

---

## 八、常见问答

### Q1: 为什么 Γ 点有负频率？

A: 检查：
1. 结构是否弛豫（力 < 0.001 eV/Å）
2. 声学模是否为零（声学求和规则）
3. 是否有结构不稳定

### Q2: LO-TO 分裂如何计算？

A: 需要：
1. Born 有效电荷 $Z^*$（DFPT 或有限差分）
2. 电子介电张量 $\epsilon^\infty$（DFPT）
3. 加入非解析项

### Q3: USPP 声子如何计算？

A: 与 NCPP 类似，但需要：
1. 处理 Q 矩阵响应
2. 增广修正
3. 参考 QE 的 PHonon 实现

---

## 相关文档

- [[scf-linear-response|自洽场响应]]
- [[sternheimer-solver|Sternheimer求解]]
- [[phonon-theory|声子理论]]

---

## 来源

> **置信度**: GUIDE
> **分类**: 调试/工程

---


*Created: 2026-04-08*
*Category: DFPT Debugging*
*Importance: ⭐⭐*