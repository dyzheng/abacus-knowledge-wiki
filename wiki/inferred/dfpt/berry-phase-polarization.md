# Berry Phase 极化计算

> 现代极化理论中的 Berry Phase 方法

---

## 一、极化问题

### 1.1 经典极化的困难

**问题**：极化 $P$ 定义为偶极矩密度

$$P = \frac{1}{\Omega} \int \rho(\mathbf{r}) \mathbf{r} d\mathbf{r}$$

**困难**：
- 周期性体系中 $\mathbf{r}$ 无界
- 积分依赖于边界选择
- 极化变化有意义，但绝对值模糊

### 1.2 现代极化理论

**核心思想**：极化是几何相位（Berry Phase）

**关键论文**：
- Resta (1998): "Macroscopic polarization in crystalline dielectrics"
- Vanderbilt (1993): "Berry-phase theory of polarization"

---

## 二、Berry Phase 定义

### 2.1 Berry 相位

**定义**：在参数空间循环路径上的相位累积

$$\gamma = \oint \mathbf{A}(\lambda) \cdot d\lambda$$

其中 Berry 连接：
$$\mathbf{A}_n(\mathbf{k}) = i \langle u_n(\mathbf{k}) | \nabla_\mathbf{k} | u_n(\mathbf{k}) \rangle$$

### 2.2 极化公式

**电子极化**：
$$\mathbf{P}_{el} = -\frac{e}{\Omega} \sum_n^{occ} \int_{BZ} \mathbf{A}_n(\mathbf{k}) d\mathbf{k}$$

**等价形式**：
$$\mathbf{P}_{el} = -\frac{e}{2\pi} \sum_n^{occ} \int_{BZ} \mathbf{A}_n(\mathbf{k}) d\mathbf{k}$$

---

## 三、离散公式

### 3.1 k 点采样

**问题**：Berry 连接积分需要连续 k 点

**解决**：离散化

$$\mathbf{A}_n(\mathbf{k}) \approx \frac{i}{\Delta k} \ln \langle u_n(\mathbf{k}) | u_n(\mathbf{k}+\Delta \mathbf{k}) \rangle$$

### 3.2 King-Smith-Vanderbilt 公式

$$P_\alpha = \frac{e}{2\pi} \frac{1}{N_k} \sum_n^{occ} \sum_{\mathbf{k}} \text{Im} \ln \prod_{j=0}^{N-1} \langle u_n(\mathbf{k}_j) | u_n(\mathbf{k}_{j+1}) \rangle$$

其中 $\mathbf{k}_j$ 是沿 $\alpha$ 方向的 k 点链。

### 3.3 相位处理

**问题**：复数相位多值

**解决**：连续相位追踪

$$\phi_{j+1} = \phi_j + \text{Im} \ln \langle u_j | u_{j+1} \rangle$$

---

## 四、Wilson 环路

### 4.1 定义

沿 k 点链的乘积：
$$W_n = \prod_{j=0}^{N-1} \langle u_n(\mathbf{k}_j) | u_n(\mathbf{k}_{j+1}) \rangle$$

### 4.2 极化

$$P_\alpha = -\frac{e}{2\pi} \sum_n^{occ} \text{Im} \ln W_n$$

### 4.3 实现

```python
def compute_polarization_berry_phase(u_k, k_path, axis):
    """Berry Phase 极化计算"""
    nk = len(k_path)
    nbands = u_k.shape[1]
    
    P = 0.0
    
    for n in range(nbands):
        # Wilson 环路
        phase = 0.0
        for j in range(nk - 1):
            overlap = np.vdot(u_k[j, n], u_k[j+1, n])
            phase += np.imag(np.log(overlap))
        
        # 最后一个点连回起点
        overlap = np.vdot(u_k[nk-1, n], u_k[0, n])
        phase += np.imag(np.log(overlap))
        
        P += phase
    
    P = -e / (2 * np.pi) * P
    
    return P
```

---

## 五、自发极化

### 5.1 铁电材料

**特点**：自发极化，两个极化态

**Berry Phase 计算**：
1. 计算极化态 A 的 Berry Phase：$P_A$
2. 计算极化态 B 的 Berry Phase：$P_B$
3. 自发极化：$P_s = P_A - P_B$

### 5.2 极化量子

**周期性**：Berry Phase 极化周期性

$$P \rightarrow P + \frac{eR}{\Omega}$$

其中 $R$ 是晶格常数。

**极化量子**：
$$P_0 = \frac{eR}{\Omega}$$

### 5.3 多值性处理

**问题**：极化有多个可能的值

**解决**：
1. 选择参考态
2. 计算极化差
3. 极化差是唯一确定的

---

## 六、Born 有效电荷与 Berry Phase

### 6.1 关系

Born 有效电荷描述极化对原子位移的响应：

$$Z^* = \frac{\partial P}{\partial u}$$

### 6.2 Berry Phase 方法

$$Z^* = \frac{P(u+\delta) - P(u-\delta)}{2\delta}$$

### 6.3 实现

```python
def compute_Z_star_berry_phase(u_k_plus, u_k_minus, delta):
    """通过 Berry Phase 计算 Z*"""
    P_plus = compute_polarization_berry_phase(u_k_plus)
    P_minus = compute_polarization_berry_phase(u_k_minus)
    
    Z_star = (P_plus - P_minus) / (2 * delta)
    
    return Z_star
```

---

## 七、DFPT vs Berry Phase

### 7.1 对比

| 方法 | 优点 | 缺点 |
|------|------|------|
| DFPT | 解析，高效 | 需要实现响应方程 |
| Berry Phase | 直接，简单 | 需要有限差分 |
| 有限差分 | 简单 | 计算量大 |

### 7.2 选择

**DFPT**：适合常规计算
**Berry Phase**：适合验证、特殊体系

---

## 八、数值细节

### 8.1 k 点采样

**足够密集**：$\Delta k \ll 1/R$

**推荐**：沿极化方向至少 10-20 个 k 点

### 8.2 能带跟踪

**问题**：能带排序可能变化

**解决**：
1. 最大重叠追踪
2. 能量排序验证

### 8.3 收敛测试

```python
def test_k_convergence(nk_list):
    """测试 k 点收敛"""
    P_list = []
    
    for nk in nk_list:
        k_path = generate_k_path(nk)
        u_k = compute_cell_periodic_wavefunctions(k_path)
        P = compute_polarization_berry_phase(u_k)
        P_list.append(P)
    
    # 检查收敛
    for i in range(len(nk_list)-1):
        diff = abs(P_list[i+1] - P_list[i])
        print(f"nk={nk_list[i]} to {nk_list[i+1]}: diff={diff}")
```

---

## 九、对称性

### 9.1 对称性约束

极化受晶体对称性约束：
$$P = \hat{R} \cdot P$$

### 9.2 铁电判据

**必要条件**：晶体必须非中心对称

**判据**：
- 存在自发极化
- 极化可翻转
- 极化态能量不同

---

## 十、实现框架

### 10.1 数据结构

```cpp
struct BerryPhasePolarization {
    int nk_path;       // k 点链长度
    int nbands;        // 占据能带数
    int axis;          // 极化方向
    
    std::complex<double>* u_k;  // 周期部分波函数
    
    void compute_wilson_loop();
    double get_polarization();
    void test_convergence();
};
```

### 10.2 关键函数

```cpp
double compute_berry_phase_polarization(
    const std::complex<double>* u_k,
    const int nk, const int nbands, const int axis)
{
    double phase_total = 0.0;
    
    for (int n = 0; n < nbands; n++) {
        double phase_band = 0.0;
        
        for (int j = 0; j < nk; j++) {
            int j_next = (j + 1) % nk;
            
            // 重叠积分
            std::complex<double> overlap = 0.0;
            for (int ig = 0; ig < npw; ig++) {
                overlap += conj(u_k[j*nbands*npw + n*npw + ig]) 
                         * u_k[j_next*nbands*npw + n*npw + ig];
            }
            
            // 相位累积
            double phase = std::arg(overlap);
            phase_band += phase;
        }
        
        phase_total += phase_band;
    }
    
    // 极化
    double P = -e / (2 * M_PI) * phase_total;
    
    return P;
}
```

---

## 相关文档

- [[born-charge-dielectric|Born有效电荷与介电张量]]
- [[piezoelectric-tensor|压电张量计算]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: Polarization Theory*
*Importance: ⭐⭐⭐*