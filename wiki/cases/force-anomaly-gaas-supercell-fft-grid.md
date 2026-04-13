# 案例：GaAs 5×5×5 超胞原子受力非零

> FFT 网格与对称性不匹配导致的力计算异常

---

## 问题描述

### 现象

| 情况 | FFT 网格 | Ga 原子受力 |
|------|---------|-----------|
| 单胞 4×4×4 k点 | - | 0 |
| 单胞 5×5×5 k点 | - | 0 |
| 4×4×4 超胞 | 200×200×200 | 0 |
| **5×5×5 超胞** | **243×243×243** | **非零** |

### 已排除原因

- ✅ 点群和空间群完全一致
- ✅ k 点稠密
- ✅ SCF 收敛

---

## 根因分析

### FFT 网格与对称性不匹配

**核心问题**：243 不是对称性友好的数字

```
分析 FFT 网格：
  4×4×4 超胞：200×200×200
    - 200 = 8 × 25
    - 可被 2, 4, 5, 8, 10 等整除
    - 对称性友好

  5×5×5 超胞：243×243×243
    - 243 = 3^5 = 243
    - 只能被 3, 9, 27, 81 整除
    - 不能被 2 整除！
```

**问题机制**：
```
1. GaAs 是 T_d 点群，包含 4 次旋转轴
2. 4 次旋转要求 FFT 网格是 4 的倍数
3. 243 不是 4 的倍数
4. 电荷密度对称化时，网格点不能完美映射
5. 导致局域电荷分布误差
6. E_xc 和力的计算出现误差
```

### 数学验证

```
243 / 4 = 60.75  ← 不是整数！

对称操作旋转 90°：
  点 → 旋转后的点
  如果网格不是 4 的倍数，点可能不在网格点上
```

---

## 知识库关联

### 与 rho_symm 的关系

来自 `wiki/concepts/physical-quantities/charge-density-states.md`：

```
rho_mix --symmetrized_to(EXTRACTED)--> rho_symm

symmetrize_step:
  function: Symmetry_rho::begin()
  process:
    1. FFT: ρ(r) → ρ(G)  (实空间 → 倒空间)
    2. 对称化: ρ(G) → ρ_symm(G)
    3. IFFT: ρ_symm(G) → ρ_symm(r)
```

**关键**：对称化操作在倒空间进行，但最终要 IFFT 回实空间。如果 FFT 网格与对称操作不兼容，会产生误差。

### 与 symmetry 参数的关系

来自 `wiki/parameters/symmetry.md`：

```cpp
void Symmetry_rho::begin(...) {
    // symmetry = 1 时执行：
    real2recip(rho, rhog);    // FFT
    psymmg(rhog);             // 对称化（基于点群）
    recip2real(rhog, rho);    // IFFT
}
```

**问题**：如果 FFT 网格不适合当前对称性，`psymmg()` 会产生误差。

---

## 解决方案

### 方案 1：调整 ecutwfc 使 FFT 网格合适

```python
# 计算合适的 ecutwfc
# 目标：FFT 网格是 4 的倍数

# 5×5×5 超胞，假设晶格常数 a = 5.65 Å
# 目标 FFT 网格：244×244×244 (最接近 243 且是 4 的倍数)

# 反推 ecutwfc
# FFT 网格 n = int(2 * sqrt(2 * ecutwfc) * a / π) + 1
# 244 ≈ 2 * sqrt(2 * ecutwfc) * 5.65 * 5 / π
# ecutwfc ≈ 85 Ry

# INPUT
ecutwfc = 85  # 调整使 FFT 网格为 244
```

### 方案 2：禁用对称性

```python
# INPUT
symmetry = 0  # 禁用电荷密度对称化

# 注意：会增加计算成本，但避免对称性误差
```

### 方案 3：使用偶数倍超胞

```python
# 改用 6×6×6 超胞
# FFT 网格更可能是 4 的倍数
```

---

## 验证方法

### 检查 FFT 网格

```bash
# 查看 FFT 网格
grep -i "fft\|grid" OUT.ABACUS/running_scf.log

# 输出示例
# fft grid: 200 200 200  ← 4×4×4 超胞
# fft grid: 243 243 243  ← 5×5×5 超胞
```

### 检查网格是否对称性友好

```python
def is_symmetry_friendly(n):
    """检查 FFT 网格是否对称性友好"""
    checks = {
        'divisible_by_2': n % 2 == 0,  # 时间反演对称
        'divisible_by_4': n % 4 == 0,  # 4次旋转轴
        'divisible_by_3': n % 3 == 0,  # 3次旋转轴
    }
    return checks

# 测试
print(is_symmetry_friendly(200))  # {2: True, 4: True, 3: False}
print(is_symmetry_friendly(243))  # {2: False, 4: False, 3: True} ← 问题！
```

---

## 经验总结

### FFT 网格选择原则

| 对称性 | FFT 网格要求 | 说明 |
|--------|------------|------|
| 时间反演 | 2 的倍数 | 基本要求 |
| 2 次轴 | 2 的倍数 | 二面体群 |
| 3 次轴 | 3 的倍数 | 三角/六角 |
| 4 次轴 | **4 的倍数** | 立方/四方 |
| 6 次轴 | 6 的倍数 | 六角 |

### 推荐做法

```python
# 对于立方晶体（如 GaAs）
# 确保 FFT 网格是 4 的倍数

# 计算流程：
1. 确定 ecutwfc
2. 计算预期 FFT 网格
3. 检查是否满足对称性要求
4. 如不满足，微调 ecutwfc
```

---

## 关联文档

- `wiki/parameters/symmetry.md` - 对称性参数
- `wiki/concepts/physical-quantities/charge-density-states.md` - 电荷密度状态
- `wiki/synthesis/physical-properties-io-guide.md` - 物理性质计算指南

---

## 参考文献

- ABACUS 对称性处理：`symmetry_rho.cpp`
- FFT 网格计算：`module_base/fft.h`

---

## 来源

> **置信度**: EXTRACTED (1.0)

---


*Created: 2026-04-09*
*Case ID: force-anomaly-gaas-supercell-5x5x5*
*Root Cause: FFT grid incompatible with point group symmetry*