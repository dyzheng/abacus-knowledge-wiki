# module_basis/module_nao 深度解析

> 数值原子轨道模块 - LCAO 基组的数学基础

---

## 核心数学公式

### 1. 双中心积分

**定义**：

$$I(R) = \int dr\ \phi_1(r) (\hat{O}) \phi_2(r - R)$$

其中：
- $\phi_i(r) = \chi_i(|r|) Y_{l_i m_i}(\hat{r})$ 是原子轨道
- $\hat{O}$ 是算符（重叠 S 或动能 T）
- $R$ 是两个中心的距离向量

**分解公式**（源码 `two_center_integrator.cpp:55-76`）：

$$I(R) = \sum_{l=|l_1-l_2|}^{l_1+l_2} \sum_{m=-l}^{l} G_{l_1 l_2 l}^{m_1 m_2 m} \cdot \frac{S_{l}(R)}{R^l} \cdot R^l Y_{lm}(\hat{R})$$

其中：
- $G$ 是实 Gaunt 系数
- $S_l(R)/R^l$ 是径向积分（查表得到）
- $R^l Y_{lm}$ 是实球谐函数

### 2. 实 Gaunt 系数

**定义**（源码 `real_gaunt_table.h:48-58`）：

$$G(l_1,l_2,l_3,m_1,m_2,m_3) = \int Z_{l_1 m_1} Z_{l_2 m_2} Z_{l_3 m_3} d\Omega$$

其中实球谐函数 $Z$ 定义为：

$$Z_{lm} = \begin{cases}
\sqrt{2} \text{Re}[Y_l^{|m|}] & m > 0 \\
Y_l^0 & m = 0 \\
\sqrt{2} \text{Im}[Y_l^{|m|}] & m < 0
\end{cases}$$

**选择定则**：

```cpp
// l 选择定则: |l1-l2| <= l3 <= l1+l2, 且 l1+l2+l3 为偶数
bool gaunt_select_l(l1, l2, l3) {
    return (abs(l1-l2) <= l3) && (l3 <= l1+l2) && ((l1+l2+l3) % 2 == 0);
}

// m 选择定则: m1 + m2 + m3 = 0
bool gaunt_select_m(m1, m2, m3) {
    return m1 + m2 + m3 == 0;
}
```

### 3. 径向积分表

**存储内容**：

```cpp
// TwoCenterTable 存储 S_l(R) 和 dS_l/dR
// 对于每个 (itype1, l1, izeta1, itype2, l2, izeta2, l) 组合
// 存储一个长度为 nr 的数组
```

**查表插值**（`two_center_table.cpp:lookup`）：

```cpp
void lookup(..., double R, double* val, double* dval) {
    // 从预计算的表格中插值
    // 返回 S_l(R) 和 dS_l/dR
}
```

---

## 架构设计

### 核心类关系

```
TwoCenterBundle (管理所有双中心积分类)
    │
    ├── overlap_orb (TwoCenterIntegrator)     // <φ|φ> 重叠积分
    │       │
    │       ├── orb_ (RadialCollection)      // 轨道集合
    │       └── table_ (TwoCenterTable)       // 径向表
    │
    ├── kinetic_orb (TwoCenterIntegrator)    // <φ|T|φ> 动能积分
    │       └── ...
    │
    ├── overlap_orb_beta (TwoCenterIntegrator) // <φ|β> 赝势积分
    │       ├── orb_ (RadialCollection)
    │       └── beta_ (RadialCollection)
    │
    └── overlap_orb_alpha (TwoCenterIntegrator) // DeePKS
            └── ...
```

### 关键类职责

| 类 | 职责 | 关键方法 |
|---|---|---|
| **TwoCenterBundle** | 管理所有积分类 | `build_orb()`, `tabulate()` |
| **TwoCenterIntegrator** | 计算双中心积分 | `calculate()`, `snap()` |
| **TwoCenterTable** | 径向积分表格 | `build()`, `lookup()` |
| **RadialCollection** | 径向函数集合 | `build()`, 迭代器 |
| **NumericalRadial** | 单个径向函数 | `build()`, r/k 变换 |
| **RealGauntTable** | Gaunt 系数表 | `build()`, `operator()` |

---

## 数据流

### 1. 初始化流程

```cpp
// ESolver_KS_LCAO::before_scf() 中调用

TwoCenterBundle bundle;

// 1. 读取轨道文件
bundle.build_orb(ntype, orbital_fn);
    ↓
RadialCollection orb_;
orb_.build(ntype, file, 'o');  // 'o' 表示轨道文件
    ↓
为每个元素创建 RadialSet
    ↓
RadialSet 读取轨道文件，创建 NumericalRadial 对象
```

### 2. 表格生成流程

```cpp
// LCAO_domain::init_basis_lcao() 中调用

bundle.tabulate(lcao_ecut, lcao_dk, lcao_dr, lcao_rmax);
    ↓
TwoCenterIntegrator::tabulate(orb_, orb_, 'S', nr, cutoff);
    ↓
TwoCenterTable::build(bra, ket, 'S', nr, cutoff);
    ↓
for each (chi1, chi2, l):
    计算径向积分 S_l(r)
    存入表格
    ↓
RealGauntTable::instance().build(lmax);
    ↓
计算所有需要的 Gaunt 系数
```

### 3. 积分计算流程

```cpp
// EkineticNew::contributeHR() 中调用

TwoCenterIntegrator::calculate(itype1, l1, izeta1, m1,
                               itype2, l2, izeta2, m2,
                               vR, &out, &grad);
    ↓
R = |vR|, 检查是否超出截断
    ↓
计算 R^l * Y_lm(R) (球谐函数)
    ↓
for l = |l1-l2| to l1+l2 step 2:
    table_.lookup(..., l, R, &S_by_Rl, &dS_by_Rl);  // 查表
    for m = -l to l:
        G = RealGauntTable()(l1, l2, l, m1, m2, m);  // Gaunt 系数
        out += sign * G * S_by_Rl * Rl_Y[l,m];        // 累加
```

---

## 关键问题与解答

### Q1: 为什么使用 Gaunt 系数分解？

**原因**：
1. **分离变量**：将积分分解为角度部分和径向部分
2. **预计算**：Gaunt 系数只依赖角量子数，可以预计算
3. **查表加速**：径向部分预计算成表格，运行时只需插值

### Q2: lcao_ecut 如何影响计算？

**源码逻辑**（`two_center_bundle.cpp:tabulate`）：

```cpp
// 表格参数由 lcao_ecut 决定
int nr = static_cast<int>(lcao_rmax / lcao_dr) + 1;
double cutoff = lcao_rmax;

// lcao_ecut 影响 k 空间截断
// 但实际表格是在 r 空间
```

**影响**：
- `lcao_ecut` ↑ → k 空间积分精度 ↑
- `lcao_dr` ↓ → 表格密度 ↑，内存 ↑
- `lcao_rmax` ↑ → 截断距离 ↑，内存 ↑

### Q3: 内存如何估算？

```cpp
// 表格大小估算
n_entries = ntype * lmax^2 * nzeta_max^2 * lmax  // 不同 (type,l,zeta,l) 组合
n_r_points = lcao_rmax / lcao_dr
table_size = n_entries * n_r_points * sizeof(double)

// 对于 5 种元素，lmax=3，nzeta_max=3，rmax=30，dr=0.01
// n_entries ≈ 5 * 9 * 9 * 3 ≈ 1200
// n_r_points ≈ 3000
// table_size ≈ 1200 * 3000 * 8 ≈ 29 MB
```

### Q4: 如何判断积分是否需要计算？

**源码判断**（`ekinetic_new.cpp:61-68`）：

```cpp
// 距离截断条件
double distance = cal_dtau(iat1, iat2, R_index).norm() * lat0;
double cutoff = orb_cutoff[T1] + orb_cutoff[T2];

if (distance < cutoff) {
    // 需要计算这个原子对的积分
    // 调用 TwoCenterIntegrator::calculate()
}
```

**轨道截断**：

```cpp
// orb_cutoff 来自轨道文件
// 每个元素类型有一个截断半径
// 通常为 6-15 Bohr
```

---

## 调试关键节点

### 1. 轨道加载阶段

```cpp
// 检查位置: RadialCollection::build() 之后

□ ntype 正确吗？
□ 每个 RadialSet 的 lmax 合理吗？
□ orb_cutoff 正确吗？
□ 总轨道数 nchi 正确吗？
```

**诊断代码**：

```cpp
std::cout << "=== RadialCollection Status ===" << std::endl;
std::cout << "ntype: " << orb_.ntype() << std::endl;
std::cout << "lmax: " << orb_.lmax() << std::endl;
std::cout << "nchi: " << orb_.nchi() << std::endl;
for (int it = 0; it < orb_.ntype(); it++) {
    std::cout << "Type " << it << ": symbol=" << orb_.symbol(it);
    std::cout << ", lmax=" << orb_.lmax(it);
    std::cout << ", rcut=" << orb_.rcut_max(it) << std::endl;
}
```

### 2. 表格生成阶段

```cpp
// 检查位置: tabulate() 之后

□ 表格大小合理吗？
□ rmax 和 lcao_rmax 一致吗？
□ Gaunt 表 lmax 正确吗？
```

**诊断代码**：

```cpp
std::cout << "=== TwoCenterTable Status ===" << std::endl;
std::cout << "nr: " << table_.nr() << std::endl;
std::cout << "rmax: " << table_.rmax() << std::endl;
std::cout << "ntab: " << table_.ntab() << std::endl;
std::cout << "memory: " << table_.memory() / 1024.0 / 1024.0 << " MB" << std::endl;
std::cout << "Gaunt lmax: " << RealGauntTable::instance().lmax() << std::endl;
```

### 3. 积分计算阶段

```cpp
// 检查位置: calculate() 内部

□ R 是否超出 rmax？
□ Gaunt 系数非零吗？
□ 查表结果合理吗？
```

**诊断代码**：

```cpp
// 在 TwoCenterIntegrator::calculate() 中
double R = vR.norm();
if (R > table_.rmax()) {
    std::cout << "WARNING: R=" << R << " > rmax=" << table_.rmax() << std::endl;
    return;
}

// 检查 Gaunt 系数
double G = RealGauntTable::instance()(l1, l2, l, m1, m2, m);
if (abs(G) < 1e-15) {
    std::cout << "Zero Gaunt: l1=" << l1 << " l2=" << l2 << " l=" << l;
    std::cout << " m1=" << m1 << " m2=" << m2 << " m=" << m << std::endl;
}
```

### 4. 数值稳定性

```cpp
// 检查异常值

□ 积分结果有 NaN/Inf？
□ 表格值有异常？
□ R 接近 0 时是否稳定？
```

**诊断代码**：

```cpp
// 检查表格值
for (int i = 0; i < table_.ntab(); i++) {
    const double* ptr = table_.table(...);
    for (int ir = 0; ir < table_.nr(); ir++) {
        if (std::isnan(ptr[ir]) || std::isinf(ptr[ir])) {
            std::cout << "Invalid table value at ir=" << ir << std::endl;
            break;
        }
    }
}
```

---

## 与其他模块的关系

### 依赖关系

```
module_parameter
    ↓ 参数: lcao_ecut, lcao_dk, lcao_dr, lcao_rmax
module_io
    ↓ 读取轨道文件 (.orb)
module_cell
    ↓ 原子位置，用于计算 R
module_basis/module_nao
    → TwoCenterIntegrator
    → TwoCenterTable
    → RadialCollection
module_hamilt_lcao
    ← 使用 overlap_orb, kinetic_orb, overlap_orb_beta
```

### 参数影响

| 参数 | 默认值 | 影响的代码路径 |
|---|---|---|
| `lcao_ecut` | = ecutwfc | k 空间网格 |
| `lcao_dk` | 0.01 | k 空间积分精度 |
| `lcao_dr` | 0.01 | 表格密度，内存 |
| `lcao_rmax` | 30.0 | 表格截断，内存 |

### 内存影响

| 组件 | 内存估算 |
|---|---|
| `RadialCollection` | ~1-5 MB / 元素类型 |
| `TwoCenterTable` | ~10-100 MB |
| `RealGauntTable` | ~1 MB (lmax=5) |

---

## 测试文件

```
module_basis/module_nao/test/
├── test_atomic_radials.cpp    # 原子轨道读取测试
├── test_beta_radials.cpp      # 赝势 Beta 测试
├── test_numerical_radial.cpp  # 单个径向函数测试
├── test_radial_collection.cpp # 径向集合测试
├── test_two_center_*.cpp      # 双中心积分测试
└── test_real_gaunt.cpp        # Gaunt 系数测试
```

---

## 开发者指南

### 添加新的径向函数类型

1. 继承 `RadialSet`
2. 实现 `build()` 方法
3. 在 `RadialCollection::build()` 中添加分支

### 添加新的算符

1. 创建新的 `TwoCenterIntegrator`
2. 在 `TwoCenterBundle` 中添加
3. 在相应的 Operator 中使用

---

## 来源

> **置信度**: INFERRED (0.9)

---


*Created: 2026-04-07*
*Depth: Mathematical and algorithmic analysis*
*Sources: ABACUS source code with formula derivation*