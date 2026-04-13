# Sternheimer 方程求解

> DFPT 核心算法：线性响应方程的数值求解

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **重要性** | ⭐⭐⭐⭐⭐ |
| **难度** | ⭐⭐⭐⭐ |
| **前置知识** | DFPT 基础理论、线性代数 |

---

## 一、方程回顾

### 1.1 Sternheimer 方程

$$(H_{KS} - \epsilon_n) |\Delta \psi_n\rangle = -\Delta \hat{V} |\psi_n\rangle$$

### 1.2 关键难点

- 算符 $H_{KS} - \epsilon_n$ 在占据态上是奇异的
- 需要投影到非占据子空间

---

## 二、投影方法

### 2.1 占据态投影

定义投影算符：
$$P_c = 1 - \sum_m^{occ} |\psi_m\rangle\langle\psi_m|$$

### 2.2 投影后的方程

$$P_c (H_{KS} - \epsilon_n) P_c |\Delta \psi_n\rangle = -P_c \Delta \hat{V} |\psi_n\rangle$$

### 2.3 响应波函数分解

$$|\Delta \psi_n\rangle = \sum_m^{unocc} c_{mn} |\psi_m\rangle$$

其中系数：
$$c_{mn} = \frac{\langle \psi_m | \Delta \hat{V} | \psi_n \rangle}{\epsilon_m - \epsilon_n}$$

---

## 三、数值求解方法

### 3.1 共轭梯度法

**算法流程**：

```
1. 初始化: r = -P_c ΔV |ψ_n⟩, p = r, ρ = ⟨r|r⟩
2. 循环直到收敛:
   a. Ap = P_c (H_KS - ε_n) P_c |p⟩
   b. α = ρ / ⟨p|Ap⟩
   c. |Δψ⟩ += α|p⟩
   d. r_new = r - α|Ap⟩
   e. ρ_new = ⟨r_new|r_new⟩
   f. β = ρ_new / ρ
   g. |p⟩ = |r_new⟩ + β|p⟩
   h. r = r_new, ρ = ρ_new
```

### 3.2 预条件共轭梯度

**预条件子选择**：
- 对角预条件：$K = \text{diag}(H_{KS} - \epsilon_n)^{-1}$
- 不完全 Cholesky 分解

**预条件后的方程**：
$$K P_c (H_{KS} - \epsilon_n) P_c K |y\rangle = -K P_c \Delta \hat{V} |\psi_n\rangle$$

### 3.3 最小残差法

**适用于非厄米系统**：
$$r = P_c (H_{KS} - \epsilon_n) P_c |\Delta \psi_n\rangle + P_c \Delta \hat{V} |\psi_n\rangle$$

更新方向：
$$\alpha = \frac{\langle r | A p \rangle}{\langle A p | A p \rangle}$$

---

## 四、收敛控制

### 4.1 收敛判据

$$\| r \| = \| P_c (H_{KS} - \epsilon_n) P_c |\Delta \psi_n\rangle + P_c \Delta \hat{V} |\psi_n\rangle \| < \eta$$

### 4.2 收敛阈值选择

| 物理量 | 推荐阈值 |
|--------|---------|
| 声子频率 | $10^{-8}$ |
| Born 有效电荷 | $10^{-10}$ |
| 介电张量 | $10^{-10}$ |

### 4.3 收敛加速

- **初始猜测**：使用小 q 的解作为大 q 的初始猜测
- **外推法**：从相邻 q 点外推
- **多重网格**：先粗网格后细网格

---

## 五、特殊处理

### 5.1 简并态

对于简并能级 $\epsilon_n = \epsilon_m$：

需要处理：
$$\lim_{\epsilon_m \to \epsilon_n} \frac{\langle \psi_m | \Delta \hat{V} | \psi_n \rangle}{\epsilon_m - \epsilon_n}$$

**解决方法**：洛必达法则或特殊投影。

### 5.2 金属体系

**费米面处理**：
- 需要考虑费米面附近态的贡献
- 使用虚频积分或展宽技术

**公式修正**：
$$\Delta \psi_n = \sum_m \frac{\langle \psi_m | \Delta \hat{V} | \psi_n \rangle}{\epsilon_m - \epsilon_n + i\eta} \psi_m$$

其中 $\eta$ 是小正数。

### 5.3 Γ 点特殊处理

Γ 点需要处理声学模：
- 声学模频率为零
- 响应波函数需要特殊归一化

---

## 六、实现细节

### 6.1 平面波基组

**响应波函数展开**：
$$\Delta \psi_{n,\mathbf{k}}(\mathbf{G}) = \sum_{\mathbf{G}} c_{n,\mathbf{k}}(\mathbf{G}) e^{i(\mathbf{G}+\mathbf{k})\cdot\mathbf{r}}$$

**矩阵元计算**：
$$\langle \psi_{m,\mathbf{k}+\mathbf{q}} | \Delta V | \psi_{n,\mathbf{k}} \rangle = \sum_{\mathbf{G}} c^*_{m,\mathbf{k}+\mathbf{q}}(\mathbf{G}) \Delta V(\mathbf{G}) c_{n,\mathbf{k}}(\mathbf{G})$$

### 6.2 非局域势贡献

**响应势包含**：
$$\Delta V = \Delta V_{local} + \Delta V_{NL}$$

**非局域势响应**：
$$\Delta V_{NL} = \sum_I \sum_{lm} |\beta_I^{lm}\rangle \Delta D_I^{lm} \langle\beta_I^{lm}|$$

### 6.3 赝势导数

**投影函数导数**：
$$\frac{\partial \beta_{lm}^I}{\partial \lambda} = \frac{\partial}{\partial \lambda} \langle \mathbf{r} | \beta_{lm}^I \rangle$$

---

## 七、算法复杂度

### 7.1 时间复杂度

| 操作 | 复杂度 |
|------|--------|
| 矩阵-向量乘 | $O(N_{pw} \log N_{pw})$ |
| 投影 | $O(N_{band} \times N_{pw})$ |
| 总体 | $O(N_{iter} \times N_{band} \times N_{pw} \log N_{pw})$ |

### 7.2 内存需求

| 数据 | 大小 |
|------|------|
| 响应波函数 | $N_{band} \times N_{pw}$ |
| 投影矩阵 | $N_{band} \times N_{band}$ |
| 残差向量 | $N_{band} \times N_{pw}$ |

---

## 八、常见问题

### 8.1 收敛慢

**原因**：
- 预条件子选择不当
- 能量本征值接近
- 初始猜测差

**解决**：
- 改进预条件子
- 调整收敛阈值
- 使用更好的初始猜测

### 8.2 数值不稳定

**原因**：
- 简并态处理不当
- 费米面附近态
- 截断能不足

**解决**：
- 增加平面波截断
- 特殊处理简并态
- 金属使用展宽

---

## 相关文档

- [[dfpt-theory-basics|DFPT 基础理论]]
- [[abacus-cg-solver|共轭梯度求解器]]
- [[abacus-dfpt-phonon|声子计算实现]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Algorithm*
*Importance: ⭐⭐⭐⭐⭐*