# 声子色散曲线计算

> 声子频率随波矢变化的完整计算流程

---

## 一、色散曲线概述

### 1.1 什么是声子色散

**定义**：声子频率 $\omega_\nu(\mathbf{q})$ 随波矢 $\mathbf{q}$ 的变化关系

**物理意义**：
- 晶格振动的能量-动量关系
- 决定热传导、中子散射谱等性质

### 1.2 典型色散特征

```
频率 ω
    ↑
    │     光学支
    │    ────────
    │   /        \
    │  /          \
    │ /            \
    │/              \
    │──────────────── 声学支
    └───────────────→ 波矢 q
         Γ    K    M    Γ
```

---

## 二、计算方法

### 2.1 直接计算

**适用**：特定 q 点

**步骤**：
1. 对每个 q 点计算动力学矩阵
2. 对角化得到频率
3. 连接成曲线

### 2.2 傅里叶插值

**原理**：利用实空间力常数插值

**优点**：减少 DFPT 计算量

**步骤**：
1. 计算 q 点网格（粗网格）
2. 傅里叶变换得到实空间力常数
3. 插值任意 q 点

---

## 三、q 点选择

### 3.1 高对称路径

**常见路径**（根据晶系）：

| 晶系 | 高对称路径 |
|------|-----------|
| FCC | Γ → X → W → K → Γ → L |
| BCC | Γ → H → N → Γ → P → H |
| 六方 | Γ → M → K → Γ → A |
| 简单立方 | Γ → X → M → Γ → R |

### 3.2 密度选择

**关键**：足够密集以显示细节

**经验**：相邻 q 点间距 ≤ 0.01 2π/a

### 3.3 自动路径生成

**SeeK-path 工具**：
```python
from seekpath import get_path

structure = (lattice, positions, numbers)
path = get_path(structure)
print(path['path'])  # 高对称路径
print(path['point_coords'])  # 坐标
```

---

## 四、计算流程

### 4.1 准备工作

```python
# 1. 定义高对称路径
high_sym_path = [
    ('Γ', [0, 0, 0]),
    ('X', [0.5, 0, 0.5]),
    ('M', [0.5, 0.5, 0.5]),
    ('Γ', [0, 0, 0])
]

# 2. 生成 q 点序列
q_points = generate_q_path(high_sym_path, nq=50)
```

### 4.2 主循环

```python
def compute_phonon_dispersion(q_points):
    frequencies = []
    eigenvectors = []
    
    for q in q_points:
        # 计算动力学矩阵
        D = compute_dynamical_matrix(q)
        
        # 对角化
        eigenvalues, eigenvectors = diagonalize(D)
        
        # 提取频率（平方根）
        freq = np.sqrt(np.abs(eigenvalues)) * np.sign(eigenvalues)
        frequencies.append(freq)
        eigenvectors.append(eigenvectors)
    
    return frequencies, eigenvectors
```

### 4.3 并行计算

```python
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# 分配 q 点
local_q_points = q_points[rank::size]

# 并行计算
local_freq = []
for q in local_q_points:
    freq = compute_phonon_at_q(q)
    local_freq.append(freq)

# 收集结果
all_freq = comm.gather(local_freq, root=0)
```

---

## 五、傅里叶插值

### 5.1 力常数

**定义**：实空间动力学矩阵

$$\Phi_{\alpha\beta}^{\kappa\kappa'}(\mathbf{R}) = \frac{1}{N_q} \sum_{\mathbf{q}} D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}) e^{-i\mathbf{q}\cdot\mathbf{R}}$$

### 5.2 插值公式

$$D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}) = \sum_{\mathbf{R}} \Phi_{\alpha\beta}^{\kappa\kappa'}(\mathbf{R}) e^{i\mathbf{q}\cdot\mathbf{R}}$$

### 5.3 截断半径

**问题**：力常数随距离衰减

**处理**：截断到有限范围

$$D(\mathbf{q}) = \sum_{|\mathbf{R}| < R_c} \Phi(\mathbf{R}) e^{i\mathbf{q}\cdot\mathbf{R}}$$

---

## 六、声学求和规则

### 6.1 平移不变性

**物理**：整体平移不改变能量

**数学**：
$$\sum_{\kappa'} \Phi_{\alpha\beta}^{\kappa\kappa'}(\mathbf{R}) = 0$$

### 6.2 动力学矩阵

$$\sum_{\kappa'} D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}=0) = 0$$

### 6.3 强制求和规则

```python
def enforce_acoustic_sum_rule(D, nat):
    """强制声学求和规则"""
    for alpha in range(3):
        for beta in range(3):
            sum_val = 0.0
            for kappa in range(nat):
                sum_val += D[kappa, :, alpha, beta]
            
            # 减去平均值
            for kappa in range(nat):
                D[kappa, :, alpha, beta] -= sum_val / nat
```

---

## 七、输出格式

### 7.1 标准格式

**freq.dat**：
```
# q-path coordinate    frequency (cm^-1)
0.000    0.00  0.00  0.00  150.2  150.2  300.5
0.020    5.2   5.2   8.1   148.9  149.1  301.2
...
```

### 7.2 绘图

**Matplotlib**：
```python
import matplotlib.pyplot as plt

def plot_dispersion(q_coords, frequencies, labels):
    plt.figure(figsize=(10, 6))
    
    for mode in range(3*nat):
        plt.plot(q_coords, frequencies[:, mode], 'b-')
    
    # 高对称点标记
    for i, label in enumerate(labels):
        plt.axvline(q_coords[i], color='k', linestyle='--')
        plt.text(q_coords[i], -10, label, ha='center')
    
    plt.ylabel('Frequency (cm$^{-1}$)')
    plt.xlabel('Wave vector')
    plt.show()
```

---

## 八、常见问题

### 8.1 负频率

**原因**：
- 结构不稳定
- 计算误差
- 求和规则违反

**检查**：
1. 确认基态收敛
2. 检查声学模是否接近零
3. 验证求和规则

### 8.2 避免交叉

**现象**：不同模式频率接近

**处理**：
- 增加q点密度
- 使用模式跟踪

### 8.3 LO-TO 分裂

**处理**：在 Γ 点附近加入非解析项

---

## 九、与后处理工具集成

### 9.1 Phonopy 格式

```python
# 导出为 Phonopy 格式
def export_to_phonopy(force_constants, lattice, positions, masses):
    with open('FORCE_CONSTANTS', 'w') as f:
        f.write(f"{len(positions)}\n")
        for i in range(len(positions)):
            for j in range(len(positions)):
                for a in range(3):
                    for b in range(3):
                        f.write(f"{force_constants[i,j,a,b]:15.8f}\n")
```

### 9.2 ShengBTE 格式

```python
# 导出为 ShengBTE 格式
def export_to_shengbte(D, q_points):
    # 三阶力常数需要特殊处理
    pass
```

---

## 十、质量缩放

### 10.1 同位素效应

**原理**：不同同位素质量不同

**处理**：
$$\omega = \sqrt{\frac{1}{M}} \cdot \tilde{\omega}$$

### 10.2 质量加权

```python
def mass_weighted_frequencies(D, masses):
    """质量加权频率"""
    nat = len(masses)
    M = np.sqrt(np.outer(masses, masses))
    
    D_mass = D / M[:, None, :, None]
    
    eigenvalues = np.linalg.eigvalsh(D_mass)
    frequencies = np.sqrt(np.abs(eigenvalues))
    
    return frequencies
```

---

## 相关文档

- [[phonon-theory|声子理论]]
- [[dynamical-matrix|动力学矩阵]]
- [[born-charge-dielectric|Born有效电荷与介电张量]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: Phonon Calculation*
*Importance: ⭐⭐⭐⭐*