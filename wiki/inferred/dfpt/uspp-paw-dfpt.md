# USPP/PAW DFPT 处理

> 超软赝势和 PAW 方法在 DFPT 中的特殊处理

---

## 一、USPP 基础

### 1.1 USPP 简介

**问题**：模守恒赝势需要高截断能

**解决**：引入辅助基函数 $|\tilde{\phi}\rangle$，放宽模守恒条件

### 1.2 USPP 伪波函数

$$|\tilde{\psi}_n\rangle = \sum_i c_{ni} |\tilde{\phi}_i\rangle$$

### 1.3 重叠矩阵

$$S = 1 + \sum_I \sum_{lm,l'm'} |\beta_I^{lm}\rangle Q_I^{lm,l'm'} \langle \beta_I^{l'm'}|$$

---

## 二、USPP 在 DFPT 中的特殊问题

### 2.1 三个额外项

| 项 | 来源 | 说明 |
|----|------|------|
| Q 矩阵响应 | $\frac{\partial Q}{\partial u}$ | USPP 特有 |
| 重叠矩阵响应 | $\frac{\partial S}{\partial u}$ | 来自 Q 矩阵 |
| 投影函数响应 | $\frac{\partial \beta}{\partial u}$ | 与 NCPP 相同 |

### 2.2 能量表达式

$$E = \sum_n f_n \langle \tilde{\psi}_n | H | \tilde{\psi}_n \rangle + E_{aug}$$

其中 $E_{aug}$ 是增广修正项。

### 2.3 二阶导数

$$\frac{\partial^2 E}{\partial u_\alpha \partial u_\beta} = \frac{\partial^2 E_{band}}{\partial u_\alpha \partial u_\beta} + \frac{\partial^2 E_{aug}}{\partial u_\alpha \partial u_\beta}$$

---

## 三、Q 矩阵响应

### 3.1 Q 矩阵定义

$$Q_{lm,l'm'}^I(\mathbf{q}) = \int q_{lm,l'm'}^I(\mathbf{r}) e^{-i\mathbf{q}\cdot\mathbf{r}} d\mathbf{r}$$

### 3.2 Q 矩阵导数

$$\frac{\partial Q_{lm,l'm'}^I(\mathbf{q})}{\partial u_\alpha^I} = i q_\alpha Q_{lm,l'm'}^I(\mathbf{q})$$

### 3.3 动力学矩阵贡献

$$D_{\alpha\beta}^{Q} = \frac{1}{\sqrt{M_I M_J}} \sum_{lm,l'm'} becp_{lm}^I \frac{\partial Q^{IJ}}{\partial u_\alpha^I} becp_{l'm'}^J$$

---

## 四、重叠矩阵响应

### 4.1 归一化条件

$$\langle \tilde{\psi}_n | S | \tilde{\psi}_m \rangle = \delta_{nm}$$

### 4.2 响应方程

对位移求导：
$$\langle \Delta \tilde{\psi}_n | S | \tilde{\psi}_n \rangle + \langle \tilde{\psi}_n | \Delta S | \tilde{\psi}_n \rangle + \langle \tilde{\psi}_n | S | \Delta \tilde{\psi}_n \rangle = 0$$

### 4.3 重叠矩阵响应

$$\Delta S = \sum_I \sum_{lm,l'm'} \left[ |\Delta \beta_I^{lm}\rangle Q_I^{lm,l'm'} \langle \beta_I^{l'm'}| + |\beta_I^{lm}\rangle \Delta Q_I^{lm,l'm'} \langle \beta_I^{l'm'}| + |\beta_I^{lm}\rangle Q_I^{lm,l'm'} \langle \Delta \beta_I^{l'm'}| \right]$$

---

## 五、增广修正

### 5.1 增广电荷

$$\tilde{\rho}(\mathbf{r}) = \rho_{smooth}(\mathbf{r}) + \rho_{aug}(\mathbf{r})$$

### 5.2 增广修正能量

$$E_{aug} = \int \rho_{aug} V_{eff} d\mathbf{r} + E_{xc}[\rho_{aug}]$$

### 5.3 响应增广电荷

$$\Delta \rho_{aug} = \sum_I \sum_{lm,l'm'} \Delta becp_{lm}^I Q_I^{lm,l'm'} becp_{l'm'}^I$$

---

## 六、动力学矩阵计算

### 6.1 完整公式

$$D_{\alpha\beta}^{US} = D_{\alpha\beta}^{NCPP} + D_{\alpha\beta}^{Q} + D_{\alpha\beta}^{aug}$$

### 6.2 NCPP 部分

与非守恒赝势相同。

### 6.3 Q 矩阵部分

$$D_{\alpha\beta}^{Q} = \frac{2}{\sqrt{M_I M_J}} \sum_{n\mathbf{k}} f_{n\mathbf{k}} \sum_{lm,l'm',\nu\nu'} becp_{lm}^I \frac{\partial Q^{IJ}}{\partial u_\alpha^I} becp_{l'm'}^J$$

### 6.4 增广部分

$$D_{\alpha\beta}^{aug} = \frac{1}{\sqrt{M_I M_J}} \frac{\partial^2 E_{aug}}{\partial u_\alpha^I \partial u_\beta^J}$$

---

## 七、PAW 方法

### 7.1 PAW 变换

$$|\psi_n\rangle = \mathcal{T} |\tilde{\psi}_n\rangle$$

其中 $\mathcal{T}$ 是 PAW 变换算符：
$$\mathcal{T} = 1 + \sum_I (|\phi_I\rangle - |\tilde{\phi}_I\rangle) \langle \tilde{p}_I|$$

### 7.2 与 USPP 的关系

PAW 可以看作 USPP 的全电子对应物：
- USPP：$\tilde{\phi}$ 是赝原子轨道
- PAW：$\phi$ 是全电子轨道

### 7.3 DFPT 处理

PAW 的 DFPT 处理与 USPP 类似，但需要额外考虑：
- 原子球内的响应
- 补偿电荷的导数
- 中心区域修正

---

## 八、实现细节

### 8.1 数据结构

```cpp
struct USPPResponse {
    // Q 矩阵导数
    std::complex<double>* dQ;

    // 增广电荷响应
    std::complex<double>* drho_aug;
    
    // becsum 响应
    double*** dbecsum;  // [nspin][nhm][nhm]
    
    void compute_dQ(int iat, int ipol);
    void compute_drho_aug();
    void contribute_to_dynmat(DynamicalMatrix& D);
};
```

### 8.2 关键函数

```cpp
// 计算 Q 矩阵导数
void compute_dQ(
    const int iat, const int ipol, const int ih, const int jh,
    const double q, const double* g, const double* qnorm,
    std::complex<double>* dQ)
{
    // dQ/d u = i q_alpha Q
    for (int ig = 0; ig < npw; ig++) {
        dQ[ig] = Complex(0, g[ig][ipol] * tpiba) * Q[ig];
    }
}

// 计算增广修正
void compute_aug_correction(
    const double* dbecsum,
    const double* qfunc,  // Q 函数
    const double* r,      // 径向网格
    double* drho_aug)
{
    // 增广电荷响应
    for (int ir = 0; ir < msh; ir++) {
        drho_aug[ir] = 0.0;
        for (int ih = 0; ih < nh; ih++) {
            for (int jh = 0; jh < nh; jh++) {
                drho_aug[ir] += dbecsum[ih][jh] * qfunc[ih][jh][ir];
            }
        }
    }
}
```

---

## 九、与 QE 的对比

### 9.1 QE PHonon 处理

```
phq_readin.f90    - 读取输入
phqscf.f90         - 主循环
dvqpsi_us.f90      - USPP 贡献
drhodv.f90         - 响应电荷密度
dynmatrix_new.f90  - 动力学矩阵（含 USPP 项）
```

### 9.2 关键差异

| 方面 | NCPP | USPP/PAW |
|------|------|----------|
| 重叠矩阵 | $S = 1$ | $S \neq 1$ |
| 归一化 | 简单 | 需要 S 矩阵 |
| 增广修正 | 无 | 有 |
| 计算复杂度 | 低 | 高 |

---

## 十、常见问题

### 10.1 截断能

**问题**：USPP 通常需要更低截断能，但响应计算可能需要更高

**解决**：测试收敛性

### 10.2 Q 矩阵计算

**问题**：Q 矩阵计算需要径向积分

**解决**：预计算表格

### 10.3 增广区域匹配

**问题**：原子球之间的匹配

**解决**：补偿电荷方法

---

## 相关文档

- [[nonlocal-response|非局域势响应处理]]
- [[dynamical-matrix|动力学矩阵计算]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Implementation*
*Importance: ⭐⭐⭐⭐*