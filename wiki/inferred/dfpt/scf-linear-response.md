# DFPT 自洽场线性响应

> DFPT 的自洽循环流程和收敛控制

---

## 一、自洽场方程

### 1.1 基态 Kohn-Sham 方程

$$\left[ -\frac{1}{2}\nabla^2 + V_{eff}[\rho] \right] \psi_n = \epsilon_n \psi_n$$

### 1.2 线性响应方程

对微扰 $\lambda$ 求导：

$$\left[ H_{KS} - \epsilon_n \right] \frac{\partial \psi_n}{\partial \lambda} = -\left[ \frac{\partial V_{eff}}{\partial \lambda} - \frac{\partial \epsilon_n}{\partial \lambda} \right] \psi_n$$

### 1.3 响应势分解

$$\frac{\partial V_{eff}}{\partial \lambda} = \frac{\partial V_{ext}}{\partial \lambda} + \frac{\partial V_H}{\partial \lambda} + \frac{\partial V_{xc}}{\partial \lambda}$$

其中：
- $\frac{\partial V_{ext}}{\partial \lambda}$：外势微扰（已知）
- $\frac{\partial V_H}{\partial \lambda}$：Hartree 势响应（依赖 $\Delta\rho$）
- $\frac{\partial V_{xc}}{\partial \lambda}$：XC 势响应（依赖 $\Delta\rho$）

---

## 二、自洽循环流程

### 2.1 完整流程

```
输入: 基态 ψ_n, V_eff, 微扰类型 ΔV_ext
输出: Δψ_n, Δρ, ΔV_H, ΔV_xc

步骤:
1. 初始化: Δρ^0 = 0
2. 循环直到收敛:
   a. 计算 ΔV_H[Δρ], ΔV_xc[Δρ]
   b. 计算总响应势: ΔV_total = ΔV_ext + ΔV_H + ΔV_xc
   c. 对每个占据态 n:
      - 解 Sternheimer 方程: (H - ε_n)|Δψ_n⟩ = -ΔV_total|ψ_n⟩
   d. 计算响应电荷密度: Δρ = 2 Σ_n Re[ψ_n* Δψ_n]
   e. 检查收敛: ||Δρ_new - Δρ_old|| < threshold
3. 输出收敛的 Δψ_n, Δρ
```

### 2.2 收敛判据

$$\frac{\|\Delta\rho^{new} - \Delta\rho^{old}\|}{\|\Delta\rho\|} < \eta_{scf}$$

典型阈值：
- $\eta_{scf} = 10^{-8}$ 到 $10^{-12}$

---

## 三、响应势计算

### 3.1 Hartree 势响应

$$\Delta V_H(\mathbf{r}) = \int \frac{\Delta \rho(\mathbf{r}')}{|\mathbf{r} - \mathbf{r}'|} d\mathbf{r}'$$

**倒空间计算**：
$$\Delta V_H(\mathbf{G}) = \frac{4\pi}{G^2} \Delta \rho(\mathbf{G})$$

### 3.2 交换关联势响应

**GGA 泛函**：
$$\Delta V_{xc}(\mathbf{r}) = \frac{\partial V_{xc}}{\partial \rho} \Delta \rho(\mathbf{r}) + \frac{\partial V_{xc}}{\partial |\nabla\rho|} \Delta |\nabla\rho|$$

**展开**：
$$\Delta V_{xc} = \frac{\partial V_{xc}}{\partial \rho} \Delta \rho + \frac{\partial V_{xc}}{\partial \rho_x} \Delta \rho_x + \frac{\partial V_{xc}}{\partial \rho_y} \Delta \rho_y + \frac{\partial V_{xc}}{\partial \rho_z} \Delta \rho_z$$

### 3.3 核心公式

**响应势与响应密度的关系**：

$$\Delta V_{Hxc} = \int K_{Hxc}(\mathbf{r}, \mathbf{r}') \Delta \rho(\mathbf{r}') d\mathbf{r}'$$

其中 $K_{Hxc}$ 是 Hartree-XC 核：

$$K_{Hxc}(\mathbf{r}, \mathbf{r}') = \frac{1}{|\mathbf{r} - \mathbf{r}'|} + \frac{\delta^2 E_{xc}}{\delta \rho(\mathbf{r}) \delta \rho(\mathbf{r}')}$$

---

## 四、响应电荷密度计算

### 4.1 占据态求和

$$\Delta \rho(\mathbf{r}) = 2 \sum_n^{occ} \text{Re}[\psi_n^*(\mathbf{r}) \Delta \psi_n(\mathbf{r})]$$

### 4.2 自旋极化体系

$$\Delta \rho_\sigma(\mathbf{r}) = \sum_n^{occ,\sigma} [\psi_{n\sigma}^*(\mathbf{r}) \Delta \psi_{n\sigma}(\mathbf{r}) + c.c.]$$

### 4.3 k 点求和

$$\Delta \rho(\mathbf{r}) = \sum_{\mathbf{k}} w_\mathbf{k} \Delta \rho_\mathbf{k}(\mathbf{r})$$

---

## 五、混合算法

### 5.1 简单混合

$$\Delta \rho^{new} = \alpha \Delta \rho^{calc} + (1-\alpha) \Delta \rho^{old}$$

**参数选择**：$\alpha = 0.1$ 到 $0.5$

### 5.2 Broyden 混合

**二阶方法**：利用历史信息构建近似逆 Jacobian

$$\Delta \rho^{new} = \Delta \rho^{old} - \hat{J}^{-1} F[\Delta \rho^{old}]$$

其中：
- $F[\Delta \rho] = \Delta \rho^{out} - \Delta \rho^{in}$
- $\hat{J}^{-1}$：近似逆 Jacobian

### 5.3 Pulay 混合（DIIS）

**直接反演迭代子空间**：

$$\Delta \rho^{new} = \sum_i c_i \Delta \rho_i$$

系数 $c_i$ 由最小化残差决定。

---

## 六、预处理技术

### 6.1 Kerker 预处理

**问题**：长波分量收敛慢

**解决**：Kerker 预处理

$$\tilde{\Delta \rho}(\mathbf{G}) = \frac{G^2}{G^2 + \lambda^2} \Delta \rho(\mathbf{G})$$

**参数**：$\lambda \sim 1$ Å$^{-1}$

### 6.2 屏蔽势预处理

$$\tilde{\Delta \rho} = [1 - \chi_0 K_{Hxc}]^{-1} \Delta \rho$$

---

## 七、实现细节

### 7.1 平面波基组

**响应电荷密度**：
$$\Delta \rho(\mathbf{G}) = \frac{2}{\Omega} \sum_n \sum_{\mathbf{G}'} c_n^*(\mathbf{G}') \Delta c_n(\mathbf{G} + \mathbf{G}')$$

### 7.2 截断能

**响应波函数截断**：通常与基态相同或略高

### 7.3 对称性利用

**不可约 Brillouin 区**：只计算不可约 k 点

---

## 八、收敛问题

### 8.1 常见原因

| 原因 | 解决方法 |
|------|---------|
| 混合参数不当 | 调整 mixing_beta |
| 预处理不足 | 使用 Kerker 预处理 |
| 能带交叉 | 增加k点或展宽 |
| 金属体系 | 使用展宽技术 |

### 8.2 调试建议

```cpp
// 输出每次迭代的残差
std::cout << "iter=" << iter 
          << " drho=" << drho 
          << " dV=" << dV_norm << std::endl;

// 输出各项贡献
std::cout << "ΔV_ext norm: " << norm(ΔV_ext) << std::endl;
std::cout << "ΔV_H norm: " << norm(ΔV_H) << std::endl;
std::cout << "ΔV_xc norm: " << norm(ΔV_xc) << std::endl;
```

---

## 九、与基态 SCF 的对比

| 方面 | 基态 SCF | DFPT SCF |
|------|---------|---------|
| **未知量** | ρ, V_eff | Δρ, ΔV |
| **输入** | 原子位置 | ΔV_ext |
| **方程** | Kohn-Sham | Sternheimer |
| **收敛难度** | 中等 | 较难（通常）|
| **预处理** | Kerker 等 | Kerker + 屏蔽 |

---

## 相关文档

- [[dfpt-theory-basics|DFPT 基础理论]]
- [[sternheimer-solver|Sternheimer 方程求解]]
- [[response-charge-density|响应电荷密度计算]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Algorithm*
*Importance: ⭐⭐⭐⭐⭐*