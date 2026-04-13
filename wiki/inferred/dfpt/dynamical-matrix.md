# 动力学矩阵计算

> DFPT 中动力学矩阵的计算方法和实现

---

## 一、动力学矩阵定义

### 1.1 基本定义

$$D_{\alpha\beta}(\mathbf{q}) = \frac{1}{\sqrt{M_\alpha M_\beta}} \frac{\partial^2 E}{\partial u_\alpha(\mathbf{q}) \partial u_\beta(-\mathbf{q})}$$

其中：
- $\alpha, \beta$：原子和方向指标
- $M_\alpha$：原子质量
- $u_\alpha(\mathbf{q})$：q 点的原子位移

### 1.2 分量展开

$$D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}) = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \Phi_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q})$$

其中 $\kappa, \kappa'$ 是原子指标，$\alpha, \beta$ 是笛卡尔方向。

---

## 二、DFPT 计算公式

### 2.1 二阶能量导数

$$\frac{\partial^2 E}{\partial u_\alpha \partial u_\beta} = \int \frac{\partial \rho}{\partial u_\alpha} \frac{\partial V_{ext}}{\partial u_\beta} d\mathbf{r} + \int \rho \frac{\partial^2 V_{ext}}{\partial u_\alpha \partial u_\beta} d\mathbf{r}$$

### 2.2 完整表达式

$$D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}) = D_{\alpha\beta}^{\kappa\kappa',asymp}(\mathbf{q}) + D_{\alpha\beta}^{\kappa\kappa',elec}(\mathbf{q})$$

**渐近部分**（Ewald 项）：
$$D_{\alpha\beta}^{\kappa\kappa',asymp} = \frac{\partial^2 E_{Ewald}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}}$$

**电子部分**：
$$D_{\alpha\beta}^{\kappa\kappa',elec} = \int \frac{\partial \rho}{\partial u_\alpha^\kappa(\mathbf{q})} \frac{\partial V_{ext}}{\partial u_\beta^{\kappa'}(-\mathbf{q})} d\mathbf{r} + \int \rho \frac{\partial^2 V_{ext}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}} d\mathbf{r}$$

---

## 三、微扰势计算

### 3.1 一阶微扰势

**局域势微扰**：
$$\frac{\partial V_{loc}}{\partial u_\alpha^\kappa(\mathbf{q})} = \sum_{\mathbf{G}} \frac{\partial V_{loc}^\kappa(\mathbf{G})}{\partial u_\alpha^\kappa} e^{i\mathbf{q}\cdot\mathbf{R}_\kappa}$$

**非局域势微扰**：
$$\frac{\partial V_{NL}}{\partial u_\alpha^\kappa(\mathbf{q})} = \sum_{lm} |\beta_{lm}^\kappa\rangle \frac{\partial D_{lm,l'm'}^\kappa}{\partial u_\alpha^\kappa} \langle \beta_{l'm'}^\kappa|$$

### 3.2 投影函数导数

$$\frac{\partial \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})}{\partial u_\alpha^\kappa} = i(G_\alpha + q_\alpha) \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})$$

---

## 四、响应电荷密度

### 4.1 对位移的响应

$$\Delta \rho_\alpha^\kappa(\mathbf{q}, \mathbf{r}) = \frac{\partial \rho(\mathbf{r})}{\partial u_\alpha^\kappa(\mathbf{q})}$$

### 4.2 计算

通过 Sternheimer 方程：
$$\left[ H_{KS} - \epsilon_n \right] |\Delta \psi_n^\alpha(\mathbf{q})\rangle = -\frac{\partial V}{\partial u_\alpha^\kappa(\mathbf{q})} |\psi_n\rangle$$

然后：
$$\Delta \rho_\alpha^\kappa(\mathbf{q}, \mathbf{r}) = 2 \sum_n^{occ} \text{Re}[\psi_n^*(\mathbf{r}) \Delta \psi_n^\alpha(\mathbf{q}, \mathbf{r})]$$

---

## 五、动力学矩阵构建

### 5.1 电子贡献

$$D_{\alpha\beta}^{\kappa\kappa',elec}(\mathbf{q}) = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \left[ \int \Delta \rho_\alpha^\kappa(\mathbf{q}) \frac{\partial V_{ext}}{\partial u_\beta^{\kappa'}(-\mathbf{q})} d\mathbf{r} + \int \rho \frac{\partial^2 V_{ext}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}} d\mathbf{r} \right]$$

### 5.2 Ewald 贡献

$$D_{\alpha\beta}^{\kappa\kappa',Ewald}(\mathbf{q}) = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \frac{\partial^2 E_{Ewald}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}}$$

**Ewald 能量二阶导数**：
$$\frac{\partial^2 E_{Ewald}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}} = \sum_{\mathbf{R}} \frac{Z_\kappa Z_{\kappa'}}{|\mathbf{R} + \mathbf{r}_{\kappa\kappa'}|^3} \left[ \delta_{\alpha\beta} - 3 \frac{(\mathbf{R} + \mathbf{r}_{\kappa\kappa'})_\alpha (\mathbf{R} + \mathbf{r}_{\kappa\kappa'})_\beta}{|\mathbf{R} + \mathbf{r}_{\kappa\kappa'}|^2} \right]$$

---

## 六、非解析项（LO-TO 分裂）

### 6.1 公式

$$D_{\alpha\beta}^{NA}(\mathbf{q}) = \frac{4\pi}{\Omega} \frac{(\mathbf{q}\cdot\mathbf{Z}_\alpha^*)(\mathbf{q}\cdot\mathbf{Z}_\beta^*)}{\mathbf{q}\cdot\boldsymbol{\epsilon}^\infty\cdot\mathbf{q}}$$

### 6.2 加入方式

在动力学矩阵对角化前加入：

$$D_{total}(\mathbf{q}) = D_{analytic}(\mathbf{q}) + D_{NA}(\mathbf{q})$$

### 6.3 方向依赖性

非解析项依赖于 $\mathbf{q}$ 的方向，而非大小：

$$\lim_{\mathbf{q}\to 0} D_{NA}(\mathbf{q}) = D_{NA}(\hat{\mathbf{q}})$$

---

## 七、Γ 点特殊处理

### 7.1 声学模

**三个零频模式**：对应三个平移自由度

**声学求和规则**：
$$\sum_{\kappa} D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}=0) = 0$$

### 7.2 归一化

**本征矢归一化**：
$$\sum_{\kappa,\alpha} e_{\alpha}^{\nu}(\kappa) e_{\alpha}^{\nu'}(\kappa)^* = \delta_{\nu\nu'}$$

**质量加权**：
$$\sum_{\kappa,\alpha} M_\kappa e_{\alpha}^{\nu}(\kappa) e_{\alpha}^{\nu'}(\kappa)^* = \delta_{\nu\nu'}$$

---

## 八、计算流程

### 8.1 Γ 点

```
1. 计算基态 SCF
2. 计算 Born 有效电荷 Z*
3. 计算介电张量 ε^∞
4. 计算响应电荷密度 Δρ_α^κ (α = x,y,z; κ = 1,...,nat)
5. 计算解析部分 D_analytic
6. 计算非解析项 D_NA
7. 对角化 D_total
8. 得到频率和模式
```

### 8.2 一般 q 点

```
for each q in q_list:
    1. 计算响应电荷密度 Δρ_α^κ(q)
    2. 计算动力学矩阵 D(q)
    3. 对角化得到 ω_ν(q), e_ν(q)
```

---

## 九、实现细节

### 9.1 数据结构

```cpp
struct DynamicalMatrix {
    int nat;                    // 原子数
    int nmode;                  // 3*nat
    std::complex<double>** D;   // D[3*nat][3*nat]
    double* masses;             // 原子质量
    
    void compute_electronic();
    void compute_ewald();
    void add_nonanalytic(q, Zstar, epsilon);
    void diagonalize(double* freq, std::complex<double>** evec);
};
```

### 9.2 并行计算

**q 点并行**：
- 每个 q 点独立计算
- 易于并行化

**k 点并行**：
- 响应电荷密度计算中的 k 点求和
- 需要通信

---

## 十、对称性利用

### 10.1 动力学矩阵对称性

$$D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{q}) = \sum_{\mathbf{R}} D_{\alpha\beta}^{\kappa\kappa'}(\mathbf{R}) e^{i\mathbf{q}\cdot\mathbf{R}}$$

### 10.2 不可约表示

利用空间群对称性：
- 减少需要计算的 q 点
- 约化动力学矩阵维度

---

## 相关文档

- [[response-charge-density|响应电荷密度计算]]
- [[born-charge-dielectric|Born 有效电荷与介电张量]]
- [[phonon-theory|声子理论]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Implementation*
*Importance: ⭐⭐⭐⭐⭐*