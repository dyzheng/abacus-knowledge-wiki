# MPI 并行调试指南

> 多进程调试与问题定位

---

## 一、MPI 调试基础

### 1.1 常见 MPI 错误类型

| 错误类型 | 症状 | 原因 |
|---------|------|------|
| **死锁** | 程序挂起 | 发送/接收不匹配 |
| **竞态条件** | 结果不一致 | 未同步访问共享资源 |
| **缓冲区溢出** | 段错误 | 接收缓冲区太小 |
| **标签错误** | 数据混乱 | tag 匹配错误 |
| **进程崩溃** | 部分进程退出 | 单进程错误导致全局失败 |

### 1.2 MPI 错误检测编译选项

```bash
# 编译时启用 MPI 错误检查
cmake -B build -DCMAKE_CXX_FLAGS="-g -O0 -DMPI_DEBUG"

# 运行时启用 MPI 错误报告
export OMPI_MCA_mpi_show_mca_params=all
export OMPI_MCA_mpi_abort_on_error=1
```

---

## 二、段错误定位

### 2.1 生成 Core Dump

```bash
# 启用 core dump
ulimit -c unlimited

# 设置 core dump 位置
echo "/tmp/core.%e.%p.%t" | sudo tee /proc/sys/kernel/core_pattern

# 运行 MPI 程序
mpirun -np 4 ./abacus

# 分析 core dump
gdb ./abacus /tmp/core.abacus.12345.1234567890
```

### 2.2 使用 gdb 多进程调试

**方法 1: 手动 attach**

```bash
# 启动程序
mpirun -np 4 ./abacus &

# 查找进程 ID
ps aux | grep abacus

# 分别 attach
gdb -p <pid_0>  # 进程 0
gdb -p <pid_1>  # 进程 1
# ...

# 在 gdb 中设置断点
(gdb) break hamilt_lcao.cpp:100
(gdb) continue
```

**方法 2: xterm 多窗口调试**

```bash
# 每个进程打开一个 xterm
mpirun -np 4 xterm -e gdb ./abacus
```

**方法 3: 使用 gdb 的 MPI 支持**

```bash
# 使用 gdb-mpi 包装器
mpirun -np 4 gdb-mpi ./abacus
```

### 2.3 自动化段错误定位脚本

```bash
#!/bin/bash
# debug_mpi_segfault.sh

# 运行并捕获段错误
mpirun -np 4 ./abacus 2>&1 | tee mpi_output.log

# 检查段错误
if grep -q "Segmentation fault" mpi_output.log; then
    echo "段错误发生！分析中..."
    
    # 提取崩溃进程
    RANK=$(grep "Segmentation fault" mpi_output.log | grep -oP 'rank \K[0-9]+')
    echo "崩溃进程: $RANK"
    
    # 生成 backtrace
    gdb -batch -ex "thread apply all bt" ./abacus /tmp/core.* | tee backtrace.log
    
    # 分析关键函数
    grep -A 20 "Program received signal" backtrace.log
fi
```

---

## 三、死锁检测

### 3.1 死锁常见原因

```cpp
// 原因 1: 发送/接收不匹配
// 进程 0
MPI_Send(buf, n, MPI_DOUBLE, 1, 0, comm);  // 阻塞发送
MPI_Recv(buf, n, MPI_DOUBLE, 1, 0, comm, &stat);

// 进程 1
MPI_Send(buf, n, MPI_DOUBLE, 0, 0, comm);  // 也先发送！
MPI_Recv(buf, n, MPI_DOUBLE, 0, 0, comm, &stat);
// 死锁：两个进程都在等待对方接收

// 修复：
// 进程 1
MPI_Recv(buf, n, MPI_DOUBLE, 0, 0, comm, &stat);  // 先接收
MPI_Send(buf, n, MPI_DOUBLE, 0, 0, comm);
```

### 3.2 死锁检测工具

**使用 MPI 工具**:

```bash
# OpenMPI 内置检测
export OMPI_MCA_coll_base_verbose=100
mpirun -np 4 ./abacus

# 使用 mpiP 分析
mpirun -np 4 ./abacus
mpip abacus.*.mpiP
```

**使用 Valgrind**:

```bash
# 检测 MPI 错误
mpirun -np 4 valgrind --tool=helgrind ./abacus

# 检测内存错误
mpirun -np 4 valgrind --leak-check=full ./abacus
```

### 3.3 死锁定位脚本

```bash
#!/bin/bash
# detect_deadlock.sh

TIMEOUT=60

# 使用 timeout 运行
timeout $TIMEOUT mpirun -np 4 ./abacus &
PID=$!

# 监控进程状态
while kill -0 $PID 2>/dev/null; do
    sleep 1
done

# 检查是否超时（死锁）
if [ $? -eq 124 ]; then
    echo "检测到死锁！"
    
    # 获取所有进程的 backtrace
    for pid in $(pgrep -P $PID); do
        echo "=== Process $pid ==="
        gdb -batch -p $pid -ex "thread apply all bt"
    done
fi
```

---

## 四、MPI 数据一致性问题

### 4.1 非确定性行为

**问题示例**:

```cpp
// 不同进程可能有不同的结果
if (my_rank == 0) {
    // 进程 0 做额外计算
    compute_extra();
}
MPI_Barrier(comm);  // 同步
// 如果 compute_extra() 影响了后续结果，其他进程会出错
```

**诊断方法**:

```cpp
// 添加调试输出
#define MPI_DEBUG(rank, fmt, ...) \
    do { \
        int _rank; \
        MPI_Comm_rank(MPI_COMM_WORLD, &_rank); \
        if (_rank == rank) { \
            fprintf(stderr, "[Rank %d] " fmt "\n", _rank, ##__VA_ARGS__); \
        } \
    } while(0)

// 使用
MPI_DEBUG(0, "Before barrier: hr_done=%d", hr_done);
MPI_Barrier(comm);
MPI_DEBUG(0, "After barrier: hr_done=%d", hr_done);
```

### 4.2 并行结果差异调试

```bash
#!/bin/bash
# compare_parallel_results.sh

# 运行不同进程数的结果
mpirun -np 1 ./abacus > result_np1.log
mpirun -np 2 ./abacus > result_np2.log
mpirun -np 4 ./abacus > result_np4.log

# 对比能量
grep "E_tot" result_np1.log result_np2.log result_np4.log

# 如果结果不一致，检查通信正确性
```

---

## 五、性能问题调试

### 5.1 MPI 性能分析工具

```bash
# 使用 mpiP
mpirun -np 4 ./abacus
mpip abacus.*.mpiP

# 使用 Intel VTune
amplxe-cl -collect mpi -r result -- mpirun -np 4 ./abacus

# 使用 Score-P
scorep mpicc -o abacus_mpi abacus.c
mpirun -np 4 ./abacus_mpi
scorep-scorep abacus_mpi_*
```

### 5.2 通信热点分析

```cpp
// 手动计时
double t_start, t_end;

MPI_Barrier(comm);
t_start = MPI_Wtime();

// 通信操作
MPI_Allreduce(...);

t_end = MPI_Wtime();
if (my_rank == 0) {
    printf("MPI_Allreduce time: %f s\n", t_end - t_start);
}
```

### 5.3 常见性能问题

| 问题 | 症状 | 解决方案 |
|------|------|---------|
| **负载不均** | 部分进程空闲 | 动态负载均衡 |
| **通信过多** | 通信时间占比高 | 减少通信次数 |
| **同步开销大** | Barrier 耗时长 | 减少同步点 |
| **消息太小** | 延迟敏感 | 消息聚合 |

---

## 六、ABACUS 特定 MPI 调试

### 6.1 关键 MPI 调用位置

| 模块 | 文件 | MPI 操作 |
|------|------|---------|
| **ESolver** | esolver_ks.cpp | MPI_Bcast 电荷密度 |
| **HSolver** | hsolver_lcao.cpp | 并行对角化 |
| **Gint** | gint.cpp | 网格数据分发 |
| **HContainer** | func_transfer.cpp | 矩阵传输 |

### 6.2 ABACUS MPI 调试技巧

**启用详细日志**:

```bash
# ABACUS 内置调试输出
export OMP_NUM_THREADS=1
mpirun -np 4 ./abacus 2>&1 | tee debug.log
```

**检查并行一致性**:

```cpp
// 在关键位置添加检查
void check_parallel_consistency(const HContainer& HR, MPI_Comm comm) {
    int rank, size;
    MPI_Comm_rank(comm, &rank);
    MPI_Comm_size(comm, &size);
    
    // 收集所有进程的 nnr
    long local_nnr = HR.get_nnr();
    long* all_nnr = new long[size];
    MPI_Gather(&local_nnr, 1, MPI_LONG, all_nnr, 1, MPI_LONG, 0, comm);
    
    if (rank == 0) {
        for (int i = 1; i < size; i++) {
            if (all_nnr[i] != all_nnr[0]) {
                printf("WARNING: nnr mismatch! Rank 0: %ld, Rank %d: %ld\n",
                       all_nnr[0], i, all_nnr[i]);
            }
        }
    }
}
```

### 6.3 常见 ABACUS MPI 问题

| 问题 | 症状 | 解决方案 |
|------|------|---------|
| **SCF 不收敛** | 不同进程数结果不同 | 检查电荷广播 |
| **能量不一致** | np=1 vs np=4 结果差异 | 检查并行归约 |
| **矩阵维度错误** | 段错误 | 检查 nb2d 设置 |
| **死锁** | 程序挂起 | 检查 k 点分配 |

---

## 七、调试工具汇总

| 工具 | 用途 | 命令 |
|------|------|------|
| **gdb** | 基本调试 | `gdb -p <pid>` |
| **valgrind** | 内存检查 | `valgrind --leak-check=full ./abacus` |
| **mpiP** | MPI 性能分析 | `mpip abacus.*.mpiP` |
| **Score-P** | 性能分析 | `scorep ./abacus` |
| **Intel VTune** | 性能热点 | `amplxe-cl -collect mpi` |
| **TotalView** | 并行调试器 | `totalview mpirun -a -np 4 ./abacus` |

---

## 来源

> **置信度**: GUIDE
> **分类**: 调试指南

---


*Created: 2026-04-07*
*Purpose: MPI debugging guide for developers*