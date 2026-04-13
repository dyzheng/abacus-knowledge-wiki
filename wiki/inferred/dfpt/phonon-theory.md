# 声子理论与计算

> 晶格振动的基础理论和 DFPT 计算方法

---

## 一、声子基础

### 1.1 什么是声子？

**定义**：声子是晶格振动的量子化，是晶格振动的元激发。

**物理意义**：
- 描述固体中原子的集体振动
- 决定热学性质（比热、热导率）
- 影响电声耦合和超导性

### 1.2 色散关系

声子频率 $\omega$ 与波矢 $\mathbf{q}$ 的关系：
$$\omega = \omega(\mathbf{q})$$

**典型色散**：
- 声学支：$\omega \propto q$（小 q）
- 光学支：$\omega > 0$（q → 0）

### 1.3 声子模式

**本征方程**：
$$\sum_{\beta} D_{\alpha\beta}(\mathbf{q}) e_{\beta}^{\nu}(\mathbf{q}) = \omega_{\nu}^2(\mathbf{q}) e_{\alpha}^{\nu}(\mathbf{q})$$

其中：
- $D_{\alpha\beta}(\mathbf{q})$：动力学矩阵
- $e_{\alpha}^{\nu}(\mathbf{q})$：本征矢（振动模式）
- $\omega_{\nu}(\mathbf{q})$：本征值（振动频率）

---

## 二、动力学矩阵

### 2.1 定义

$$D_{\alpha\beta}(\mathbf{q}) = \frac{1}{\sqrt{M_\alpha M_\beta}} \Phi_{\alpha\beta}(\mathbf{q})$$

其中 $\Phi_{\alpha\beta}(\mathbf{q})$ 是力常数矩阵的傅里叶变换。

### 2.2 力常数矩阵

$$\Phi_{\alpha\beta}(\mathbf{R},\mathbf{R}') = \frac{\partial^2 E}{\partial u_\alpha(\mathbf{R}) \partial u_\beta(\mathbf{R}')}$$

### 2.3 DFPT 计算

通过二阶能量导数：
$$\Phi_{\alpha\beta}(\mathbf{q}) = \int \frac{\partial \rho}{\partial u_\alpha(\mathbf{q})} \frac{\partial V_{ext}}{\partial u_\beta(-\mathbf{q})} d\mathbf{r} + \int \rho \frac{\partial^2 V_{ext}}{\partial u_\alpha \partial u_\beta} d\mathbf{r}$$

---

## 三、Γ 点与一般 q 点

### 3.1 Γ 点声子

**特点**：
- $\mathbf{q} = 0$
- 晶胞内振动模式
- 计算相对简单

**声学模处理**：
- 三个零频模式（平移对称性）
- 需要特殊归一化

### 3.2 一般 q 点

**特点**：
- $\mathbf{q} \neq 0$
- 需要考虑相位因子
- 计算量更大

**实现方法**：
1. 傅里叶插值
2. 直接计算（小超胞方法）

### 3.3 q 点采样

**Monkhorst-Pack 网格**：
$$\mathbf{q} = \frac{n_1}{N_1}\mathbf{b}_1 + \frac{n_2}{N_2}\mathbf{b}_2 + \frac{n_3}{N_3}\mathbf{b}_3$$

**采样密度选择**：
- 精度要求高 → 密网格
- 计算量大 → 稀网格

---

## 四、LO-TO 分裂

### 4.1 物理起源

**纵向光学模（LO）**：原子位移平行于波矢
**横向光学模（TO）**：原子位移垂直于波矢

**分裂原因**：
- LO 模产生宏观极化场
- 极化场产生附加恢复力
- LO 频率 > TO 频率

### 4.2 数学描述

**非解析项**：
$$D^{NA}_{\alpha\beta}(\mathbf{q}) = \frac{4\pi}{\Omega} \frac{(\mathbf{q}\cdot\mathbf{Z}^*_\alpha)(\mathbf{q}\cdot\mathbf{Z}^*_\beta)}{\mathbf{q}\cdot\boldsymbol{\epsilon}^{\infty}\cdot\mathbf{q}}$$

其中：
- $\mathbf{Z}^*$：Born 有效电荷
- $\boldsymbol{\epsilon}^{\infty}$：电子介电张量

### 4.3 处理方法

**方法**：在动力学矩阵中加入非解析项

**方向依赖性**：
$$\lim_{\mathbf{q}\to 0} D(\mathbf{q}) = D^{analytic} + D^{NA}(\hat{\mathbf{q}})$$

---

## 五、声子热力学

### 5.1 振动自由能

$$F_{vib} = k_B T \sum_{\mathbf{q},\nu} \ln\left[2\sinh\left(\frac{\hbar\omega_{\nu}(\mathbf{q})}{2k_B T}\right)\right]$$

### 5.2 振动熵

$$S_{vib} = -\left(\frac{\partial F_{vib}}{\partial T}\right)_V$$

### 5.3 振动比热

$$C_V = T\left(\frac{\partial S_{vib}}{\partial T}\right)_V$$

**高温极限**：$C_V \to 3Nk_B$（Dulong-Petit 定律）
**低温极限**：$C_V \propto T^3$（Debye 定律）

---

## 六、声子态密度

### 6.1 定义

$$g(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \delta(\omega - \omega_{\nu}(\mathbf{q}))$$

### 6.2 计算方法

**四面体方法**：
1. 将布里渊区划分为四面体
2. 在四面体内线性插值
3. 积分计算态密度

**高斯展宽**：
$$g(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \frac{1}{\sqrt{2\pi}\sigma} \exp\left(-\frac{(\omega - \omega_{\nu}(\mathbf{q}))^2}{2\sigma^2}\right)$$

---

## 七、Born 有效电荷

### 7.1 定义

$$Z^*_{\alpha,\beta\gamma} = \frac{\partial P_\beta}{\partial u_{\alpha,\gamma}} = -\frac{\partial F_{\alpha,\gamma}}{\partial E_\beta}$$

**物理意义**：
- 描述原子位移与电极化的关系
- 也描述电场对原子力的作用

### 7.2 DFPT 计算

**方法一**：位移微扰 + 电场微扰
$$Z^* = -\frac{\partial^2 E}{\partial \mathbf{u} \partial \mathbf{E}}$$

**方法二**：Berry Phase 方法

### 7.3 对称性约束

$$Z^*_{\alpha} = \{Z^*_{\alpha,\beta\gamma}\}$$

受晶体对称性约束：
$$Z^*_{\alpha} = \hat{R} Z^*_{\alpha'} \hat{R}^{-1}$$

---

## 八、介电张量

### 8.1 电子介电张量

$$\epsilon^{\infty}_{\alpha\beta} = \delta_{\alpha\beta} + \frac{4\pi e^2}{\Omega} \frac{\partial^2 E}{\partial E_\alpha \partial E_\beta}$$

### 8.2 离子介电张量

$$\epsilon^{ion}_{\alpha\beta} = \frac{4\pi}{\Omega} \sum_{\kappa,\gamma,\lambda} \frac{Z^*_{\kappa,\alpha\gamma} Z^*_{\kappa,\beta\lambda}}{M_\kappa} \langle e_{\kappa\gamma} | (D^{analytic})^{-1} | e_{\kappa\lambda} \rangle$$

### 8.3 总介电张量

$$\epsilon^{total} = \epsilon^{\infty} + \epsilon^{ion}$$

---

## 九、计算流程

### 9.1 Γ 点声子计算

```
1. 运行基态 SCF
2. 计算 Born 有效电荷
3. 计算电子介电张量
4. 计算动力学矩阵（解析部分）
5. 加入非解析项（LO-TO 分裂）
6. 对角化动力学矩阵
7. 得到声子频率和模式
```

### 9.2 一般 q 点声子

```
1. 运行基态 SCF
2. 对每个 q 点：
   a. 计算 q 点响应
   b. 构建动力学矩阵
3. 傅里叶插值（可选）
4. 计算色散曲线
```

---

## 相关文档

- [[dfpt-theory-basics|DFPT 基础理论]]
- [[sternheimer-solver|Sternheimer 方程求解]]
- [[born-charge-dielectric|Born 有效电荷与介电张量]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: Phonon Theory*
*Importance: ⭐⭐⭐⭐⭐*