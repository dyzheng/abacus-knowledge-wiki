# PW 哈密顿量架构概述

> ABACUS PW 基组哈密顿量的完整架构设计

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_hamilt_pw/hamilt_pwdft/ |
| **核心类** | HamiltPW |
| **设计模式** | 责任链模式（Chain of Responsibility）|

---

## 架构设计

### 类继承关系

```
Hamilt<T, Device>                    // 通用哈密顿量基类
    └── HamiltPW<T, Device>          // PW 基组特化
            └── Operator<T, Device>  // 算子基类（责任链节点）
                    ├── Ekinetic     // 动能
                    ├── Veff         // 有效势
                    ├── Meta         // meta-GGA
                    ├── Nonlocal     // 非局域势
                    └── OnsiteProj   // DFT+U/约束磁化
```

### 责任链模式实现

**Operator 链表结构**：
```cpp
// operator.h
class Operator {
    Operator* next_op = nullptr;      // 指向下一个算子
    enum calculation_type cal_type;   // 算子类型标识

    // 核心方法：作用到波函数
    virtual void act(const T* psi_in, T* hpsi_out, ...);

    // 链表操作
    virtual void add(Operator* next);
};
```

**链表构建（HamiltPW 构造函数）**：
```cpp
// hamilt_pw.cpp:23-98
HamiltPW::HamiltPW(...) {
    // 1. 动能算子（链表头）
    if (PARAM.inp.t_in_h) {
        this->ops = new Ekinetic<OperatorPW<T, Device>>(tpiba2, gk2, ...);
    }

    // 2. 有效势算子（追加到链表）
    if (PARAM.inp.vl_in_h) {
        Operator* veff = new Veff<OperatorPW<T, Device>>(...);
        this->ops->add(veff);

        Operator* meta = new Meta<OperatorPW<T, Device>>(...);
        this->ops->add(meta);
    }

    // 3. 非局域势算子
    if (PARAM.inp.vnl_in_h) {
        Operator* nonlocal = new Nonlocal<OperatorPW<T, Device>>(...);
        this->ops->add(nonlocal);
    }

    // 4. DFT+U/约束磁化
    if (PARAM.inp.sc_mag_switch || PARAM.inp.dft_plus_u) {
        Operator* onsite = new OnsiteProj<OperatorPW<T, Device>>(...);
        this->ops->add(onsite);
    }
}
```

---

## 核心计算流程

### hPsi 调用链

```
用户调用: hamilt->hPsi(psi_in, hpsi_out)
    ↓
Operator::hPsi()
    ├── this->act()        // 第一个算子（初始化 hpsi）
    ├── next_op->act()     // 第二个算子（累加）
    ├── next_op->act()     // 第三个算子（累加）
    └── ...
```

**源码实现**：
```cpp
// operator.cpp:35-60
hpsi_info Operator::hPsi(hpsi_info& input) const {
    // 第一个节点：is_first_node = true（初始化）
    this->act(nbands, nbasis, npol, tmpsi_in, tmhpsi, ngk_ik, true);

    // 后续节点：is_first_node = false（累加）
    Operator* node = this->next_op;
    while (node != nullptr) {
        node->act(nbands, nbasis, npol, tmpsi_in, tmhpsi, ngk_ik, false);
        node = node->next_op;
    }
    return {hpsi, range, hpsi_pointer};
}
```

---

## 算子类型枚举

```cpp
// operator.h
enum class calculation_type {
    no,
    pw_ekinetic,    // PW 动能
    pw_nonlocal,    // PW 非局域势
    pw_veff,        // PW 有效势
    pw_meta,        // PW meta-GGA
    pw_onsite,      // PW onsite projection
    lcao_overlap,   // LCAO 重叠矩阵
    lcao_fixed,     // LCAO 固定项
    lcao_gint,      // LCAO 网格积分
    ...
};
```

---

## 参数控制

| 参数 | 控制算子 | 说明 |
|------|---------|------|
| `t_in_h` | Ekinetic | 是否包含动能项 |
| `vl_in_h` | Veff, Meta | 是否包含局域势 |
| `vion_in_h` | Veff (local) | 是否包含离子势 |
| `vh_in_h` | Veff (hartree) | 是否包含 Hartree 势 |
| `vnl_in_h` | Nonlocal | 是否包含非局域势 |
| `sc_mag_switch` | OnsiteProj | 约束磁化 |
| `dft_plus_u` | OnsiteProj | DFT+U |

---

## 与 LCAO 哈密顿量的对比

| 方面 | PW | LCAO |
|------|-----|------|
| **数据表示** | ψ(G) 平面波 | ψ(R) 实空间轨道 |
| **算子链** | 简单（点乘为主）| 复杂（稀疏矩阵）|
| **内存占用** | O(nband × npw) | O(nband × nbasis) |
| **GPU 实现** | 直接（FFT + 点乘）| 间接（Gint + 稀疏矩阵）|

---

## 文件索引

| 文件 | 功能 |
|------|------|
| `hamilt_pw.h/cpp` | HamiltPW 主类 |
| `operator_pw.h/cpp` | PW Operator 基类 |
| `operator.h/cpp` | 通用 Operator 基类 |

---

## 相关文档

- [[abacus-pw-operator-ekinetic|Ekinetic 算子详解]]
- [[abacus-pw-operator-veff|Veff 算子详解]]
- [[abacus-pw-operator-nonlocal|Nonlocal 算子详解]]
- [[abacus-pw-heterogeneous|异构计算框架]]

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-08*
*Issue: PW Hamiltonian Architecture Overview*