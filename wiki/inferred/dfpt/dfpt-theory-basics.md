# DFPT 基础理论

> 密度泛函微扰理论（Density Functional Perturbation Theory）基础

---

## 一、基本原理

### 1.1 什么是 DFPT？

**定义**：DFPT 是在 DFT 框架下计算系统对外部微扰线性响应的理论方法。

**核心思想**：
- DFT 计算基态性质
- DFPT 计算基态对微扰的响应

### 1.2 2n+1 定理

**定理陈述**：

如果已知基态波函数 $\psi_n$ 及其前 $n$ 阶导数，则可以计算能量的前 $2n+1$ 阶导数。

**具体应用**：
- $n=0$：基态波函数 → 能量及其一阶导数（力）
- $n=1$：基态波函数 + 一阶响应波函数 → 能量的二阶、三阶导数（力常数、三阶力常数）

**重要性**：
- 计算二阶力常数只需要一阶响应波函数
- 不需要显式计算二阶导数

### 1.3 与有限差分的对比

| 方面 | DFPT | 有限差分 |
|------|------|---------|
| **计算量** | 每个 q 点一次计算 | 需要多个位移 |
| **精度** | 解析导数，精度高 | 数值导数，依赖步长 |
| **小频率** | 直接计算 | 可能被数值噪声掩盖 |
| **适用性** | 解析处理，普适 | 需要超胞 |

---

## 二、线性响应理论

### 2.1 微扰哈密顿量

系统哈密顿量在微扰下：
$$H = H_0 + \lambda H'$$

其中 $\lambda$ 是微扰强度参数。

### 2.2 响应函数

**定义**：响应函数描述物理量 $A$ 对微扰 $B$ 的响应：

$$\frac{\partial A}{\partial \lambda} = \langle \psi_0 | \frac{\partial A}{\partial \lambda} | \psi_0 \rangle + \langle \frac{\partial \psi}{\partial \lambda} | A | \psi_0 \rangle + \langle \psi_0 | A | \frac{\partial \psi}{\partial \lambda} \rangle$$

### 2.3 Kohn-Sham 响应

在 Kohn-Sham DFT 中：
$$\delta \psi_n = \sum_{m \neq n} \frac{\langle \psi_m | \delta V_{eff} | \psi_n \rangle}{\epsilon_n - \epsilon_m} \psi_m$$

---

## 三、Sternheimer 方程

### 3.1 推导

从 Kohn-Sham 方程出发：
$$(H_{KS} - \epsilon_n) \psi_n = 0$$

对微扰 $\lambda$ 求导：
$$(H_{KS} - \epsilon_n) \frac{\partial \psi_n}{\partial \lambda} = -(\frac{\partial H_{KS}}{\partial \lambda} - \frac{\partial \epsilon_n}{\partial \lambda}) \psi_n$$

### 3.2 Sternheimer 方程

**标准形式**：
$$(H_{KS} - \epsilon_n) |\Delta \psi_n\rangle = -\Delta \hat{V} |\psi_n\rangle$$

其中：
- $\Delta \psi_n$：响应波函数
- $\Delta \hat{V}$：微扰势

### 3.3 投影形式

为避免奇点，使用投影算符：
$$P = 1 - \sum_m^{occ} |\psi_m\rangle\langle\psi_m|$$

得到：
$$P(H_{KS} - \epsilon_n)P |\Delta \psi_n\rangle = -P \Delta \hat{V} |\psi_n\rangle$$

---

## 四、自洽场线性响应

### 4.1 微扰势分解

总微扰势：
$$\Delta V = \Delta V_{ext} + \Delta V_H + \Delta V_{xc}$$

其中：
- $\Delta V_{ext}$：外势微扰（原子位移、电场等）
- $\Delta V_H$：Hartree 势响应
- $\Delta V_{xc}$：交换关联势响应

### 4.2 响应电荷密度

$$\Delta \rho(\mathbf{r}) = 2 \sum_n^{occ} \psi_n^*(\mathbf{r}) \Delta \psi_n(\mathbf{r})$$

### 4.3 自洽循环

```
初始猜测 Δψ → Δρ → ΔV_H, ΔV_xc → ΔV_total → 解 Sternheimer 方程 → Δψ_new
                                              ↓
                                    收敛检查 ← Δρ_new
```

---

## 五、DFPT 可计算的物理量

### 5.1 一阶响应

| 物理量 | 微扰类型 | 应用 |
|--------|---------|------|
| 力 | 原子位移 | 结构优化 |
| 极化 | 电场 | Born 有效电荷 |
| 磁化强度 | 磁场 | 磁响应 |

### 5.2 二阶响应

| 物理量 | 微扰类型 | 应用 |
|--------|---------|------|
| 力常数 | 双原子位移 | 声子 |
| Born 有效电荷 | 原子位移 + 电场 | 介电性质 |
| 介电张量 | 电场 | 光学性质 |
| 压电张量 | 应变 + 电场 | 压电材料 |

### 5.3 三阶响应

| 物理量 | 应用 |
|--------|------|
| 三阶力常数 | 声子-声子相互作用 |
| 非线性光学系数 | 非线性光学 |
| 电致伸缩系数 | 电介质 |

---

## 六、适用范围与局限

### 6.1 适用范围

- **绝缘体**：直接应用
- **金属**：需要特殊处理（费米面）
- **半导体**：直接应用
- **分子**：孤立体系振动

### 6.2 局限性

| 局限 | 说明 |
|------|------|
| 基态理论 | 依赖 DFT 泛函精度 |
| 线性响应 | 假设线性响应，不适用于强非线性体系 |
| 绝热近似 | 忽略电子-声子动态耦合 |
| 周期性边界条件 | 对低维体系需特殊处理 |

---

## 七、关键公式汇总

### 7.1 能量二阶导数

$$\frac{\partial^2 E}{\partial \lambda^2} = \langle \psi | \frac{\partial^2 V}{\partial \lambda^2} | \psi \rangle + 2 \text{Re} \langle \frac{\partial \psi}{\partial \lambda} | \frac{\partial V}{\partial \lambda} | \psi \rangle + \langle \frac{\partial \psi}{\partial \lambda} | H - \epsilon | \frac{\partial \psi}{\partial \lambda} \rangle$$

### 7.2 动力学矩阵

$$D_{\alpha\beta}(\mathbf{q}) = \frac{1}{\sqrt{M_\alpha M_\beta}} \frac{\partial^2 E}{\partial u_\alpha(\mathbf{q}) \partial u_\beta(-\mathbf{q})}$$

### 7.3 Born 有效电荷

$$Z^*_{\alpha,\beta\gamma} = \frac{\partial P_\beta}{\partial u_{\alpha,\gamma}} = -\frac{\partial F_{\alpha,\gamma}}{\partial E_\beta}$$

---

## 相关文档

- [[abacus-dfpt-sternheimer|Sternheimer 方程求解]]
- [[abacus-dfpt-phonon|声子计算实现]]
- [[abacus-dfpt-dielectric|介电性质计算]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Theory*
*Importance: ⭐⭐⭐⭐⭐*