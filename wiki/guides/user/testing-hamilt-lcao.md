# module_hamilt_lcao 测试指南

> LCAO 哈密顿量模块测试要点和方法

---

## 测试文件索引

### module_hcontainer 测试

| 测试文件 | 测试内容 | 重要性 |
|---------|---------|--------|
| `test_hcontainer.cpp` | 基础操作：插入、查找、数据访问 | ⭐⭐⭐⭐⭐ |
| `test_hcontainer_complex.cpp` | 复数版本操作 | ⭐⭐⭐⭐ |
| `test_transfer.cpp` | 矩阵数据传输 | ⭐⭐⭐ |
| `test_func_folding.cpp` | 矩阵折叠操作 | ⭐⭐⭐ |
| `test_hcontainer_output.cpp` | 输出功能 | ⭐⭐ |
| `test_hcontainer_readCSR.cpp` | CSR格式读取 | ⭐⭐ |

### module_gint 测试

| 测试文件 | 测试内容 | 重要性 |
|---------|---------|--------|
| `test_sph.cpp` | 球谐函数积分 | ⭐⭐⭐ |
| `test_sph.cu` | GPU 版本 | ⭐⭐⭐ |

### 集成测试位置

| 测试路径 | 测试内容 |
|---------|---------|
| `source/tests/integrate/` | 完整 SCF 流程 |
| `examples/` | 标准案例 |

---

## 测试用例设计

### 1. HContainer 基础测试

**测试场景**: 原子对插入和数据访问

```cpp
// 测试代码框架
void test_hcontainer_basic() {
    // 1. 初始化
    HContainer<double> HR;
    
    // 2. 创建原子对
    AtomPair<double> atom_ij(0, 1, paraV);
    
    // 3. 插入
    HR.insert_pair(atom_ij);
    
    // 4. 分配内存
    HR.allocate(nullptr, 0);
    
    // 5. 访问数据
    double* data = HR.data(0, 1, {0, 0, 0});
    
    // 6. 验证
    assert(data != nullptr);
}
```

**验证点**:
- [ ] 原子对正确插入
- [ ] 内存正确分配
- [ ] 数据指针有效
- [ ] R索引正确处理

### 2. Gamma-only 测试

**测试场景**: Gamma点计算的特殊优化

```cpp
void test_gamma_only() {
    // 1. 初始化 HContainer
    HContainer<double> HR(ucell, paraV);
    
    // 2. 固定 Gamma
    HR.fix_gamma();
    
    // 3. 遍历原子对
    for (int i = 0; i < HR.size_atom_pairs(); i++) {
        double* data = HR.get_pointer(i);
        // 验证数据
    }
    
    // 4. 解除 Gamma
    HR.unfix_gamma();
}
```

**验证点**:
- [ ] fix_gamma() 正确设置
- [ ] R索引自动为 {0,0,0}
- [ ] 内存布局正确

### 3. Multi-k 测试

**测试场景**: 多k点计算

```cpp
void test_multi_k() {
    // 1. 初始化
    HamiltLCAO<std::complex<double>, double> hamilt(...);
    
    // 2. 遍历k点
    for (int ik = 0; ik < kv.nkstot; ik++) {
        // 更新 H(k), S(k)
        hamilt.updateHk(ik);
        
        // 获取矩阵
        MatrixBlock<std::complex<double>> hk, sk;
        hamilt.matrix(hk, sk);
        
        // 验证
        assert(hk.n > 0);
        assert(sk.n > 0);
    }
}
```

**验证点**:
- [ ] H(k) 正确更新
- [ ] S(k) 正确更新
- [ ] k点权重正确

### 4. 自旋极化测试

**测试场景**: nspin=2 计算

```cpp
void test_spin_polarized() {
    // 1. 初始化 nspin=2
    // INPUT: nspin = 2
    
    // 2. 创建哈密顿量
    HamiltLCAO<double, double> hamilt(...);
    
    // 3. 分别处理自旋
    for (int ispin = 0; ispin < 2; ispin++) {
        hamilt.current_spin = ispin;
        hamilt.refresh();
        
        // 计算...
    }
}
```

**验证点**:
- [ ] 自旋通道正确分离
- [ ] hRS2 正确存储
- [ ] current_spin 正确切换

### 5. DFT+U 测试

**测试场景**: 强关联修正

```cpp
void test_dftu() {
    // INPUT:
    // dft_plus_u = 1
    // hubbard_u = Fe 4.0
    
    // 1. 初始化
    // DFT+U 参数已读取
    
    // 2. 检查 OperatorDFTU
    // 应该添加到 Operator 链中
    
    // 3. 运行 SCF
    // 能量应包含 U 贡献
}
```

**验证点**:
- [ ] OperatorDFTU 正确初始化
- [ ] U 值正确读取
- [ ] 能量贡献正确

---

## 边界条件测试

### 内存边界

| 场景 | 测试方法 | 预期结果 |
|------|---------|---------|
| **大体系** | nlocal > 10000 | 正确分块，不溢出 |
| **多原子类型** | ntype > 10 | 正确处理轨道 |
| **大 R 索引** | R > 10 | 正确循环 |

### 数值边界

| 场景 | 测试值 | 预期结果 |
|------|--------|---------|
| **lcao_ecut = 0** | 默认行为 | = ecutwfc |
| **search_radius = -1** | 自动设置 | 合理值 |
| **nb2d = 0** | 自动设置 | 根据体系大小 |

---

## 性能测试

### 关键指标

| 指标 | 测量方法 | 目标值 |
|------|---------|--------|
| **HContainer 分配时间** | 计时 | < 1s / 1000 原子 |
| **矩阵更新时间** | 计时 | < 0.1s / k点 |
| **内存占用** | 监控 | < 1GB / 1000 原子 |

### 并行扩展性

```bash
# 测试不同进程数
mpirun -np 1 abacus
mpirun -np 4 abacus
mpirun -np 16 abacus
mpirun -np 64 abacus

# 分析扩展效率
```

---

## 回归测试

### 标准案例

| 案例 | 位置 | 验证内容 |
|------|------|---------|
| **Si SCF** | `examples/Si/` | 能量收敛 |
| **Fe 弛豫** | `examples/Fe/` | 磁矩正确 |
| **Cu 金属** | `examples/Cu/` | 力计算 |

### 能量参考值

| 体系 | 参考能量 (eV) | 允许误差 |
|------|-------------|---------|
| **Si** | -xxx.xxx | 1e-5 |
| **Fe** | -xxx.xxx | 1e-4 |
| **Cu** | -xxx.xxx | 1e-5 |

---

## 调试工具

### GDB 调试

```bash
# 启动调试
gdb --args abacus

# 设置断点
(gdb) break hamilt_lcao.cpp:100
(gdb) break HContainer::insert_pair

# 打印变量
(gdb) print HR->size_atom_pairs()
(gdb) print this->current_spin
```

### Valgrind 内存检查

```bash
valgrind --leak-check=full abacus
```

### 输出调试

```cpp
// 在关键位置添加输出
std::cout << "HR size: " << HR.size_atom_pairs() << std::endl;
std::cout << "Hk size: " << hsk->get_size() << std::endl;
```

---

## 常见测试失败原因

| 失败模式 | 可能原因 | 解决方法 |
|---------|---------|---------|
| **HContainer 分配失败** | 内存不足 | 减小 nb2d 或体系大小 |
| **矩阵更新失败** | R索引错误 | 检查 search_radius |
| **能量不收敛** | 参数不合理 | 检查 lcao_ecut, mixing |
| **力计算错误** | 网格积分问题 | 增加 bx/by/bz |

---

## 测试命令

```bash
# 运行单元测试
cd build
ctest -R hcontainer -V
ctest -R gint -V

# 运行集成测试
ctest -R integrate -V

# 运行所有测试
ctest --output-on-failure
```

---

## 相关文档

- [[abacus-module-hamilt-lcao-deep]] - 模块详解
- [[lcao-params]] - LCAO 参数说明
- [[abacus-module-hcontainer]] - HContainer 详细文档

---

## 来源

> **置信度**: GUIDE
> **分类**: 最佳实践

---


*Created: 2026-04-07*
*Purpose: Testing guidance for developers*