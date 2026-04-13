# 非局域势响应处理

> DFPT 中非局域赝势的线性响应

---

## 一、非局域势回顾

### 1.1 非局域赝势形式

$$V_{NL} = \sum_I \sum_{lm,l'm'} |\beta_I^{lm}\rangle D_I^{lm,l'm'} \langle \beta_I^{l'm'}|$$

其中：
- $\beta_I^{lm}$：投影函数
- $D_I^{lm,l'm'}$：D 矩阵（非局域势强度）

### 1.2 对哈密顿量的贡献

$$\langle \psi_n | V_{NL} | \psi_n \rangle = \sum_I \sum_{lm,l'm'} \langle \psi_n | \beta_I^{lm} \rangle D_I^{lm,l'm'} \langle \beta_I^{l'm'} | \psi_n \rangle$$

---

## 二、非局域势的线性响应

### 2.1 一阶导数

对原子位移 $u_\alpha^\kappa$ 求导：

$$\frac{\partial V_{NL}}{\partial u_\alpha^\kappa} = \sum_{lm,l'm'} \left[ \frac{\partial |\beta_\kappa^{lm}\rangle}{\partial u_\alpha^\kappa} D_\kappa^{lm,l'm'} \langle \beta_\kappa^{l'm'}| + |\beta_\kappa^{lm}\rangle \frac{\partial D_\kappa^{lm,l'm'}}{\partial u_\alpha^\kappa} \langle \beta_\kappa^{l'm'}| + |\beta_\kappa^{lm}\rangle D_\kappa^{lm,l'm'} \frac{\partial \langle \beta_\kappa^{l'm'}|}{\partial u_\alpha^\kappa} \right]$$

### 2.2 三项贡献

| 项 | 来源 | 公式 |
|----|------|------|
| 投影函数导数（左） | $\frac{\partial |\beta\rangle}{\partial u}$ | 位置导数 |
| D 矩阵导数 | $\frac{\partial D}{\partial u}$ | 结构因子导数 |
| 投影函数导数（右） | $\frac{\partial \langle\beta|}{\partial u}$ | 位置导数 |

---

## 三、投影函数导数

### 3.1 平面波表示

$$\beta_{lm}^\kappa(\mathbf{G}+\mathbf{q}) = \beta_{lm}^\kappa(|\mathbf{G}+\mathbf{q}|) Y_{lm}(\widehat{\mathbf{G}+\mathbf{q}}) e^{i(\mathbf{G}+\mathbf{q})\cdot\mathbf{R}_\kappa}$$

### 3.2 对原子位置的导数

$$\frac{\partial \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})}{\partial R_\alpha^\kappa} = i(G_\alpha + q_\alpha) \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})$$

### 3.3 对原子位移的导数

$$\frac{\partial \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})}{\partial u_\alpha^\kappa} = -i(G_\alpha + q_\alpha) \beta_{lm}^\kappa(\mathbf{G}+\mathbf{q})$$

---

## 四、D 矩阵导数

### 4.1 D 矩阵依赖

D 矩阵依赖于：
- 结构因子
- Q 矩阵（USPP）

### 4.2 结构因子导数

$$\frac{\partial S_\kappa(\mathbf{G}+\mathbf{q})}{\partial u_\alpha^\kappa} = -i(G_\alpha + q_\alpha) S_\kappa(\mathbf{G}+\mathbf{q})$$

### 4.3 D 矩阵导数公式

对于模守恒赝势：
$$\frac{\partial D_\kappa^{lm,l'm'}}{\partial u_\alpha^\kappa} = 0$$

D 矩阵由原子类型决定，与原子位置无关。

---

## 五、响应计算

### 5.1 响应投影系数

定义：
$$\Delta becp_{lm}^\kappa = \langle \Delta \psi | \beta_\kappa^{lm} \rangle + \langle \psi | \Delta \beta_\kappa^{lm} \rangle$$

### 5.2 第一项

从 Sternheimer 方程得到 $\Delta \psi$，然后：
$$\langle \Delta \psi_n | \beta_\kappa^{lm} \rangle = \sum_{\mathbf{G}} \Delta c_n^*(\mathbf{G}) \beta_\kappa^{lm}(\mathbf{G})$$

### 5.3 第二项

利用投影函数导数：
$$\langle \psi_n | \Delta \beta_\kappa^{lm} \rangle = \sum_{\mathbf{G}} c_n^*(\mathbf{G}) \frac{\partial \beta_\kappa^{lm}(\mathbf{G})}{\partial u_\alpha^\kappa}$$

---

## 六、对动力学矩阵的贡献

### 6.1 电子部分

$$D_{\alpha\beta}^{\kappa\kappa',elec,NL} = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \sum_{lm,l'm'} \left[ \Delta becp_{lm}^{\kappa,\alpha} D_\kappa^{lm,l'm'} becp_{l'm'}^{\kappa',\beta} + becp_{lm}^{\kappa,\alpha} D_\kappa^{lm,l'm'} \Delta becp_{l'm'}^{\kappa',\beta} \right]$$

### 6.2 裸微扰项

$$D_{\alpha\beta}^{\kappa\kappa',bare} = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \sum_{n\mathbf{k}} f_{n\mathbf{k}} \sum_{lm,l'm'} becp_{lm}^{\kappa} \frac{\partial^2 D_\kappa^{lm,l'm'}}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}} becp_{l'm'}^{\kappa'}$$

---

## 七、USPP 特殊处理

### 7.1 USPP 非局域势

$$V_{NL}^{US} = \sum_I \sum_{lm,l'm'} |\beta_I^{lm}\rangle D_I^{lm,l'm'} \langle \beta_I^{l'm'}| + \sum_I \sum_{lm,l'm'} |\beta_I^{lm}\rangle Q_I^{lm,l'm'} \langle \beta_I^{l'm'}|$$

### 7.2 Q 矩阵导数

对于 USPP，需要计算 Q 矩阵的导数：

$$\frac{\partial Q_\kappa^{lm,l'm'}(\mathbf{q})}{\partial u_\alpha^\kappa}$$

### 7.3 额外项

USPP 的动力学矩阵有额外贡献：

$$D^{US} = D^{norm} + D^{Q}$$

其中 $D^{Q}$ 来自 Q 矩阵的响应。

---

## 八、PAW 方法

### 8.1 PAW 与 USPP 的关系

PAW 是 USPP 的全电子对应物，处理方式类似。

### 8.2 额外考虑

PAW 需要考虑：
- 原子球内的响应
- 投影算符的导数
- 补偿电荷的响应

---

## 九、实现细节

### 9.1 数据结构

```cpp
struct NonlocalResponse {
    std::complex<double>* dbecp;    // ∂becp/∂u
    std::complex<double>* dbeta;    // ∂β/∂u
    std::complex<double>* dD;       // ∂D/∂u
    
    void compute_dbeta(int ik, int iat, int ipol);
    void compute_dbecp(int ik, int iat, int ipol);
    void contribute_to_dynmat(DynamicalMatrix& D);
};
```

### 9.2 计算流程

```cpp
void compute_nl_response(
    const int ik, const int iat, const int ipol,
    const std::complex<double>* psi,
    const std::complex<double>* dpsi,
    std::complex<double>* dbecp)
{
    // 1. 计算 <Δψ|β>
    for (int ih = 0; ih < nh[iat]; ih++) {
        dbecp[ih] = 0.0;
        for (int ig = 0; ig < npw; ig++) {
            dbecp[ih] += conj(dpsi[ig]) * beta[ih][ig];
        }
    }
    
    // 2. 计算 <ψ|∂β/∂u>
    for (int ih = 0; ih < nh[iat]; ih++) {
        std::complex<double> tmp = 0.0;
        for (int ig = 0; ig < npw; ig++) {
            tmp += conj(psi[ig]) * dbeta[ih][ig][ipol];
        }
        dbecp[ih] += tmp;
    }
}
```

---

## 十、常见问题

### 10.1 截断能选择

**问题**：投影函数需要足够的截断能

**解决**：通常与波函数截断相同

### 10.2 导数精度

**问题**：数值导数误差

**解决**：使用解析导数公式

### 10.3 USPP Q 矩阵

**问题**：Q 矩阵导数复杂

**解决**：参考 QE 实现

---

## 相关文档

- [[dynamical-matrix|动力学矩阵计算]]
- [[response-charge-density|响应电荷密度计算]]
- [[uspp-paw-dfpt|USPP/PAW DFPT 处理]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Implementation*
*Importance: ⭐⭐⭐⭐*