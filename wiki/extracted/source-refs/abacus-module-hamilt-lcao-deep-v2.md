# module_hamilt_lcao 深度解析

> 理解 LCAO 哈密顿量的数学、物理和代码实现

---

## 核心数学公式

### 1. 哈密顿量的分解

**总哈密顿量**：

$$H = T + V_{\text{nl}} + V_{\text{eff}} + V_{\text{U}} + V_{\text{EXX}} + \dots$$

| 项 | 公式 | Operator | cal_type | 是否固定 |
|---|---|---|---|---|
| **动能** | $T = -\frac{1}{2}\nabla^2$ | `EkineticNew` | `lcao_fixed` | ✅ 只算一次 |
| **非局域势** | $V_{\text{nl}} = \sum_\beta |\beta\rangle D_\beta \langle\beta|$ | `NonlocalNew` | `lcao_fixed` | ✅ 只算一次 |
| **有效势** | $V_{\text{eff}} = V_{\text{loc}} + V_H + V_{\text{xc}}$ | `Veff` | `lcao_gint` | ❌ 每步 SCF |
| **DFT+U** | $V_U = U(n_d - \frac{1}{2})$ | `DFTU` | `lcao_dftu` | ❌ 每步 SCF |
| **EXX** | $V_{\text{EXX}} = -\sum_j |\psi_j\rangle\langle\psi_j|$ | `OperatorEXX` | `lcao_exx` | ❌ 每步 SCF |

### 2. 实空间矩阵元

**定义**：

$$H_{\mu\nu}(R) = \langle\phi_\mu(0)|\hat{H}|\phi_\nu(R)\rangle$$

**动能矩阵元**（源码 `ekinetic_new.cpp`）：

```cpp
// HR = <psi_{mu, 0}|-\Nabla^2|psi_{nu, R}>
// 计算通过 TwoCenterIntegrator::calculate() 完成
```

**距离截断条件**（`ekinetic_new.cpp:61-68`）：

```cpp
// 只有当 d_tau < orb_cutoff[T1] + orb_cutoff[T2] 时才计算
if (this->ucell->cal_dtau(iat1, iat2, R_index2).norm() * this->ucell->lat0
    < orb_cutoff_[T1] + orb_cutoff_[T2])
{
    is_adj[ad1] = true;
}
```

### 3. H(R) → H(k) 变换

**公式**：

$$H_{\mu\nu}(k) = \sum_R H_{\mu\nu}(R) \cdot e^{i\mathbf{k}\cdot\mathbf{R}}$$

**源码实现**（`func_folding.cpp:24-41`）：

```cpp
// 相位因子: kphase = exp(i*k·R*2π)
const ModuleBase::Vector3<double> dR(r_index.x, r_index.y, r_index.z);
const double arg = (kvec_d_in * dR) * ModuleBase::TWO_PI;
double sinp, cosp;
ModuleBase::libm::sincos(arg, &sinp, &cosp);
std::complex<double> kphase = std::complex<double>(cosp, sinp);

// 累加到 H(k)
for(int i = 0; i < row_size * col_size; ++i)
{
    hk_mat_tmp[i] += kphase * hr_mat[i];
}
```

**Gamma-only 特例**：

```cpp
// Gamma 点: k = 0, 所以 kphase = 1
// H(k=0) = H(R=0)
double kphase = 1.0;
```

---

## 关键问题与解答

### Q1: 为什么需要 H(R) 而不是直接计算 H(k)?

**原因**：
1. **效率**：H(R) 只依赖于原子位置，固定项（T, Vnl）在结构不变时只算一次
2. **并行**：H(R) 可以按原子对并行计算
3. **存储**：稀疏存储 H(R) 比存储所有 k 点的 H(k) 更省内存

### Q2: 哪些项需要每步 SCF 重算？

| 情况 | 需要重算的项 | 触发条件 |
|---|---|---|
| **结构弛豫** | 所有项 | 原子位置变化 |
| **SCF 迭代** | Veff, DFT+U, EXX | 电荷密度变化 |
| **固定势能** | 无 | 特殊模式 |

**源码判断**（`operator_lcao.cpp:28-32`）：

```cpp
if (!this->hr_done) {
    // HR 需要重算
    this->hR->set_zero();
}
```

### Q3: nspin=2 时 HR 如何处理？

**问题**：自旋向上和向下需要不同的 HR

**解决方案**（`hamilt_lcao.cpp:233-247`）：

```cpp
// 双倍内存存储两个自旋
this->hRS2.resize(this->hR->get_nnr() * 2);
this->hR->allocate(this->hRS2.data(), 0);

// updateHk 中切换
if (PARAM.inp.nspin == 2) {
    if (this->kv->isk[ik] != this->current_spin) {
        // 切换数据指针
        this->hR->allocate(this->hRS2.data() + this->hRS2.size() / 2 * this->kv->isk[ik], 0);
    }
    this->current_spin = this->kv->isk[ik];
}
```

### Q4: search_radius 如何影响计算？

**源码逻辑**（`ekinetic_new.cpp:61-68`）：

```cpp
// 实际截断距离由轨道截断决定
cutoff_distance = orb_cutoff_[T1] + orb_cutoff_[T2]

// search_radius 参数控制 neighbor 搜索范围
// 如果 search_radius < cutoff_distance，会漏掉原子对
// 如果 search_radius 过大，会搜索过多无效原子
```

**推荐**：保持 search_radius = -1（自动）或稍大于 max(orb_cutoff)

---

## 调试关键节点

### 1. H(R) 构建阶段

**检查点**：

```cpp
// 在 contributeHR() 后
int n_pairs = hR->size_atom_pairs();
int nnr = hR->get_nnr();
std::cout << "Atom pairs: " << n_pairs << ", NNZ: " << nnr << std::endl;

// 检查特定原子对
AtomPair<TR>* pair = hR->find_pair(iat1, iat2);
if (pair) {
    std::cout << "Pair (" << iat1 << "," << iat2 << ") R_size: " << pair->get_R_size() << std::endl;
}
```

**常见问题**：
- `n_pairs = 0` → search_radius 太小或轨道截断错误
- `nnr` 异常大 → 内存不足

### 2. H(R) → H(k) 变换阶段

**检查点**：

```cpp
// 在 folding_HR() 中
const double arg = (kvec_d_in * dR) * ModuleBase::TWO_PI;
std::cout << "k = (" << kvec_d_in.x << "," << kvec_d_in.y << "," << kvec_d_in.z << ")" << std::endl;
std::cout << "R = (" << r_index.x << "," << r_index.y << "," << r_index.z << ")" << std::endl;
std::cout << "phase = " << arg / M_PI << "π" << std::endl;
```

**常见问题**：
- `arg` 值异常 → k 点或 R 索引错误
- `kphase` 值异常 → sincos 计算错误

### 3. SCF 收敛问题

**诊断步骤**：

```cpp
// 1. 检查 hr_done 状态
std::cout << "hr_done: " << hr_done << std::endl;

// 2. 检查 HR 是否为零
double hr_sum = 0;
for (int i = 0; i < hR->get_nnr(); i++) {
    hr_sum += abs(hR->get_data()[i]);
}
std::cout << "HR sum: " << hr_sum << std::endl;

// 3. 检查 H(k) 对角元
std::cout << "H(k) diagonal: ";
for (int i = 0; i < std::min(5, nband); i++) {
    std::cout << hk[i*nband+i] << " ";
}
std::cout << std::endl;
```

### 4. 内存问题

**检查**：

```cpp
// HR 内存大小
size_t hr_memory = hR->get_memory_size();
std::cout << "HR memory: " << hr_memory / 1024.0 / 1024.0 << " MB" << std::endl;

// nspin=2 时双倍
if (nspin == 2) {
    std::cout << "Total HR memory (nspin=2): " << 2 * hr_memory / 1024.0 / 1024.0 << " MB" << std::endl;
}
```

---

## 与其他模块的关联

### 依赖关系

```
module_parameter
    ↓ 参数: lcao_ecut, search_radius, nb2d
module_basis/module_nao
    ↓ TwoCenterBundle (轨道, 赝势, 积分表格)
    ↓ orb_cutoff (轨道截断半径)
module_cell
    ↓ UnitCell (晶胞, 原子位置)
    ↓ Grid_Driver (邻近原子搜索)
module_elecstate
    ↓ Potential (有效势)
    ↓ DensityMatrix (密度矩阵)
module_hamilt_lcao
    → HContainer (H(R), S(R))
    → HS_Matrix_K (H(k), S(k))
module_hsolver
    ← 使用 H(k), S(k) 进行对角化
```

### 参数影响链

| 参数 | 影响 | 代码路径 |
|---|---|---|
| `lcao_ecut` | 双中心积分表格精度 | `TwoCenterBundle.tabulate()` |
| `orb_cutoff` | 原子对截断距离 | `EkineticNew::initialize_HR()` |
| `search_radius` | 邻居搜索范围 | `Grid_Driver::Find_atom()` |
| `nb2d` | 矩阵分块大小 | `Parallel_Orbitals::init()` |
| `ecutwfc` | 默认 lcao_ecut | `read_input_item_elec_stru.cpp` |

### 状态同步

**需要 HR 重算的情况**：
1. 原子位置变化（弛豫）
2. 晶胞变化（cell-relax）
3. 电荷密度变化（Veff 部分）

**信号传递**：

```cpp
// ESolver 中触发重算
hamilt->refresh();
    ↓
OperatorLCAO::set_hr_done(false);
    ↓
下一次 init(ik) 时重算 HR
```

---

## 单元测试要点

### HContainer 测试（`test_hcontainer.cpp`）

**关键测试场景**：
1. 原子对插入和查找
2. R 索引处理
3. Gamma-only 模式
4. 并行传输

### folding_HR 测试

**验证公式**：

```cpp
// 手动计算: H(k) = Σ_R H(R) * exp(ik·R)
// 对比 folding_HR 结果
```

### Operator 链测试

**验证累加**：

```cpp
// 每个 Operator 贡献一项
// 验证最终 H(k) = T(k) + Vnl(k) + Veff(k) + ...
```

---

## 开发者指南

### 添加新的 Operator

1. **继承 `OperatorLCAO<TK, TR>`**
2. **实现 `contributeHR()`**
3. **选择 `cal_type`**
4. **在 HamiltLCAO 构造函数中添加到链**

```cpp
class MyOperator : public OperatorLCAO<TK, TR> {
public:
    void contributeHR() override {
        // 计算 H(R) 贡献
        // 存入 this->hR
    }
};

// 在 HamiltLCAO 构造函数中
Operator<TK>* my_op = new MyOperator(...);
this->getOperator()->add(my_op);
```

### 调试输出

**在关键位置添加**：

```cpp
#define __DEBUG_HAMILT_LCAO
#ifdef __DEBUG_HAMILT_LCAO
    std::cout << "[HamiltLCAO] " << __func__ << " hr_done=" << hr_done << std::endl;
#endif
```

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_hamilt_lcao` 对应源码 `source_lcao`

- 主目录: `source/source_lcao/` 或 `source/module_hamilt_lcao/`
- 关键文件:
  - `hamilt_lcaodft/operator_lcao/` - 各 Operator 实现
  - `hamilt_lcaodft/hamilt_lcao.cpp` - H(R) → H(k) 变换
  - `module_hcontainer/` - 矩阵存储

### AST 数据

- `graphify-out/source_lcao_ast.json` (EXTRACTED)

### 推断依据

- 数学公式和源码位置标注来自代码注释和函数定义 (INFERRED, 0.9)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Depth: Mathematical and physical analysis*
*Sources: ABACUS source code with line references*