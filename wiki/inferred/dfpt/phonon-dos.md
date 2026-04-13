# 声子态密度计算

> 声子态密度和热力学性质的计算方法

---

## 一、声子态密度定义

### 1.1 定义

$$g(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \delta(\omega - \omega_{\nu}(\mathbf{q}))$$

### 1.2 物理意义

- 描述声子在频率空间的分布
- 决定热容、自由能等热力学性质

### 1.3 归一化

$$\int_0^\infty g(\omega) d\omega = 3N_{atoms}$$

---

## 二、计算方法

### 2.1 直接计数法

**适用**：粗网格

```python
def phonon_dos_direct(frequencies, bins):
    """直接计数法"""
    dos = np.zeros(len(bins))
    
    for freq in frequencies.flatten():
        # 找到对应区间
        idx = np.argmin(np.abs(bins - freq))
        dos[idx] += 1
    
    # 归一化
    dos = dos / (len(frequencies) * np.diff(bins)[0])
    
    return dos
```

### 2.2 高斯展宽法

**公式**：
$$g(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \frac{1}{\sqrt{2\pi}\sigma} \exp\left(-\frac{(\omega - \omega_{\nu}(\mathbf{q}))^2}{2\sigma^2}\right)$$

**优点**：光滑的态密度曲线

```python
def phonon_dos_gaussian(frequencies, omega_grid, sigma=1.0):
    """高斯展宽法"""
    dos = np.zeros_like(omega_grid)
    
    for freq in frequencies.flatten():
        gaussian = np.exp(-(omega_grid - freq)**2 / (2*sigma**2))
        gaussian = gaussian / (np.sqrt(2*np.pi) * sigma)
        dos += gaussian
    
    dos = dos / len(frequencies.flatten())
    
    return dos
```

### 2.3 四面体方法

**原理**：在四面体内线性插值

**优点**：精确积分，无展宽参数

```python
def phonon_dos_tetrahedron(frequencies, q_weights, tetrahedra):
    """四面体方法"""
    dos = np.zeros(len(omega_grid))
    
    for tetra in tetrahedra:
        # 四面体内四个q点的频率
        freq_tetra = frequencies[tetra]
        
        # 线性插值贡献
        dos += tetrahedron_contribution(omega_grid, freq_tetra, q_weights[tetra])
    
    return dos
```

---

## 三、分模式态密度

### 3.1 原子投影态密度

$$g_\kappa(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \delta(\omega - \omega_{\nu}(\mathbf{q})) |e_\nu(\kappa,\mathbf{q})|^2$$

### 3.2 方向投影态密度

$$g_{\kappa,\alpha}(\omega) = \frac{1}{N_q} \sum_{\mathbf{q},\nu} \delta(\omega - \omega_{\nu}(\mathbf{q})) |e_\nu(\kappa,\alpha,\mathbf{q})|^2$$

### 3.3 实现

```python
def projected_phonon_dos(frequencies, eigenvectors, omega_grid, sigma=1.0):
    """投影态密度"""
    nat = len(eigenvectors[0]) // 3
    pdos = np.zeros((nat, 3, len(omega_grid)))
    
    for iq, (freq, evec) in enumerate(zip(frequencies, eigenvectors)):
        for imode, f in enumerate(freq):
            gaussian = np.exp(-(omega_grid - f)**2 / (2*sigma**2))
            gaussian = gaussian / (np.sqrt(2*np.pi) * sigma)
            
            for iat in range(nat):
                for ipol in range(3):
                    weight = np.abs(evec[iat*3+ipol, imode])**2
                    pdos[iat, ipol] += gaussian * weight
    
    pdos = pdos / len(frequencies)
    
    return pdos
```

---

## 四、热力学性质

### 4.1 振动自由能

$$F_{vib}(T) = k_B T \sum_{\mathbf{q},\nu} \ln\left[2\sinh\left(\frac{\hbar\omega_{\nu}(\mathbf{q})}{2k_B T}\right)\right]$$

### 4.2 振动熵

$$S_{vib}(T) = -\left(\frac{\partial F_{vib}}{\partial T}\right)_V$$

**展开**：
$$S_{vib} = k_B \sum_{\mathbf{q},\nu} \left[ \frac{\hbar\omega_\nu}{2k_B T} \coth\left(\frac{\hbar\omega_\nu}{2k_B T}\right) - \ln\left(2\sinh\left(\frac{\hbar\omega_\nu}{2k_B T}\right)\right) \right]$$

### 4.3 振动内能

$$E_{vib}(T) = \sum_{\mathbf{q},\nu} \frac{\hbar\omega_\nu}{2} \coth\left(\frac{\hbar\omega_\nu}{2k_B T}\right)$$

### 4.4 振动热容

$$C_V(T) = k_B \sum_{\mathbf{q},\nu} \left(\frac{\hbar\omega_\nu}{k_B T}\right)^2 \frac{e^{\hbar\omega_\nu/k_B T}}{(e^{\hbar\omega_\nu/k_B T} - 1)^2}$$

---

## 五、态密度积分形式

### 5.1 自由能

$$F_{vib} = k_B T \int_0^\infty g(\omega) \ln\left[2\sinh\left(\frac{\hbar\omega}{2k_B T}\right)\right] d\omega$$

### 5.2 熵

$$S_{vib} = k_B \int_0^\infty g(\omega) \left[ \frac{\hbar\omega}{2k_B T} \coth\left(\frac{\hbar\omega}{2k_B T}\right) - \ln\left(2\sinh\left(\frac{\hbar\omega}{2k_B T}\right)) \right] d\omega$$

### 5.3 热容

$$C_V = k_B \int_0^\infty g(\omega) \left(\frac{\hbar\omega}{k_B T}\right)^2 \frac{e^{\hbar\omega/k_B T}}{(e^{\hbar\omega/k_B T} - 1)^2} d\omega$$

---

## 六、实现代码

### 6.1 热力学性质计算

```python
def compute_thermodynamics(frequencies, T_range):
    """计算热力学性质"""
    kB = 8.617e-5  # eV/K
    hbar = 6.582e-16  # eV·s
    
    F_vib = []
    S_vib = []
    C_vib = []
    E_vib = []
    
    for T in T_range:
        if T == 0:
            # 零温极限
            E0 = 0.5 * hbar * np.sum(frequencies)
            F_vib.append(E0)
            S_vib.append(0.0)
            C_vib.append(0.0)
            E_vib.append(E0)
        else:
            x = hbar * frequencies / (kB * T)
            
            # 自由能
            F = kB * T * np.sum(np.log(2 * np.sinh(x / 2)))
            F_vib.append(F)
            
            # 熵
            S = kB * np.sum(x/2 * np.cosh(x/2)/np.sinh(x/2) - np.log(2*np.sinh(x/2)))
            S_vib.append(S)
            
            # 内能
            E = hbar/2 * np.sum(frequencies * np.cosh(x/2)/np.sinh(x/2))
            E_vib.append(E)
            
            # 热容
            C = kB * np.sum(x**2 * np.exp(x) / (np.exp(x) - 1)**2)
            C_vib.append(C)
    
    return F_vib, S_vib, C_vib, E_vib
```

### 6.2 态密度积分

```python
def compute_thermo_from_dos(dos, omega_grid, T_range):
    """从态密度计算热力学性质"""
    kB = 8.617e-5  # eV/K
    hbar = 6.582e-16  # eV·s
    
    domega = omega_grid[1] - omega_grid[0]
    
    F_vib = []
    S_vib = []
    C_vib = []
    
    for T in T_range:
        if T > 0:
            x = hbar * omega_grid / (kB * T)
            
            F = kB * T * np.sum(dos * np.log(2*np.sinh(x/2)) * domega)
            S = kB * np.sum(dos * (x/2*np.cosh(x/2)/np.sinh(x/2) - np.log(2*np.sinh(x/2))) * domega)
            C = kB * np.sum(dos * x**2 * np.exp(x)/(np.exp(x)-1)**2 * domega)
        else:
            F = 0.5 * hbar * np.sum(dos * omega_grid * domega)
            S = 0.0
            C = 0.0
        
        F_vib.append(F)
        S_vib.append(S)
        C_vib.append(C)
    
    return F_vib, S_vib, C_vib
```

---

## 七、收敛性

### 7.1 q 点收敛

**测试**：增加 q 点网格密度

```python
def test_q_convergence(q_grids):
    """测试 q 点收敛"""
    dos_list = []
    
    for nq in q_grids:
        q_points = generate_q_grid(nq)
        frequencies = compute_phonon_grid(q_points)
        dos = phonon_dos_gaussian(frequencies, omega_grid)
        dos_list.append(dos)
    
    # 检查收敛
    for i in range(len(q_grids)-1):
        diff = np.max(np.abs(dos_list[i+1] - dos_list[i]))
        print(f"nq={q_grids[i]} to {q_grids[i+1]}: diff={diff}")
```

### 7.2 展宽参数

**太小**：噪声大
**太大**：分辨率低

**推荐**：$\sigma \approx \Delta\omega_{min}/5$

---

## 八、特殊情况

### 8.1 零频模处理

**声学模**：Γ 点三个零频模

**处理**：
1. 排除声学模（熵等性质）
2. 或给小位移避免数值问题

### 8.2 负频模

**物理**：结构不稳定

**处理**：
- 统计时不计入
- 或标记为虚频

---

## 九、输出格式

### 9.1 态密度输出

**dos.dat**：
```
# Frequency (cm^-1)    Total DOS    PDOS1    PDOS2    ...
0.0      0.00    0.00    0.00    ...
10.0     0.02    0.01    0.01    ...
...
```

### 9.2 热力学输出

**thermo.dat**：
```
# T (K)    F (eV)    S (kB)    C_v (kB)    E (eV)
0         0.123    0.00     0.00       0.123
100       0.120    0.05     0.50       0.125
...
```

---

## 十、工具集成

### 10.1 Phonopy

```python
import phonopy

# 加载力常数
phonon = phonopy.load("FORCE_CONSTANTS")

# 计算态密度
phonon.run_total_dos()
dos = phonon.get_total_dos()

# 计算热力学
phonon.run_thermal_properties(T_min=0, T_max=1000, T_step=10)
tp = phonon.get_thermal_properties()
```

### 10.2 ShengBTE

```python
# 导出为 ShengBTE 格式
def export_to_shengbte(force_constants, frequencies, eigenvectors):
    # 需要三阶力常数
    # 二阶用于态密度
    pass
```

---

## 相关文档

- [[phonon-dispersion|声子色散曲线]]
- [[phonon-theory|声子理论]]

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-08*
*Category: Phonon Calculation*
*Importance: ⭐⭐⭐⭐*