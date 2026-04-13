# module_elecstate 深度解析

> 电子态模块 - 电荷密度、势能和能量计算

---

## 核心数学公式

### 1. 电荷密度

**从波函数构造**:

$$\rho(\mathbf{r}) = \sum_{k} \sum_{n} f_{nk} |\psi_{nk}(\mathbf{r})|^2$$

**LCAO 表示**:

$$\rho(\mathbf{r}) = \sum_{\mu\nu} D_{\mu\nu} \phi_\mu(\mathbf{r}) \phi_\nu^*(\mathbf{r})$$

其中密度矩阵：

$$D_{\mu\nu}(k) = \sum_{n} f_{nk} c_{\mu n}(k) c_{\nu n}^*(k)$$

### 2. 能量计算

**总能量**（Kohn-Sham 泛函）:

$$E_{\text{tot}} = E_{\text{kin}} + E_{\text{nl}} + E_{\text{Hartree}} + E_{\text{xc}} + E_{\text{Ewald}} + E_{\text{ext}}$$

**能带能量**:

$$E_{\text{band}} = \sum_{k} \sum_{n} f_{nk} \epsilon_{nk}$$

**Harris-Foulkes 能量**:

$$E_{\text{HF}} = E_{\text{band}}[\rho_{\text{in}}] + E_{\text{Hartree}}[\rho_{\text{in}}] + E_{\text{xc}}[\rho_{\text{in}}] - \int V_{\text{eff}}[\rho_{\text{in}}] \rho_{\text{out}} d\mathbf{r}$$

### 3. 费米能级和占据数

**费米分布**:

$$f_{nk} = \frac{1}{1 + e^{(\epsilon_{nk} - \epsilon_F)/k_B T}}$$

**电子数约束**:

$$\sum_{nk} f_{nk} = N_e$$

---

## 核心类结构

### ElecState 基类

```cpp
class ElecState {
public:
    Charge* charge;           // 电荷密度
    Potential* pot;           // 有效势
    const K_Vectors* klist;   // k点列表

    // 核心方法
    virtual void psiToRho(const Psi& psi);  // ψ → ρ
    void calculate_weights();                // 计算占据数
    void cal_energies(int type);            // 计算能量

    // 能量相关
    Fenergy f_en;              // 各种能量
    double eferm;              // 费米能级
    ModuleBase::matrix ekb;    // 本征能量
    ModuleBase::matrix wg;     // 占据数
};
```

### ElecStateLCAO 派生类

```cpp
template<typename TK>
class ElecStateLCAO : public ElecState {
public:
    DensityMatrix<TK, double>* DM;  // 密度矩阵
    Gint_Gamma* gint_gamma;         // Gamma 网格积分
    Gint_k* gint_k;                 // k 点网格积分

    void psiToRho(const Psi<TK>& psi) override;
    void init_DM(const K_Vectors* kv, const Parallel_Orbitals* paraV, int nspin);
};
```

---

## 核心流程

### 1. psiToRho: 波函数到电荷密度

```cpp
void ElecStateLCAO::psiToRho(const Psi<TK>& psi) {
    // 1. 计算占据数
    this->calculate_weights();

    // 2. 计算能带能量
    this->calEBand();

    // 3. 计算密度矩阵 DM(k)
    elecstate::cal_dm_psi(paraV, wg, psi, *DM);

    // 4. 计算 DM(R)
    DM->cal_DMR();

    // 5. 从 DM(R) 计算电荷密度 ρ(r)
    if (gamma_only) {
        gint_gamma->cal_gint_rho(charge->rho);
    } else {
        gint_k->cal_gint_rho(charge->rho);
    }
}
```

### 2. calculate_weights: 计算占据数

```cpp
void ElecState::calculate_weights() {
    // 1. 初始化 Fermi 能级
    eferm = find_efermi(ekb, nelec, smearing);

    // 2. 计算每个 (k,n) 的占据数
    for (int ik = 0; ik < nk; ik++) {
        for (int ib = 0; ib < nbands; ib++) {
            wg(ik, ib) = fermi_distribution(ekb(ik, ib), eferm, smearing);
        }
    }

    // 3. 检查电子数守恒
    double total_electrons = sum(wg);
    if (abs(total_electrons - nelec) > 1e-6) {
        WARNING("Electron number not conserved");
    }
}
```

### 3. cal_energies: 计算能量

```cpp
void ElecState::cal_energies(int type) {
    // type = 1: Harris-Foulkes 能量
    // type = 2: Kohn-Sham 能量

    double etot = 0.0;

    // 1. 能带能量
    etot += f_en.eband;

    // 2. Hartree 能量
    etot += f_en.hartree_energy;

    // 3. 交换相关能量
    etot += f_en.xc_energy;

    // 4. Ewald 能量
    etot += f_en.ewald_energy;

    // 5. 外场能量
    etot += f_en.descf;  // ∫V_ext ρ

    if (type == 1) {
        // Harris-Foulkes 修正
        etot -= f_en.deband;  // 减去双重计数
    }

    f_en.etot = etot;
}
```

---

## 关键问题与解答

### Q1: DM(k) 和 DM(R) 的关系？

**定义**:

$$D_{\mu\nu}(R) = D_{\mu\nu}(k) \cdot e^{-i\mathbf{k} \cdot \mathbf{R}}$$

**代码实现**（`density_matrix.cpp`）:

```cpp
void DensityMatrix::cal_DMR() {
    // DM(R) = Σ_k DM(k) × exp(-ik·R)
    for (int ik = 0; ik < nk; ik++) {
        // 累加到 DMR
    }
}
```

**用途**:
- DM(k): 用于计算 E_band
- DM(R): 用于计算电荷密度 ρ(r)

### Q2: 为什么需要两种能量？

| 能量 | 公式 | 用途 |
|------|------|------|
| **Harris-Foulkes** | $E[\rho_{\text{in}}]$ | 能量估计，非自洽 |
| **Kohn-Sham** | $E[\rho_{\text{out}}]$ | 最终能量，自洽 |

**关系**:

$$E_{\text{KS}} \leq E_{\text{HF}} \approx E_{\text{exact}}$$

### Q3: 电荷密度归一化如何保证？

```cpp
// psiToRho 后
charge->renormalize_rho();

// 检查
double total_charge = integrate(charge->rho);
if (abs(total_charge - nelec) > 1e-6) {
    // 重新归一化
    charge->rho *= nelec / total_charge;
}
```

### Q4: meta-GGA 的 tau 如何处理？

```cpp
// meta-GGA 需要动能密度
void ElecStateLCAO::cal_tau(const Psi<TK>& psi) {
    // τ(r) = Σ_k Σ_n |∇ψ_nk(r)|²
    // 用于 meta-GGA 泛函
}
```

---

## 调试关键节点

### 1. 电荷密度计算后

```cpp
// 检查位置: psiToRho() 之后

□ 电荷密度正定吗？
□ 电子数守恒吗？
□ 磁矩正确吗？(nspin=2)
```

**诊断代码**:

```cpp
// 检查电子数
double total_charge = 0.0;
for (int ir = 0; ir < nrxx; ir++) {
    total_charge += charge->rho[0][ir] * dv;
}
total_charge *= omega / nrxx;
std::cout << "Total charge: " << total_charge << " (nelec = " << nelec << ")" << std::endl;

// 检查电荷是否为负
int neg_count = 0;
for (int ir = 0; ir < nrxx; ir++) {
    if (charge->rho[0][ir] < 0) neg_count++;
}
std::cout << "Negative charge points: " << neg_count << " / " << nrxx << std::endl;
```

### 2. 能量计算后

```cpp
// 检查位置: cal_energies() 之后

□ 总能量合理吗？
□ 能量差小吗？
□ 各项能量正常吗？
```

**诊断代码**:

```cpp
std::cout << "=== Energy Components ===" << std::endl;
std::cout << "eband: " << f_en.eband * Ry_to_eV << " eV" << std::endl;
std::cout << "hartree: " << f_en.hartree_energy * Ry_to_eV << " eV" << std::endl;
std::cout << "xc: " << f_en.xc_energy * Ry_to_eV << " eV" << std::endl;
std::cout << "ewald: " << f_en.ewald_energy * Ry_to_eV << " eV" << std::endl;
std::cout << "etot: " << f_en.etot * Ry_to_eV << " eV" << std::endl;
std::cout << "etot_delta: " << f_en.etot_delta * Ry_to_eV << " eV" << std::endl;
```

### 3. 费米能级

```cpp
// 检查位置: calculate_weights() 之后

□ 费米能级合理吗？
□ 占据数在 [0,1] 吗？
□ 电子数守恒吗？
```

**诊断代码**:

```cpp
std::cout << "Fermi level: " << eferm * Ry_to_eV << " eV" << std::endl;
std::cout << "Total electrons: " << sum(wg) << std::endl;

// 检查占据数范围
double min_wg = 1e10, max_wg = -1e10;
for (int ik = 0; ik < nk; ik++) {
    for (int ib = 0; ib < nbands; ib++) {
        min_wg = std::min(min_wg, wg(ik, ib));
        max_wg = std::max(max_wg, wg(ik, ib));
    }
}
std::cout << "wg range: [" << min_wg << ", " << max_wg << "]" << std::endl;
```

### 4. 密度矩阵

```cpp
// 检查位置: cal_dm_psi() 之后

□ DM(k) 厄米吗？
□ DM(R) 衰减吗？
□ DM 分配正确吗？
```

**诊断代码**:

```cpp
// 检查 DM(k) 厄米性
bool is_herm = true;
for (int i = 0; i < nlocal; i++) {
    for (int j = i+1; j < nlocal; j++) {
        if (abs(DM_k[i*nlocal+j] - conj(DM_k[j*nlocal+i])) > 1e-10) {
            is_herm = false;
            break;
        }
    }
}
std::cout << "DM(k) hermitian: " << is_herm << std::endl;

// 检查 DM 内存
std::cout << "DM memory: " << DM->memory() / 1024.0 / 1024.0 << " MB" << std::endl;
```

---

## 与其他模块的关系

### 依赖关系

```
module_elecstate
    │
    ├── 输入
    │   ├── module_hsolver → 波函数 ψ, 本征能量 ε
    │   ├── module_hamilt → 有效势 V_eff
    │   └── module_parameter → 电子数, smearing
    │
    └── 输出
        ├── charge → 电荷密度 ρ (给 module_hamilt)
        ├── potential → 势能 (给 module_hamilt)
        └── f_en → 能量 (给 module_io)
```

### 数据流

```
HSolverLCAO::solve()
    ↓
ψ, ε
    ↓
ElecStateLCAO::psiToRho()
    ├── calculate_weights() → wg
    ├── cal_dm_psi() → DM(k)
    ├── DM->cal_DMR() → DM(R)
    └── gint->cal_gint_rho() → ρ(r)
    ↓
ESolver::iter_finish()
    ├── p_chgmix->mix_rho() → ρ_new
    └── pelec->cal_energies() → E_tot
```

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `elecstate.h` | 基类定义 |
| `elecstate.cpp` | 基类实现 |
| `elecstate_lcao.h/cpp` | LCAO 版本 |
| `elecstate_energy.cpp` | 能量计算 |
| `module_dm/density_matrix.h` | 密度矩阵 |
| `module_dm/cal_dm_psi.cpp` | DM 计算 |
| `occupy.cpp` | 占据数计算 |
| `potentials/potential_new.h` | 势能类 |

---

## 来源

### 源码位置

> **注意**: Wiki 中 `module_elecstate` 对应源码 `source_estate`

- 主目录: `source/source_estate/` 或 `source/module_elecstate/`
- 关键文件:
  - `elecstate.h/cpp` - 基类
  - `elecstate_lcao.h/cpp` - LCAO 版本
  - `elecstate_energy.cpp` - 能量计算
  - `module_dm/density_matrix.h` - 密度矩阵

### AST 数据

- `graphify-out/source_estate_ast.json` (EXTRACTED)

### 推断依据

- 数学公式和流程来自源码注释 (INFERRED, 0.9)



> **置信度**: EXTRACTED (1.0)---

*Created: 2026-04-07*
*Depth: Charge density and energy calculation*
*Sources: ABACUS source code*