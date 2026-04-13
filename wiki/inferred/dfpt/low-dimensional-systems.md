# 低维体系声子计算

> 表面、薄膜、纳米线的 DFPT 处理

---

## 一、低维体系特点

### 1.1 体系类型

| 类型 | 几何 | 典型尺寸 |
|------|------|---------|
| 表面 | 2D + 真空 | 单层原子 |
| 薄膜 | 2D + 真空 | 几层原子 |
| 纳米线 | 1D + 真空 | 线状 |
| 簇 | 0D + 真空 | 分子 |

### 1.2 特殊声子模式

| 模式 | 特征 |
|------|------|
| 表面波 | Rayleigh波，局域在表面 |
| 薄膜振动 | 薄膜整体振动 |
| 纳米线振动 | 扭曲、拉伸、弯曲 |

---

## 二、周期性处理

### 2.1 超胞方法

**表面**：
- 添加真空层
- 周期性边界条件
- 原子层 + 真空

**超胞设计**：
```
原子层
原子层
原子层
真空层（10-20 Å）
真空层
真空层
```

### 2.2 真空层大小

**足够大**：避免层间相互作用

**推荐**：真空层 ≥ 10 Å

### 2.3 q 点采样

| 方向 | 采样 |
|------|------|
| 面内（表面）| 密集 |
| 面外（真空）| 仅 Γ 点 |

---

## 三、表面声子

### 3.1 表面波定义

**Rayleigh波**：表面局域的声学波

**特征**：
- 振幅随深度衰减
- 频率低于体声子
- 耦合纵向和横向运动

### 3.2 计算方法

**方法一**：超胞 + 标准 DFPT

**方法二**：格林函数方法（更精确）

### 3.3 表面识别

```python
def identify_surface_modes(eigenvectors, surface_atoms):
    """识别表面模式"""
    surface_modes = []
    
    for imode, evec in enumerate(eigenvectors):
        # 计算表面原子权重
        weight = 0.0
        for iat in surface_atoms:
            for ipol in range(3):
                weight += abs(evec[iat*3+ipol])**2
        
        if weight > threshold:
            surface_modes.append(imode)
    
    return surface_modes
```

---

## 四、薄膜振动

### 4.1 Lamb 波

**定义**：薄膜中的弹性波

**模式**：
- 对称模式（S）
- 反对称模式（A）

### 4.2 薄膜厚度效应

**厚度 → 频率关系**：
- 厚薄膜：接近体声子
- 薄薄膜： Lamb 波特征明显

### 4.3 计算

```python
def compute_thin_film_phonon(thickness, n_layers):
    """薄膜声子计算"""
    # 构建超胞
    structure = build_film_supercell(thickness, n_layers)
    
    # 真空层
    add_vacuum(structure, vacuum_size=15.0)
    
    # 计算声子
    phonon = compute_phonon(structure)
    
    # 识别薄膜模式
    film_modes = identify_film_modes(phonon, n_layers)
    
    return film_modes
```

---

## 五、纳米线声子

### 5.1 纳米线几何

**构建**：
- 沿线方向周期性
- 其他方向真空

### 5.2 振动模式

| 模式类型 | 描述 |
|---------|------|
| 扭曲 | 绕轴旋转 |
| 拉伸 | 沿轴伸缩 |
| 弯曲 | 垂直于轴弯曲 |
| 表面 | 表面局域振动 |

### 5.3 计算

```python
def compute_nanowire_phonon(direction, length):
    """纳米线声子计算"""
    # 构建纳米线超胞
    nanowire = build_nanowire_supercell(direction, length)
    
    # 添加真空（垂直方向）
    add_vacuum(nanowire, directions=['x', 'y'], size=20.0)
    
    # q点（仅沿线方向）
    q_points = generate_q_line(direction)
    
    # 计算
    phonon = compute_phonon(nanowire, q_points)
    
    return phonon
```

---

## 六、真空层声子

### 6.1 问题

**现象**：真空层出现虚假声子

**原因**：数值噪声、边界反射

### 6.2 处理方法

**方法一**：排除真空模式

```python
def exclude_vacuum_modes(phonon, vacuum_region):
    """排除真空区域模式"""
    valid_modes = []
    
    for imode, evec in enumerate(phonon.eigenvectors):
        # 计算真空区域权重
        vacuum_weight = 0.0
        for iat in vacuum_region:
            for ipol in range(3):
                vacuum_weight += abs(evec[iat*3+ipol])**2
        
        # 排除真空主导模式
        if vacuum_weight < 0.5:
            valid_modes.append(imode)
    
    return valid_modes
```

**方法二**：调整收敛参数

**方法三**：增加真空层大小

---

## 七、边界效应

### 7.1 表面重构

**现象**：表面原子位置调整

**处理**：
- 先弛豫表面
- 再计算声子

### 7.2 表面吸附

**吸附原子**：改变表面声子

**处理**：
- 包含吸附原子
- 计算吸附态声子

### 7.3 表面应力

**表面应力**：影响声子频率

$$\Delta \omega \propto \sigma_{surface}$$

---

## 八、收敛性考虑

### 8.1 真空层收敛

```python
def test_vacuum_convergence(vacuum_sizes):
    """测试真空层收敛"""
    freq_list = []
    
    for vacuum in vacuum_sizes:
        structure = add_vacuum(base, vacuum)
        phonon = compute_phonon(structure)
        freq_list.append(phonon.frequencies)
    
    # 检查收敛
    plot_convergence(vacuum_sizes, freq_list)
```

### 8.2 层数收敛

```python
def test_layer_convergence(n_layers_list):
    """测试层数收敛"""
    freq_list = []
    
    for n in n_layers_list:
        film = build_film(n)
        phonon = compute_phonon(film)
        freq_list.append(phonon.frequencies)
    
    plot_convergence(n_layers_list, freq_list)
```

---

## 九、特殊计算

### 9.1 表面态密度

```python
def surface_phonon_dos(surface_phonon, surface_atoms):
    """表面态密度"""
    dos_surface = np.zeros(len(omega_grid))
    
    for iq, (freq, evec) in enumerate(surface_phonon):
        for imode, f in enumerate(freq):
            # 表面原子权重
            weight = 0.0
            for iat in surface_atoms:
                for ipol in range(3):
                    weight += abs(evec[imode, iat*3+ipol])**2
            
            gaussian = np.exp(-(omega_grid - f)**2 / (2*sigma**2))
            dos_surface += gaussian * weight
    
    return dos_surface
```

### 9.2 热导率计算

**低维热导**：与维度相关

$$\kappa \propto L^d$$

$d$：维度

---

## 十、工具集成

### 10.1 Phonopy 处理低维

```python
# 表面超胞
phonon = Phonopy(surface_supercell, supercell_matrix)
phonon.run_displacement()
phonon.produce_force_constants()

# 计算声子
phonon.run_mesh([20, 20, 1])  # 面内密集
phonon.run_total_dos()
```

### 10.2 ShengBTE 低维

```python
# 纳米线热导
controller = Controller(
    material='nanowire',
    lmin=1e-6,  # 纳米线长度
    lmax=1e-2)
```

---

## 相关文档

- [[phonon-dispersion|声子色散]]
- [[phonon-dos|声子态密度]]

---

## 来源

> **置信度**: INFERRED (0.8)
> **分类**: 理论推导

---


*Created: 2026-04-08*
*Category: DFPT Special Systems*
*Importance: ⭐⭐*