# Born 有效电荷与介电张量计算

> DFPT 计算电极化性质的方法

---

## 一、Born 有效电荷

### 1.1 定义

**第一定义**（极化响应）：
$$Z_{\alpha,\beta\gamma}^* = \frac{\partial P_\beta}{\partial u_{\alpha,\gamma}} = \Omega \frac{\partial \rho}{\partial E_\beta} \frac{\partial u_{\alpha,\gamma}}{\partial \lambda}$$

**第二定义**（力响应）：
$$Z_{\alpha,\beta\gamma}^* = -\frac{\partial F_{\alpha,\gamma}}{\partial E_\beta}$$

### 1.2 物理意义

**解释**：Born 有效电荷描述原子位移与电极化的关系

- 正离子移动 → 极化变化
- 电场施加 → 原子受力

### 1.3 对称性约束

受晶体对称性约束：
$$Z_\kappa^* = \hat{R} Z_{\kappa'}^* \hat{R}^{-1}$$

其中 $\hat{R}$ 是对称操作，$\kappa'$ 是 $\kappa$ 的等价原子。

---

## 二、DFPT 计算

### 2.1 方法一：位移微扰 + 电场微扰

$$Z_{\alpha,\beta\gamma}^* = \int \frac{\partial \rho}{\partial E_\beta} \frac{\partial V_{ext}}{\partial u_{\alpha,\gamma}} d\mathbf{r}$$

**步骤**：
1. 计算电场响应：$\frac{\partial \rho}{\partial E_\beta}$
2. 计算位移微扰势：$\frac{\partial V_{ext}}{\partial u_{\alpha,\gamma}}$
3. 积分得到 Born 有效电荷

### 2.2 方法二：力响应

$$Z_{\alpha,\beta\gamma}^* = -\frac{\partial}{\partial E_\beta} \int \rho \frac{\partial V_{ext}}{\partial u_{\alpha,\gamma}} d\mathbf{r}$$

**优点**：不需要电场微扰

### 2.3 公式展开

**完整表达式**：
$$Z_{\alpha,\beta\gamma}^* = Z_\alpha^{ionic} \delta_{\beta\gamma} + Z_{\alpha,\beta\gamma}^{electronic}$$

**离子部分**：
$$Z_\alpha^{ionic} = Z_\alpha^{valence}$$

**电子部分**：
$$Z_{\alpha,\beta\gamma}^{electronic} = \int \frac{\partial \rho}{\partial u_{\alpha,\gamma}} r_\beta d\mathbf{r}$$

---

## 三、电场微扰

### 3.1 微扰势

电场 $\mathbf{E}$ 的微扰势：
$$\Delta V_E(\mathbf{r}) = -e \mathbf{E} \cdot \mathbf{r}$$

### 3.2 响应波函数

解 Sternheimer 方程：
$$\left[ H_{KS} - \epsilon_n \right] |\Delta \psi_n^E\rangle = e \mathbf{E} \cdot \mathbf{r} |\psi_n\rangle$$

### 3.3 响应电荷密度

$$\Delta \rho_E(\mathbf{r}) = 2 \sum_n^{occ} \text{Re}[\psi_n^*(\mathbf{r}) \Delta \psi_n^E(\mathbf{r})]$$

### 3.4 极化率

$$\frac{\partial \rho}{\partial E_\beta} = \Delta \rho_{E_\beta}$$

---

## 四、计算流程

### 4.1 Born 有效电荷

```
输入: 基态 ρ, ψ_n, ε_n
输出: Z*_α,βγ

步骤:
1. 对每个原子 κ:
   a. 计算位移微扰势 ∂V/∂u_α^κ
   b. 计算 Sternheimer 响应 Δρ_α^κ
   c. 计算响应电荷重心:
      Z_α,βγ^elec = ∫ Δρ_α^κ(r) r_β dr
   d. 加上离子部分:
      Z_α,βγ^* = Z_κ^val δ_βγ + Z_α,βγ^elec
```

### 4.2 验证

**声学求和规则**：
$$\sum_\kappa Z_\kappa^* = 0$$

**电荷中性**：
$$\sum_\kappa Z_\kappa^* = \sum_\kappa Z_\kappa^{valence}$$

---

## 五、电子介电张量

### 5.1 定义

$$\epsilon_{\alpha\beta}^\infty = \delta_{\alpha\beta} + 4\pi \frac{\partial P_\alpha}{\partial E_\beta}$$

### 5.2 DFPT 计算

**极化率**：
$$\chi_{\alpha\beta} = \frac{\partial P_\alpha}{\partial E_\beta} = \int r_\alpha \frac{\partial \rho}{\partial E_\beta} d\mathbf{r}$$

**介电张量**：
$$\epsilon_{\alpha\beta}^\infty = \delta_{\alpha\beta} + 4\pi \chi_{\alpha\beta}$$

### 5.3 计算流程

```
1. 对每个电场方向 β:
   a. 计算电场响应 Δρ_Eβ
   b. 计算极化响应:
      P_α^β = ∫ r_α Δρ_Eβ(r) dr
   c. 得到极化率分量:
      χ_αβ = P_α^β / E_β
2. 组装介电张量:
   ε_αβ = δ_αβ + 4π χ_αβ
```

---

## 六、离子介电张量

### 6.1 定义

$$\epsilon_{\alpha\beta}^{ion} = \frac{4\pi}{\Omega} \sum_{\kappa,\gamma,\lambda} \frac{Z_{\kappa,\alpha\gamma}^* Z_{\kappa,\beta\lambda}^*}{M_\kappa} \langle e_{\kappa\gamma} | (D^{analytic})^{-1} | e_{\kappa\lambda} \rangle$$

### 6.2 物理意义

描述离子位移对介电常数的贡献。

### 6.3 计算

需要：
1. Born 有效电荷 $Z^*$
2. 动力学矩阵解析部分 $D^{analytic}$
3. 动力学矩阵本征矢 $e$

---

## 七、总介电张量

### 7.1 公式

$$\epsilon^{total} = \epsilon^\infty + \epsilon^{ion}$$

### 7.2 低频介电常数

$$\epsilon^0 = \epsilon^\infty + \epsilon^{ion}$$

### 7.3 LO-TO 分裂

$$\omega_{LO}^2 - \omega_{TO}^2 = \frac{4\pi}{\Omega} \frac{(q \cdot Z^* \cdot e)^2}{q \cdot \epsilon^\infty \cdot q}$$

---

## 八、实现细节

### 8.1 数据结构

```cpp
struct BornEffectiveCharge {
    int nat;
    double*** Zstar;  // Zstar[nat][3][3]
    
    void compute();
    void apply_symmetry();
    void check_sum_rule();
};

struct DielectricTensor {
    double eps_elec[3][3];   // ε^∞
    double eps_ion[3][3];    // ε^ion
    double eps_total[3][3];  // ε^total
    
    void compute_electronic();
    void compute_ionic(BornEffectiveCharge& Zstar, DynamicalMatrix& D);
};
```

### 8.2 关键代码

```cpp
void compute_Zstar(
    const std::complex<double>* drho_u,  // 位移响应
    const int iat, const int ipol,
    double* Zstar_component)
{
    // 积分: Z* = ∫ Δρ(r) r dr
    for (int jpol = 0; jpol < 3; jpol++) {
        double sum = 0.0;
        for (int ir = 0; ir < nrxx; ir++) {
            sum += drho_u[ir].real() * r[jpol][ir];
        }
        Zstar_component[jpol] = sum * omega / nrxx;
    }
    
    // 加上离子部分
    Zstar_component[iat] += atom[iat].Z_val;
}
```

---

## 九、对称性处理

### 9.1 对称化

```cpp
void symmetrize_Zstar(double*** Zstar, Symmetry& symm) {
    for (int isym = 0; isym < symm.nsym; isym++) {
        for (int iat = 0; iat < nat; iat++) {
            int iat_sym = symm.map_atom[iat][isym];
            double Zstar_rot[3][3];
            
            // 旋转 Z*
            for (int a = 0; a < 3; a++) {
                for (int b = 0; b < 3; b++) {
                    Zstar_rot[a][b] = 0.0;
                    for (int c = 0; c < 3; c++) {
                        for (int d = 0; d < 3; d++) {
                            Zstar_rot[a][b] += symm.rot[a][c] * Zstar[iat][c][d] * symm.rot[b][d];
                        }
                    }
                }
            }
            
            // 平均
            for (int a = 0; a < 3; a++) {
                for (int b = 0; b < 3; b++) {
                    Zstar[iat_sym][a][b] = (Zstar[iat_sym][a][b] + Zstar_rot[a][b]) / 2;
                }
            }
        }
    }
}
```

### 9.2 求和规则检查

```cpp
void check_sum_rule(double*** Zstar) {
    double sum[3][3] = {0};
    
    for (int iat = 0; iat < nat; iat++) {
        for (int a = 0; a < 3; a++) {
            for (int b = 0; b < 3; b++) {
                sum[a][b] += Zstar[iat][a][b];
            }
        }
    }
    
    std::cout << "Sum rule check (should be 0):" << std::endl;
    for (int a = 0; a < 3; a++) {
        for (int b = 0; b < 3; b++) {
            std::cout << sum[a][b] << " ";
        }
        std::cout << std::endl;
    }
}
```

---

## 十、常见问题

### 10.1 收敛问题

**原因**：电场微扰计算需要高精度

**解决**：增加截断能和k点

### 10.2 对称性破缺

**原因**：数值误差导致对称性破缺

**解决**：强制对称化

### 10.3 求和规则不满足

**原因**：计算误差

**解决**：检查每个环节的精度

---

## 相关文档

- [[dynamical-matrix|动力学矩阵计算]]
- [[phonon-theory|声子理论]]
- [[scf-linear-response|自洽场线性响应]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Implementation*
*Importance: ⭐⭐⭐⭐⭐*