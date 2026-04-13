# 磁性体系声子计算

> 自旋-晶格耦合的 DFPT 处理

---

## 一、磁性体系特点

### 1.1 自旋自由度

**自旋配置**：
- 铁磁（FM）
- 反铁磁（AFM）
- 亚铁磁

### 1.2 自旋-晶格耦合

**物理**：原子位移影响自旋配置

**效应**：
- 自旋波与声子耦合
- 磁弹性效应
- 自旋重取向相变

---

## 二、DFPT 扩展

### 2.1 基态

磁性体系的 DFT 基态：
- 波函数 $\psi_n$
- 自旋密度 $\rho_\uparrow, \rho_\downarrow$
- 磁化强度 $m = \rho_\uparrow - \rho_\downarrow$

### 2.2 微扰类型

| 微扰 | 响应 |
|------|------|
| 原子位移 $u$ | 声子 |
| 自旋方向 $\theta$ | 自旋波 |
| 磁场 $B$ | 磁响应 |

### 2.3 耦合响应

原子位移影响自旋：
$$\frac{\partial m}{\partial u}$$

自旋方向变化影响力：
$$\frac{\partial F}{\partial \theta}$$

---

## 三、自旋微扰

### 3.1 自旋方向微扰

**定义**：自旋方向 $\theta, \phi$ 的变化

$$\frac{\partial V}{\partial \theta_\kappa}$$

### 3.2 自旋响应波函数

$$\left[ H - \epsilon_n \right] \left| \frac{\partial \psi_n}{\partial \theta_\kappa} \right\rangle = -\frac{\partial V}{\partial \theta_\kappa} \left| \psi_n \right\rangle$$

### 3.3 自旋响应密度

$$\frac{\partial \rho_\uparrow}{\partial \theta} = \sum_n^{occ,\uparrow} \left[ \psi_n^* \frac{\partial \psi_n}{\partial \theta} + c.c. \right]$$

---

## 四、动力学矩阵修正

### 4.1 标准公式

$$D_{\alpha\beta}^{\kappa\kappa'} = \frac{1}{\sqrt{M_\kappa M_{\kappa'}}} \frac{\partial^2 E}{\partial u_\alpha^\kappa \partial u_\beta^{\kappa'}}$$

### 4.2 磁性修正

考虑自旋弛豫：
$$D^{mag} = D^{fixed} + D^{relax}$$

**固定自旋**：自旋方向不变
**弛豫自旋**：自旋方向随位移调整

### 4.3 弛豫修正

$$D^{relax} = \sum_\kappa \frac{\partial F}{\partial \theta_\kappa} \frac{\partial \theta_\kappa}{\partial u}$$

---

## 五、自旋-声子耦合矩阵

### 5.1 定义

$$\Lambda_{\alpha\theta}^\kappa = \frac{\partial F_\alpha^\kappa}{\partial \theta_\kappa}$$

描述自旋方向对力的影响。

### 5.2 计算

**DFPT**：
$$\Lambda = \int \frac{\partial \rho}{\partial \theta} \frac{\partial V}{\partial u} d\mathbf{r}$$

### 5.3 物理

**磁弹性耦合**：自旋变化 → 应力变化

---

## 六、自旋波与声子混合

### 6.1 联合动力学矩阵

$$\begin{pmatrix} D & \Lambda \\ \Lambda^T & M \end{pmatrix} \begin{pmatrix} u \\ \theta \end{pmatrix} = \begin{pmatrix} F \\ H \end{pmatrix}$$

其中 $M$ 是自旋波动力学矩阵。

### 6.2 混合模式

**本征方程**：
$$\begin{pmatrix} D & \Lambda \\ \Lambda^T & M \end{pmatrix} \begin{pmatrix} e_u \\ e_\theta \end{pmatrix} = \omega^2 \begin{pmatrix} e_u \\ e_\theta \end{pmatrix}$$

### 6.3 模式类型

| 模式 | 特征 |
|------|------|
| 声子 | 主要位移，少量自旋 |
| 自旋波 | 主要自旋，少量位移 |
| 混合 | 位移和自旋都显著 |

---

## 七、计算流程

### 7.1 固定自旋计算

```
1. 确定自旋配置
2. 计算基态 SCF（约束自旋）
3. 计算声子（固定自旋）
4. 得到 D^fixed
```

### 7.2 自旋弛豫计算

```
5. 计算自旋响应 Λ
6. 计算自旋动力学矩阵 M
7. 组装联合矩阵
8. 对角化得到混合模式
```

### 7.3 完整流程

```python
def compute_magnetic_phonon(structure, spin_config):
    """磁性体系声子计算"""
    
    # 1. 基态（约束自旋）
    ground_state = compute_ground_state(structure, spin_config)
    
    # 2. 固定自旋动力学矩阵
    D_fixed = compute_dynamical_matrix(ground_state)
    
    # 3. 自旋-声子耦合矩阵
    Lambda = compute_spin_phonon_coupling(ground_state)
    
    # 4. 自旋动力学矩阵（可选）
    M_spin = compute_spin_wave_matrix(ground_state)
    
    # 5. 组装联合矩阵
    D_total = assemble_coupled_matrix(D_fixed, Lambda, M_spin)
    
    # 6. 对角化
    frequencies, eigenvectors = diagonalize(D_total)
    
    return frequencies, eigenvectors
```

---

## 八、实现细节

### 8.1 数据结构

```cpp
struct MagneticDFPT {
    // 自旋配置
    double* theta;  // 自旋方向
    double* phi;
    
    // 动力学矩阵
    std::complex<double>** D_fixed;
    std::complex<double>** Lambda;
    std::complex<double>** M_spin;
    
    void compute_spin_response();
    void compute_coupling_matrix();
    void assemble_total_matrix();
};
```

### 8.2 自旋微扰势

```cpp
void compute_spin_perturbation_potential(
    const double theta, const double phi,
    const int iat,
    std::complex<double>* dV_theta,
    std::complex<double>* dV_phi)
{
    // 自旋方向变化导致的势变化
    // 需要考虑自旋极化势
    // ...
}
```

---

## 九、特殊体系

### 9.1 反铁磁

**特点**：多个自旋子晶格

**处理**：
- 定义子晶格
- 计算子晶格间耦合

### 9.2 铁磁

**特点**：全局自旋方向

**处理**：
- 全局自旋方向可旋转
- 计算全局 vs 局部响应

### 9.3 自旋重取向

**现象**：温度/压力下自旋方向改变

**计算**：
- 多个自旋配置
- 自由能比较
- 过渡态声子

---

## 十、常见问题

### 10.1 自旋约束

**问题**：基态计算需要约束自旋

**解决**：使用 constrained DFT

### 10.2 自旋翻转

**问题**：位移可能导致自旋翻转

**处理**：
- 检查稳定性
- 考虑多个自旋态

### 10.3 收敛性

**问题**：磁性体系收敛较难

**解决**：
- 增加迭代次数
- 调整混合参数

---

## 相关文档

- [[metallic-systems|金属体系DFPT]]
- [[dynamical-matrix|动力学矩阵计算]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: DFPT Special Systems*
*Importance: ⭐⭐*