# 响应电荷密度计算

> DFPT 中响应电荷密度的详细计算方法

---

## 一、基本公式

### 1.1 线性响应电荷密度

$$\Delta \rho(\mathbf{r}) = 2 \sum_n^{occ} \text{Re}[\psi_n^*(\mathbf{r}) \Delta \psi_n(\mathbf{r})]$$

### 1.2 Sternheimer 表达式

利用 Sternheimer 方程的解：

$$\Delta \rho(\mathbf{r}) = 2 \sum_n^{occ} \text{Re}\left[ \psi_n^*(\mathbf{r}) \sum_{m \neq n} \frac{\langle \psi_m | \Delta V | \psi_n \rangle}{\epsilon_n - \epsilon_m} \psi_m(\mathbf{r}) \right]$$

---

## 二、平面波展开

### 2.1 基态波函数

$$\psi_{n\mathbf{k}}(\mathbf{r}) = \frac{1}{\sqrt{\Omega}} \sum_{\mathbf{G}} c_{n\mathbf{k}}(\mathbf{G}) e^{i(\mathbf{G}+\mathbf{k})\cdot\mathbf{r}}$$

### 2.2 响应波函数

$$\Delta \psi_{n\mathbf{k}}(\mathbf{r}) = \frac{1}{\sqrt{\Omega}} \sum_{\mathbf{G}} \Delta c_{n\mathbf{k}}(\mathbf{G}) e^{i(\mathbf{G}+\mathbf{k})\cdot\mathbf{r}}$$

### 2.3 响应电荷密度

$$\Delta \rho(\mathbf{r}) = \frac{2}{\Omega} \sum_{n\mathbf{k}} w_{n\mathbf{k}} \text{Re}\left[ \sum_{\mathbf{G},\mathbf{G}'} c_{n\mathbf{k}}^*(\mathbf{G}') \Delta c_{n\mathbf{k}}(\mathbf{G}') e^{i(\mathbf{G}-\mathbf{G}')\cdot\mathbf{r}} \right]$$

**倒空间**：
$$\Delta \rho(\mathbf{G}) = \frac{2}{\Omega} \sum_{n\mathbf{k}} w_{n\mathbf{k}} \sum_{\mathbf{G}'} c_{n\mathbf{k}}^*(\mathbf{G}') \Delta c_{n\mathbf{k}}(\mathbf{G}' + \mathbf{G})$$

---

## 三、计算方法

### 3.1 直接求和法

**优点**：简单直接

**缺点**：需要所有非占据态，计算量大

```python
def calc_drho_direct(psi, dpsi, occupations):
    """直接求和计算响应电荷密度"""
    drho = np.zeros(nrxx, dtype=complex)
    
    for n in range(nbands):
        if occupations[n] > 0:
            drho += 2 * occupations[n] * np.real(
                np.conj(psi[n]) * dpsi[n]
            )
    
    return drho
```

### 3.2 Sternheimer 方法

**优点**：不需要非占据态

**缺点**：需要求解线性方程

```python
def calc_drho_sternheimer(psi, delta_V, H, epsilon):
    """通过 Sternheimer 方程计算响应电荷密度"""
    drho = np.zeros(nrxx, dtype=complex)
    
    for n in range(nbands):
        if occupations[n] > 0:
            # 解 Sternheimer 方程
            dpsi = solve_sternheimer(H, epsilon[n], delta_V, psi[n])
            
            # 计算贡献
            drho += 2 * occupations[n] * np.real(
                np.conj(psi[n]) * dpsi
            )
    
    return drho
```

### 3.3 共轭梯度法

**迭代求解**：

```
1. 初始化: r = -P_c ΔV |ψ_n⟩, p = r
2. 循环:
   a. Ap = P_c (H - ε_n) P_c |p⟩
   b. α = ⟨r|r⟩ / ⟨p|Ap⟩
   c. |Δψ⟩ += α|p⟩
   d. r_new = r - α|Ap⟩
   e. β = ⟨r_new|r_new⟩ / ⟨r|r⟩
   f. |p⟩ = |r_new⟩ + β|p⟩
   g. 收敛检查
```

---

## 四、特殊情况处理

### 4.1 金属体系

**问题**：费米面附近态贡献大

**方法**：展宽技术

$$\Delta \rho = 2 \sum_n f_n \text{Re}[\psi_n^* \Delta \psi_n] + 2 \sum_n \frac{\partial f_n}{\partial \epsilon_n} \text{Re}[\psi_n^* \Delta \psi_n^{(0)}]$$

其中：
- $f_n$：Fermi-Dirac 分布
- $\Delta \psi_n^{(0)}$：零级响应（不包含展宽项）

### 4.2 简并态

**问题**：分母为零

**方法**：特殊处理

$$\lim_{\epsilon_m \to \epsilon_n} \frac{\langle \psi_m | \Delta V | \psi_n \rangle}{\epsilon_m - \epsilon_n}$$

使用洛必达法则或对角化简并子空间。

### 4.3 自旋极化

**自旋分辨响应**：
$$\Delta \rho_\uparrow(\mathbf{r}) = \sum_n^{occ,\uparrow} [\psi_{n\uparrow}^* \Delta \psi_{n\uparrow} + c.c.]$$
$$\Delta \rho_\downarrow(\mathbf{r}) = \sum_n^{occ,\downarrow} [\psi_{n\downarrow}^* \Delta \psi_{n\downarrow} + c.c.]$$

---

## 五、归一化条件

### 5.1 电荷守恒

$$\int \Delta \rho(\mathbf{r}) d\mathbf{r} = 0$$

**验证**：
$$\int \Delta \rho d\mathbf{r} = 2 \sum_n \text{Re}[\langle \psi_n | \Delta \psi_n \rangle] = 0$$

因为 $|\Delta \psi_n\rangle$ 垂直于 $|\psi_n\rangle$。

### 5.2 投影实现

在 Sternheimer 求解中，强制投影：

$$|\Delta \psi_n\rangle \leftarrow P_c |\Delta \psi_n\rangle$$

---

## 六、数值实现

### 6.1 平面波代码框架

```cpp
void compute_response_charge(
    const std::complex<double>* psi,      // 基态波函数
    const std::complex<double>* dpsi,     // 响应波函数
    const double* occupations,
    std::complex<double>* drho,           // 输出
    const int npw,
    const int nbands)
{
    // 初始化
    for (int ig = 0; ig < npw; ig++) {
        drho[ig] = 0.0;
    }
    
    // 占据态求和
    for (int n = 0; n < nbands; n++) {
        if (occupations[n] > 0) {
            for (int ig = 0; ig < npw; ig++) {
                drho[ig] += 2.0 * occupations[n] * std::conj(psi[n*npw + ig]) * dpsi[n*npw + ig];
            }
        }
    }
    
    // 取实部
    for (int ig = 0; ig < npw; ig++) {
        drho[ig] = std::real(drho[ig]);
    }
}
```

### 6.2 实空间转换

```cpp
void drho_recip_to_real(
    const std::complex<double>* drho_G,
    double* drho_R,
    const PW_Basis* basis)
{
    // FFT 变换
    basis->recip2real(drho_G, drho_R);
}
```

---

## 七、精度控制

### 7.1 截断能

**响应波函数截断**：
- 通常与基态相同
- 高精度需求时增加 20-30%

### 7.2 收敛判据

**相对残差**：
$$\frac{\|\Delta \rho^{new} - \Delta \rho^{old}\|}{\|\Delta \rho\|} < \eta$$

**推荐值**：
- 声子计算：$\eta = 10^{-10}$
- Born 有效电荷：$\eta = 10^{-12}$

### 7.3 k 点收敛

**测试方法**：
- 逐步增加 k 点网格
- 检查 Δρ 的变化

---

## 八、与其他模块的关系

### 8.1 输入

- 基态波函数 ψ_n
- 基态本征值 ε_n
- 响应势 ΔV

### 8.2 输出

- 响应电荷密度 Δρ
- 用于计算 ΔV_H, ΔV_xc
- 用于计算动力学矩阵

### 8.3 调用关系

```
Sternheimer 求解器
    ↓ 提供 Δψ_n
响应电荷密度计算
    ↓ 提供 Δρ
响应势计算
    ↓ 提供 ΔV_H, ΔV_xc
自洽循环
```

---

## 相关文档

- [[scf-linear-response|自洽场线性响应]]
- [[dynamical-matrix|动力学矩阵计算]]
- [[sternheimer-solver|Sternheimer 方程求解]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Implementation*
*Importance: ⭐⭐⭐⭐⭐*