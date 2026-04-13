# 金属体系 DFPT 处理

> 金属中声子计算的费米面问题

---

## 一、金属 vs 绝缘体

### 1.1 核心差异

| 方面 | 绝缘体 | 金属 |
|------|--------|------|
| 费米面 | 无 | 存在 |
| 电子态 | 全占据或全空 | 费米面附近部分占据 |
| 能量分母 | $\epsilon_m - \epsilon_n \neq 0$ | 可能趋近于零 |

### 1.2 物理问题

**绝缘体**：
$$\Delta \psi_n = \sum_{m \neq n} \frac{\langle \psi_m | \Delta V | \psi_n \rangle}{\epsilon_n - \epsilon_m} \psi_m$$

**金属**：当 $\epsilon_m \approx \epsilon_n \approx \epsilon_F$ 时，分母趋近于零！

---

## 二、数学处理

### 2.1 问题形式化

$$\lim_{\epsilon_m \to \epsilon_n} \frac{\langle \psi_m | \Delta V | \psi_n \rangle}{\epsilon_n - \epsilon_m}$$

当两个能级简并或接近简并时，需要特殊处理。

### 2.2 展宽方法

**引入展宽函数**：

$$\Delta \psi_n = \sum_{m} \frac{\langle \psi_m | \Delta V | \psi_n \rangle}{\epsilon_n - \epsilon_m + i\eta} \psi_m$$

其中 $\eta$ 是小正数（展宽参数）。

### 2.3 展宽选择

| 方法 | 公式 | 特点 |
|------|------|------|
| Lorentzian | $\frac{1}{\epsilon_n - \epsilon_m + i\eta}$ | 简单 |
| Gaussian | $e^{-(\epsilon_n - \epsilon_m)^2/\sigma^2}$ | 光滑 |
| Fermi-Dirac | $f(\epsilon) = \frac{1}{1+e^{(\epsilon-\mu)/k_BT}}$ | 物理意义 |

---

## 三、自洽响应

### 3.1 占据数导数

金属中，占据数 $f_n$ 依赖于能量：
$$\frac{\partial f_n}{\partial \epsilon_m} \neq 0$$

### 3.2 响应电荷密度修正

$$\Delta \rho = 2 \sum_n f_n \text{Re}[\psi_n^* \Delta \psi_n] + 2 \sum_n \frac{\partial f_n}{\partial \epsilon_n} |\psi_n|^2 \Delta \epsilon_n$$

### 3.3 本征值响应

$$\Delta \epsilon_n = \langle \psi_n | \Delta V | \psi_n \rangle$$

---

## 四、双重求和

### 4.1 第一求和：占据态

$$\Delta \rho^{(1)} = 2 \sum_n^{occ} f_n \text{Re}[\psi_n^* \Delta \psi_n]$$

与绝缘体相同。

### 4.2 第二求和：费米面项

$$\Delta \rho^{(2)} = 2 \sum_n \frac{\partial f_n}{\partial \epsilon_n} |\psi_n|^2 \langle \psi_n | \Delta V | \psi_n \rangle$$

**关键**：这是金属特有的贡献。

### 4.3 处理方法

**方法一**：直接计算
$$\frac{\partial f_n}{\partial \epsilon_n} = -\frac{1}{k_B T} \frac{e^{(\epsilon_n - \mu)/k_B T}}{(1 + e^{(\epsilon_n - \mu)/k_B T})^2}$$

**方法二**：虚频积分
$$\frac{\partial f}{\partial \epsilon} = -\frac{2}{\pi} \int_0^\infty \text{Im}[G(\epsilon + i\omega)] d\omega$$

---

## 五、费米面积分

### 5.1 分母奇点

$$\frac{1}{\epsilon_m - \epsilon_n} \rightarrow \mathcal{P}\frac{1}{\epsilon_m - \epsilon_n} - i\pi \delta(\epsilon_m - \epsilon_n)$$

### 5.2 主值积分

$$\mathcal{P} \int \frac{g(\epsilon)}{\epsilon - \epsilon_F} d\epsilon = \lim_{\delta \to 0} \left[ \int_{-\infty}^{\epsilon_F - \delta} \frac{g(\epsilon)}{\epsilon - \epsilon_F} d\epsilon + \int_{\epsilon_F + \delta}^{\infty} \frac{g(\epsilon)}{\epsilon - \epsilon_F} d\epsilon \right]$$

### 5.3 delta 函数贡献

$$-i\pi \delta(\epsilon_m - \epsilon_n) \rightarrow \text{费米面项}$$

---

## 六、线性响应方程

### 6.1 修正形式

对于金属，线性响应方程需要修正：

$$\left[ H - \epsilon_n + i\eta \right] |\Delta \psi_n\rangle = -P_c \Delta V |\psi_n\rangle$$

### 6.2 复数算符

$$H - \epsilon_n + i\eta$$

这是一个复数算符，需要复数求解器。

### 6.3 共轭梯度法

**复数 CG**：

$$r = b - A x$$
$$p = r^*$$
$$\alpha = \frac{\langle r | r \rangle}{\langle p | A p \rangle}$$

---

## 七、实现策略

### 7.1 k 点采样

**问题**：费米面需要密集 k 点

**解决**：
- 使用自适应 k 点网格
- 费米面附近加密

### 7.2 展宽参数选择

**太小的展宽**：收敛慢
**太大的展宽**：精度损失

**推荐**：
$$\sigma \approx 0.01 - 0.02 \text{ Ry}$$

### 7.3 收敛测试

```python
def test_smearing_convergence(sigma_list, dk_list):
    """测试展宽和 k 点收敛性"""
    for sigma in sigma_list:
        for dk in dk_list:
            freq = compute_phonon(sigma=sigma, dk=dk)
            print(f"sigma={sigma}, dk={dk}, freq={freq}")
```

---

## 八、特殊体系

### 8.1 半金属

**特点**：零带隙，但无明确费米面

**处理**：比普通金属更复杂，需要更细致的费米面处理

### 8.2 掺杂半导体

**特点**：费米能在带隙内或导带/价带内

**处理**：根据费米能位置选择方法

### 8.3 过渡金属

**特点**：d 电子局域性强

**处理**：可能需要 DFT+U 或其他修正

---

## 九、实现细节

### 9.1 数据结构

```cpp
struct MetallicDFPT {
    double sigma;         // 展宽参数
    double fermi_energy;  // 费米能
    double* occupation;   // 占据数
    double* docc;         // d f / d epsilon
    
    void compute_docc();
    void apply_smearing(std::complex<double>* matrix);
    void add_fermi_surface_term(DynamicalMatrix& D);
};
```

### 9.2 关键函数

```cpp
// 计算占据数导数
void compute_docc(
    const double* eigenvalues,
    const double fermi_energy,
    const double sigma,
    double* docc)
{
    for (int n = 0; n < nbands; n++) {
        double x = (eigenvalues[n] - fermi_energy) / sigma;
        // Fermi-Dirac 导数
        docc[n] = -1.0 / (sigma * 4.0 * std::pow(std::cosh(x/2), 2));
    }
}

// 应用展宽
void apply_smearing(
    const double de,
    const double sigma,
    std::complex<double>& denominator)
{
    denominator = std::complex<double>(de, sigma);
}
```

---

## 十、常见问题

### 10.1 收敛慢

**原因**：费米面附近态贡献大

**解决**：增加 k 点，调整展宽

### 10.2 虚频

**原因**：展宽引入虚频

**解决**：复数求解器

### 10.3 精度

**原因**：展宽影响物理结果

**解决**：外推到 σ → 0

---

## 相关文档

- [[scf-linear-response|自洽场线性响应]]
- [[sternheimer-solver|Sternheimer 方程求解]]
- [[phonon-theory|声子理论]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Special Systems*
*Importance: ⭐⭐⭐⭐*