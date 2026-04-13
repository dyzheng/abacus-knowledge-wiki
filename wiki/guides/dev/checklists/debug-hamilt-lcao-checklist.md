# module_hamilt_lcao 调试检查清单

> 开发和调试时的关键检查点

---

## 1. 初始化阶段

### 1.1 轨道和截断

```cpp
// 检查位置: LCAO_domain::init_basis_lcao() 之后

□ orb_cutoff 数组正确吗？
  - 每种元素类型有一个值
  - 单位是 Bohr

□ lcao_ecut 正确吗？
  - 默认 = ecutwfc
  - 影响积分表格精度

□ search_radius 合理吗？
  - 默认自动设置
  - 应该 > max(orb_cutoff)
```

**诊断代码**：

```cpp
std::cout << "=== Orbital Cutoff ===" << std::endl;
for (int it = 0; it < ucell.ntype; it++) {
    std::cout << "Type " << it << ": " << orb.cutoffs()[it] << " Bohr" << std::endl;
}
std::cout << "search_radius = " << PARAM.inp.search_radius << std::endl;
std::cout << "lcao_ecut = " << PARAM.inp.lcao_ecut << std::endl;
```

### 1.2 HContainer 初始化

```cpp
// 检查位置: HamiltLCAO 构造函数之后

□ hR->size_atom_pairs() > 0 ?
□ hR->get_nnr() 合理吗？
  - 约 nlocal² × (平均邻居数)
  - 过大 → 内存问题
  - 为 0 → 截断问题

□ nspin=2 时 hRS2 大小正确吗？
  - 应该是 hR->get_nnr() × 2
```

**诊断代码**：

```cpp
std::cout << "=== HContainer Status ===" << std::endl;
std::cout << "Atom pairs: " << hR->size_atom_pairs() << std::endl;
std::cout << "NNR: " << hR->get_nnr() << std::endl;
std::cout << "Memory: " << hR->get_memory_size() / 1024.0 / 1024.0 << " MB" << std::endl;
if (nspin == 2) {
    std::cout << "hRS2 size: " << hRS2.size() << std::endl;
}
```

---

## 2. HR 构建阶段

### 2.1 固定项 (T, Vnl)

```cpp
// 检查位置: 第一次 contributeHR() 之后

□ HR_fixed_done = true ?
□ HR 固定项之和合理吗？
  - 对角元应该约为 -10 到 -100 eV
  - 非对角元应该较小

□ 只计算了一次吗？
  - hr_done 应该阻止重复计算
```

**诊断代码**：

```cpp
// 在 EkineticNew::contributeHR() 之后
double hr_sum = 0.0;
for (int i = 0; i < hR->get_nnr(); i++) {
    hr_sum += std::abs(hR->get_data()[i]);
}
std::cout << "T(R) + Vnl(R) sum: " << hr_sum << std::endl;
std::cout << "hr_done after fixed: " << hr_done << std::endl;
```

### 2.2 变化项 (Veff)

```cpp
// 检查位置: Veff::contributeHR() 之后

□ Veff 网格积分正确吗？
  - Gint_Gamma 或 Gint_k 初始化了？

□ Veff 贡献合理吗？
  - 大小取决于体系
  - 检查 hRGint 数据
```

**诊断代码**：

```cpp
// 在 Veff::contributeHR() 之后
// 检查网格积分结果
std::cout << "Gint HR size: " << GG->get_hrgint()->get_nnr() << std::endl;

// 对比固定项和变化项
double fixed_sum = 0.0, veff_sum = 0.0;
// ... 分别求和
std::cout << "Fixed/T(Veff) ratio: " << fixed_sum / veff_sum << std::endl;
```

---

## 3. H(k) 变换阶段

### 3.1 k 点相位

```cpp
// 检查位置: folding_HR() 内部

□ kvec_d 正确吗？
  - 直接坐标 (分数坐标)
  - 范围 [0, 1) 或 [-0.5, 0.5)

□ R 索引正确吗？
  - 整数向量
  - 范围取决于 search_radius

□ 相位计算正确吗？
  - arg = (k·R) × 2π
  - kphase = cos(arg) + i·sin(arg)
```

**诊断代码**：

```cpp
// 在 folding_HR() 中添加
for (int iR = 0; iR < tmp.get_R_size(); iR++) {
    auto r_index = tmp.get_R_index(iR);
    const double arg = (kvec_d_in * dR) * ModuleBase::TWO_PI;
    std::complex<double> kphase(cos(arg), sin(arg));
    
    std::cout << "R=(" << r_index.x << "," << r_index.y << "," << r_index.z << ")";
    std::cout << " kphase=" << kphase << std::endl;
}
```

### 3.2 矩阵累加

```cpp
// 检查位置: contributeHk() 之后

□ H(k) 不是全零？
□ H(k) 是 Hermitian 吗？
  - 对于每个 k，H(k)† = H(k)

□ S(k) 正定吗？
  - 必须正定，否则对角化失败
```

**诊断代码**：

```cpp
// 检查 H(k) Hermitian
bool is_herm = true;
for (int i = 0; i < nrow; i++) {
    for (int j = i+1; j < ncol; j++) {
        if (std::abs(hk[i*ncol+j] - std::conj(hk[j*ncol+i])) > 1e-10) {
            is_herm = false;
            break;
        }
    }
}
std::cout << "H(k) Hermitian: " << is_herm << std::endl;
```

---

## 4. SCF 迭代阶段

### 4.1 状态检查

```cpp
// 每步 SCF 检查

□ hr_done 状态正确吗？
  - 固定项: 始终 true
  - 变化项: 每次 SCF 开始 false

□ current_spin 正确吗？(nspin=2)
  - 应该跟随 kv->isk[ik]

□ hRS2 指针正确吗？(nspin=2)
  - 指向正确的自旋通道
```

**诊断代码**：

```cpp
// 在 ESolver::iter_scf() 中
std::cout << "=== SCF iter " << iter << " ===" << std::endl;
std::cout << "hr_done: " << dynamic_cast<OperatorLCAO*>(ops)->hr_done << std::endl;
if (nspin == 2) {
    std::cout << "current_spin: " << current_spin << std::endl;
    std::cout << "hRS2 ptr offset: " << (hR->get_data() - hRS2.data()) << std::endl;
}
```

### 4.2 收敛问题诊断

```cpp
// SCF 不收敛时检查

□ H(k) 变化太大？
  - 检查 H(k) 的范数变化

□ 能量震荡？
  - 可能是 mixing_beta 太大

□ HR 有异常值？
  - NaN 或 Inf
```

**诊断代码**：

```cpp
// 检查 H(k) 范数
double hk_norm = 0.0;
for (int i = 0; i < nrow * ncol; i++) {
    hk_norm += std::norm(hk[i]);
}
hk_norm = std::sqrt(hk_norm);
std::cout << "||H(k)|| = " << hk_norm << std::endl;

// 检查 NaN/Inf
bool has_nan = false;
for (int i = 0; i < hR->get_nnr(); i++) {
    if (std::isnan(hR->get_data()[i]) || std::isinf(hR->get_data()[i])) {
        has_nan = true;
        break;
    }
}
std::cout << "HR has NaN/Inf: " << has_nan << std::endl;
```

---

## 5. 弛豫阶段

### 5.1 原子移动后

```cpp
// 检查位置: 弛豫步之后

□ HR 需要完全重算吗？
  - hamilt->refresh() 被调用？

□ 固定项也重算吗？
  - 原子位置变了，T(R), Vnl(R) 也要重算

□ search_radius 足够吗？
  - 新位置可能有新邻居
```

**诊断代码**：

```cpp
// 弛豫后
std::cout << "=== After Relax Step ===" << std::endl;
std::cout << "Max atom displacement: " << max_disp << std::endl;
std::cout << "HR needs rebuild: " << (hr_done == false) << std::endl;

// 检查新邻居
int new_pairs = count_new_neighbors();
std::cout << "New atom pairs: " << new_pairs << std::endl;
```

---

## 6. 内存问题

### 6.1 内存估算

```
HR 内存 ≈ nlocal² × (邻居原子数 / 总原子数) × sizeof(TR)

对于 1000 原子体系：
- nlocal ≈ 10000
- 邻居数/总原子 ≈ 10
- TR = double (8 bytes)
- HR 内存 ≈ 10000² × 10 × 8 = 800 MB

nspin=2 时: 1.6 GB
```

### 6.2 内存泄漏检查

```cpp
// 使用 Valgrind
valgrind --leak-check=full --show-leak-kinds=all ./abacus

// 常见泄漏点：
// - HContainer 析构不完整
// - Operator 链未释放
// - Gint 临时数组
```

---

## 7. 并行问题

### 7.1 MPI 并行

```cpp
// 检查位置: 并行计算后

□ 各进程 HR 一致吗？
  - 固定项应该一致

□ H(k) 分布正确吗？
  - 使用 Parallel_Orbitals

□ 数据传输正确吗？
  - transferSerial2Parallels
  - folding_HR
```

**诊断代码**：

```cpp
// 检查 HR 一致性
double local_sum = 0.0;
for (int i = 0; i < hR->get_nnr(); i++) {
    local_sum += hR->get_data()[i];
}
double global_sum;
MPI_Reduce(&local_sum, &global_sum, 1, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);
if (my_rank == 0) {
    std::cout << "HR global sum: " << global_sum << std::endl;
}
```

---

## 快速诊断脚本

```bash
#!/bin/bash
# 在 OUT.ABACUS/running_scf.log 中检查

# 1. 检查 HR 大小
grep "Atom pairs" running_scf.log

# 2. 检查内存
grep "Memory" running_scf.log

# 3. 检查 SCF 收敛
grep "SCF" running_scf.log | tail -10

# 4. 检查错误
grep -i "error\|warning\|quit" running_scf.log
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 检查清单

---


*Created: 2026-04-07*
*Purpose: Debug checklist for developers*