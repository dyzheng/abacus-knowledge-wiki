# ABACUS 性能测试框架

> Profiling、基准测试与性能回归检测

---

## 一、Profiling 工具

### 1.1 gprof

```bash
# 编译时启用 profiling
cmake -B build -DCMAKE_CXX_FLAGS="-pg -O2"
cmake --build build

# 运行程序
./build/abacus

# 生成报告
gprof ./build/abacus gmon.out > analysis.txt

# 查看热点函数
grep -A 20 "Each sample counts" analysis.txt
```

**输出解读**:

```
Flat profile:
Each sample counts as 0.01 seconds.
  %   cumulative   self              self     total           
 time   seconds   seconds    calls  ms/call  ms/call  name    
 25.00      0.05     0.05   100000     0.00     0.00  Gint::gint_kernel_vlocal
 20.00      0.09     0.04    50000     0.00     0.00  folding_HR
 15.00      0.12     0.03   200000     0.00     0.00  TwoCenterIntegrator::calculate
```

### 1.2 perf

```bash
# 记录性能数据
perf record -g ./abacus

# 查看报告
perf report

# 生成火焰图
perf script | stackcollapse-perf.pl | flamegraph.pl > flame.svg
```

**常用 perf 命令**:

```bash
# 查看硬件计数器
perf stat -e cycles,instructions,cache-misses ./abacus

# 实时查看热点
perf top

# 分析缓存行为
perf stat -e L1-dcache-loads,L1-dcache-load-misses ./abacus
```

### 1.3 Intel VTune

```bash
# 收集热点分析
vtune -collect hotspots -result-dir vtune_result ./abacus

# 查看报告
vtune-gui vtune_result

# 内存访问分析
vtune -collect memory-access -result-dir vtune_mem ./abacus

# HPC 性能特征
vtune -collect hpc-performance ./abacus
```

---

## 二、GPU Profiling

### 2.1 Nsight Compute

```bash
# 详细性能分析
ncu --set full -o report ./abacus

# 查看报告
ncu-ui report.ncu-rep

# 关注指标
ncu --metrics gpu__time_duration.sum,smsp__sass_thread_inst_executed_op_fadd_pred_on.sum ./abacus
```

**关键指标**:

| 指标 | 说明 | 优化方向 |
|------|------|---------|
| `gpu__time_duration` | GPU 执行时间 | 减少计算量 |
| `smsp__sass_thread_inst_executed` | 执行指令数 | 算法优化 |
| `dram__throughput` | 内存带宽 | 合并访问 |
| `l1tex__t_requests` | L1 请求 | 缓存优化 |

### 2.2 Nsight Systems

```bash
# 时间线分析
nsys profile -o report ./abacus

# 查看报告
nsys-ui report.nsys-rep

# 关注点
# - 核函数执行时间
# - CPU-GPU 重叠
# - 内存传输时间
```

---

## 三、基准测试设计

### 3.1 标准测试用例

| 用例 | 原子数 | 用途 | 关注指标 |
|------|--------|------|---------|
| **small** | 10-50 | 快速测试 | 正确性 |
| **medium** | 100-500 | 标准基准 | SCF 时间 |
| **large** | 1000-5000 | 扩展性 | 并行效率 |
| **stress** | 10000+ | 极限测试 | 内存、稳定性 |

### 3.2 性能指标

```python
# benchmark_config.yaml
benchmarks:
  - name: Si_64_atoms
    atoms: 64
    measurements:
      - name: scf_time
        description: Time per SCF iteration
        unit: seconds
        
      - name: diag_time
        description: Diagonalization time
        unit: seconds
        
      - name: memory_peak
        description: Peak memory usage
        unit: MB
        
      - name: parallel_efficiency
        description: Parallel scaling efficiency
        unit: ratio
```

### 3.3 自动化基准测试脚本

```python
#!/usr/bin/env python3
# benchmark_runner.py

import subprocess
import time
import json
import matplotlib.pyplot as plt
from pathlib import Path

class ABACUSBenchmark:
    def __init__(self, abacus_path, cases_dir):
        self.abacus_path = abacus_path
        self.cases_dir = Path(cases_dir)
        self.results = {}
    
    def run_case(self, case_name, np_list=[1, 2, 4, 8]):
        """运行单个测试用例"""
        
        case_dir = self.cases_dir / case_name
        results = {'name': case_name, 'runs': []}
        
        for np in np_list:
            print(f"Running {case_name} with {np} processes...")
            
            start_time = time.time()
            
            # 运行 ABACUS
            result = subprocess.run(
                ['mpirun', '-np', str(np), self.abacus_path],
                cwd=case_dir,
                capture_output=True,
                text=True
            )
            
            elapsed = time.time() - start_time
            
            # 解析结果
            output = self.parse_output(result.stdout)
            
            run_result = {
                'np': np,
                'total_time': elapsed,
                'scf_iterations': output.get('scf_iterations', 0),
                'scf_time_per_iter': elapsed / max(output.get('scf_iterations', 1), 1),
                'energy': output.get('energy', 0)
            }
            
            results['runs'].append(run_result)
        
        return results
    
    def parse_output(self, output):
        """解析 ABACUS 输出"""
        result = {}
        
        # SCF 迭代次数
        scf_count = output.count('SCF iteration')
        result['scf_iterations'] = scf_count
        
        # 能量
        import re
        match = re.search(r'E_tot\s*=\s*([\d\.\-e+]+)', output)
        if match:
            result['energy'] = float(match.group(1))
        
        return result
    
    def compute_scaling(self, results):
        """计算并行扩展效率"""
        
        base_time = results['runs'][0]['total_time']  # np=1 的时间
        
        for run in results['runs']:
            np = run['np']
            ideal_time = base_time / np
            actual_time = run['total_time']
            
            run['speedup'] = base_time / actual_time
            run['efficiency'] = ideal_time / actual_time
        
        return results
    
    def generate_report(self, all_results, output_file='benchmark_report.md'):
        """生成基准测试报告"""
        
        report = ["# ABACUS 性能基准测试报告\n"]
        report.append(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for case_result in all_results:
            report.append(f"## {case_result['name']}\n\n")
            report.append("| 进程数 | 总时间(s) | SCF时间/迭代(s) | 加速比 | 效率 |\n")
            report.append("|--------|----------|----------------|--------|------|\n")
            
            for run in case_result['runs']:
                report.append(
                    f"| {run['np']} | {run['total_time']:.2f} | "
                    f"{run['scf_time_per_iter']:.2f} | "
                    f"{run.get('speedup', 1):.2f}x | "
                    f"{run.get('efficiency', 1)*100:.1f}% |\n"
                )
            
            report.append("\n")
        
        # 保存报告
        with open(output_file, 'w') as f:
            f.write(''.join(report))
        
        return output_file
    
    def plot_scaling(self, all_results, output_file='scaling.png'):
        """绘制扩展性曲线"""
        
        fig, ax = plt.subplots(1, 2, figsize=(12, 5))
        
        for case_result in all_results:
            np_list = [r['np'] for r in case_result['runs']]
            times = [r['total_time'] for r in case_result['runs']]
            efficiencies = [r.get('efficiency', 1) * 100 for r in case_result['runs']]
            
            # 时间曲线
            ax[0].plot(np_list, times, 'o-', label=case_result['name'])
            
            # 效率曲线
            ax[1].plot(np_list, efficiencies, 'o-', label=case_result['name'])
        
        ax[0].set_xlabel('Number of Processes')
        ax[0].set_ylabel('Total Time (s)')
        ax[0].set_title('Scaling Performance')
        ax[0].legend()
        ax[0].grid(True)
        
        ax[1].set_xlabel('Number of Processes')
        ax[1].set_ylabel('Parallel Efficiency (%)')
        ax[1].set_title('Parallel Efficiency')
        ax[1].axhline(y=80, color='r', linestyle='--', label='80% target')
        ax[1].legend()
        ax[1].grid(True)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=150)
        
        return output_file


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--abacus', required=True)
    parser.add_argument('--cases', required=True)
    parser.add_argument('--output', default='benchmark_results.json')
    
    args = parser.parse_args()
    
    bench = ABACUSBenchmark(args.abacus, args.cases)
    
    # 运行所有测试用例
    all_results = []
    for case_dir in Path(args.cases).iterdir():
        if case_dir.is_dir():
            result = bench.run_case(case_dir.name)
            result = bench.compute_scaling(result)
            all_results.append(result)
    
    # 生成报告
    bench.generate_report(all_results)
    bench.plot_scaling(all_results)
    
    # 保存 JSON
    with open(args.output, 'w') as f:
        json.dump(all_results, f, indent=2)
```

---

## 四、性能回归检测

### 4.1 基准值存储

```json
// performance_baseline.json
{
  "version": "v3.0.0",
  "date": "2024-01-01",
  "benchmarks": {
    "Si_64_atoms": {
      "scf_time_per_iter": {
        "np1": 2.5,
        "np4": 0.8,
        "np16": 0.25
      },
      "memory_peak": 500
    },
    "Fe_128_atoms": {
      "scf_time_per_iter": {
        "np1": 8.2,
        "np4": 2.5,
        "np16": 0.8
      }
    }
  },
  "tolerance": {
    "time": 0.1,    // 允许 10% 性能下降
    "memory": 0.05   // 允许 5% 内存增加
  }
}
```

### 4.2 回归检测脚本

```python
#!/usr/bin/env python3
# check_regression.py

import json
import sys

def check_regression(new_results, baseline_file):
    """检查性能回归"""
    
    with open(baseline_file) as f:
        baseline = json.load(f)
    
    tolerance = baseline['tolerance']
    failures = []
    
    for case_name, case_results in new_results.items():
        if case_name not in baseline['benchmarks']:
            print(f"NEW: {case_name}")
            continue
        
        baseline_case = baseline['benchmarks'][case_name]
        
        for metric, values in case_results.items():
            if metric not in baseline_case:
                continue
            
            for key, new_value in values.items():
                if key not in baseline_case[metric]:
                    continue
                
                baseline_value = baseline_case[metric][key]
                
                # 计算变化
                if baseline_value > 0:
                    change = (new_value - baseline_value) / baseline_value
                    
                    # 检查时间是否变慢
                    if 'time' in metric and change > tolerance['time']:
                        failures.append({
                            'case': case_name,
                            'metric': metric,
                            'key': key,
                            'baseline': baseline_value,
                            'new': new_value,
                            'change': f"{change*100:+.1f}%"
                        })
                    
                    # 检查内存是否增加
                    if 'memory' in metric and change > tolerance['memory']:
                        failures.append({
                            'case': case_name,
                            'metric': metric,
                            'key': key,
                            'baseline': baseline_value,
                            'new': new_value,
                            'change': f"{change*100:+.1f}%"
                        })
    
    return failures

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--results', required=True)
    parser.add_argument('--baseline', required=True)
    
    args = parser.parse_args()
    
    with open(args.results) as f:
        new_results = json.load(f)
    
    failures = check_regression(new_results, args.baseline)
    
    if failures:
        print("❌ Performance regression detected!")
        for f in failures:
            print(f"  {f['case']}/{f['metric']}/{f['key']}: "
                  f"{f['baseline']:.2f} → {f['new']:.2f} ({f['change']})")
        sys.exit(1)
    else:
        print("✅ No performance regression")
        sys.exit(0)
```

### 4.3 CI 集成

```yaml
# .github/workflows/performance.yml
name: Performance Test

on:
  pull_request:
    paths:
      - 'source/**'

jobs:
  benchmark:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Build
        run: |
          cmake -B build -DCMAKE_BUILD_TYPE=Release
          cmake --build build -j4
      
      - name: Run Benchmark
        run: |
          python3 benchmark_runner.py \
            --abacus ./build/abacus \
            --cases tests/benchmark \
            --output new_results.json
      
      - name: Check Regression
        run: |
          python3 check_regression.py \
            --results new_results.json \
            --baseline performance_baseline.json
      
      - name: Upload Results
        uses: actions/upload-artifact@v3
        with:
          name: benchmark-results
          path: |
            benchmark_report.md
            scaling.png
            new_results.json
```

---

## 五、性能优化工作流

### 5.1 优化流程

```
1. Profiling  → 识别热点
      ↓
2. 分析瓶颈   → 理解原因
      ↓
3. 设计优化   → 方案选择
      ↓
4. 实现优化   → 代码修改
      ↓
5. 验证效果   → 基准测试
      ↓
6. 提交代码   → 性能回归测试
```

### 5.2 优化记录模板

```markdown
## 性能优化记录

### 优化目标
- 模块: Gint::gint_kernel_vlocal
- 问题: 占用 25% 计算时间

### 分析
- Profiling 结果: 见附件 flame.svg
- 热点: psir_ylm 计算
- 瓶颈: 循环未向量化

### 优化方案
- 方法: SIMD 向量化
- 改动: 添加 #pragma omp simd

### 效果
| 指标 | 优化前 | 优化后 | 提升 |
|------|--------|--------|------|
| SCF时间 | 5.2s | 3.8s | 27% |
| 内存 | 500MB | 500MB | 0% |

### 测试
- [x] 正确性验证通过
- [x] 性能回归测试通过
- [x] 多进程测试通过
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 开发指南

---


*Created: 2026-04-07*
*Purpose: Performance testing framework for ABACUS*