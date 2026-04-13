# 压电张量计算

> DFPT 计算压电系数的方法

---

## 一、压电效应

### 1.1 物理定义

**正压电效应**：应变 → 极化
$$P_\alpha = e_{\alpha,\beta\gamma} \epsilon_{\beta\gamma}$$

**逆压电效应**：电场 → 应变
$$\epsilon_{\beta\gamma} = d_{\alpha,\beta\gamma} E_\alpha$$

### 1.2 压电张量

**形式**：
$$e_{\alpha,\beta\gamma} = \frac{\partial P_\alpha}{\partial \epsilon_{\beta\gamma}}$$

**对称性**：
$$e_{\alpha,\beta\gamma} = e_{\alpha,\gamma\beta}$$

---

## 二、DFPT 计算

### 2.1 应变微扰

**应变张量**：
$$\epsilon_{\beta\gamma} = \frac{1}{2}\left(\frac{\partial u_\beta}{\partial r_\gamma} + \frac{\partial u_\gamma}{\partial r_\beta}\right)$$

**微扰势**：
$$\frac{\partial V}{\partial \epsilon_{\beta\gamma}}$$

### 2.2 计算公式

**方法**：应变微扰 + 电场微扰

$$e_{\alpha,\beta\gamma} = \frac{\partial P_\alpha}{\partial \epsilon_{\beta\gamma}} = -\frac{\partial \sigma_{\beta\gamma}}{\partial E_\alpha}$$

### 2.3 对称性约束

受晶体点群约束：
$$e = \hat{R} \cdot e \cdot \hat{R}^{-1} \cdot \hat{R}^{-1}$$

---

## 三、电子压电张量

### 3.1 定义

$$e_{\alpha,\beta\gamma}^{el} = \frac{\partial P_\alpha^{el}}{\partial \epsilon_{\beta\gamma}}$$

### 3.2 计算

**步骤**：
1. 计算应变微扰势
2. 计算 Sternheimer 响应
3. 计算极化响应

### 3.3 公式

$$e_{\alpha,\beta\gamma}^{el} = \int \frac{\partial \rho}{\partial \epsilon_{\beta\gamma}} r_\alpha d\mathbf{r}$$

---

## 四、离子压电张量

### 4.1 定义

$$e_{\alpha,\beta\gamma}^{ion} = \sum_\kappa Z_\kappa^* \frac{\partial u_\alpha^\kappa}{\partial \epsilon_{\beta\gamma}}$$

### 4.2 内应变

**内应变**：原子相对位置随宏观应变的变化

$$\frac{\partial u_\alpha^\kappa}{\partial \epsilon_{\beta\gamma}}$$

### 4.3 计算

**方法**：求解内应变方程

$$\sum_{\kappa'} \Phi_{\alpha\beta}^{\kappa\kappa'} \frac{\partial u_\alpha^\kappa}{\partial \epsilon_{\beta\gamma}} = -\frac{\partial F_\alpha^\kappa}{\partial \epsilon_{\beta\gamma}}$$

---

## 五、总压电张量

### 5.1 公式

$$e^{total} = e^{el} + e^{ion}$$

### 5.2 固定离子 vs 放松离子

| 情况 | 公式 |
|------|------|
| 固定离子 | $e^{clamped} = e^{el}$ |
| 放松离子 | $e^{relaxed} = e^{el} + e^{ion}$ |

---

## 六、实现流程

### 6.1 完整流程

```
1. 计算基态 SCF
2. 计算 Born 有效电荷 Z*
3. 对每个应变分量 (βγ):
   a. 计算应变微扰势
   b. 计算 Sternheimer 响应 Δρ_ε
   c. 计算电子压电: e_el[α,βγ] = ∫ Δρ_ε r_α dr
4. 计算内应变（如果需要）
5. 计算离子压电: e_ion = Σ Z* · du/dε
6. 组装总压电张量
```

### 6.2 应变分量选择

**独立应变分量**：6个

| 分量 | 物理意义 |
|------|---------|
| ε_xx | x方向拉伸 |
| ε_yy | y方向拉伸 |
| ε_zz | z方向拉伸 |
| ε_xy | xy剪切 |
| ε_xz | xz剪切 |
| ε_yz | yz剪切 |

---

## 七、应变微扰势

### 7.1 晶格变化

$$\mathbf{r}' = (1 + \epsilon) \mathbf{r}$$

### 7.2 势能变化

$$V'(\mathbf{r}') = V(\mathbf{r})$$

### 7.3 微扰势

$$\frac{\partial V}{\partial \epsilon_{\beta\gamma}} = -\frac{\partial V}{\partial r_\beta} r_\gamma - \frac{\partial V}{\partial r_\gamma} r_\beta$$

---

## 八、实现细节

### 8.1 数据结构

```cpp
struct PiezoelectricTensor {
    double e_clamped[3][6];    // 固定离子
    double e_relaxed[3][6];    // 放松离子
    
    void compute_electronic();
    void compute_ionic();
    void apply_symmetry();
};
```

### 8.2 关键代码

```cpp
void compute_piezoelectric(
    const std::complex<double>* drho_strain,
    const double* r,
    const int ipol_strain,
    double* e_elec)
{
    // e_el[α,βγ] = ∫ Δρ_ε r_α dr
    for (int ipol_polar = 0; ipol_polar < 3; ipol_polar++) {
        double sum = 0.0;
        for (int ir = 0; ir < nrxx; ir++) {
            sum += drho_strain[ir].real() * r[ipol_polar][ir];
        }
        e_elec[ipol_polar] = sum * omega / nrxx;
    }
}
```

---

## 九、对称性处理

### 9.1 点群约束

| 点群 | 独立分量数 |
|------|-----------|
| C1 | 18 |
| C2 | 10 |
| D2 | 3 |
| T, O | 1 |

### 9.2 对称化代码

```python
def symmetrize_piezoelectric(e, symmetry_operations):
    """对称化压电张量"""
    e_sym = np.zeros_like(e)
    
    for op in symmetry_operations:
        rotation = op['rotation']
        e_rot = np.einsum('i,jk->ijk', rotation, 
                          np.einsum('jk,l->jkl', rotation, 
                                   np.einsum('ab,bc->ac', rotation, e)))
        e_sym += e_rot
    
    e_sym = e_sym / len(symmetry_operations)
    
    return e_sym
```

---

## 十、常见问题

### 10.1 单位转换

| 单位 | 值 |
|------|-----|
| C/m² | 国际单位 |
| e/Å | 电子单位 |
| 1 C/m² ≈ 16.0 e/Å² |

### 10.2 放松 vs 固定

**实验测量**：通常对应放松离子情况

### 10.3 非中心对称

**必要条件**：晶体必须非中心对称才能有压电效应

---

## 相关文档

- [[born-charge-dielectric|Born有效电荷与介电张量]]
- [[dynamical-matrix|动力学矩阵]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Properties*
*Importance: ⭐⭐⭐*