# 数值正确性验证方案

> 参考值、误差分析与自动化测试

---

## 一、参考值库

### 1.1 标准测试体系

| 体系 | 原子数 | 用途 | 参考值来源 |
|------|--------|------|-----------|
| **Si 晶胞** | 2 | 基础 SCF | QE/ABACUS 历史值 |
| **Fe 晶胞** | 1 | 磁性 | QE 历史 |
| **Cu 晶胞** | 1 | 金属 | QE 历史 |
| **Al 晶胞** | 1 | 金属弛豫 | QE 历史 |
| **O₂ 分子** | 2 | 分子 | 实验/QE |
| **Si 超胞** | 64 | 大体系 | ABACUS 基准 |

### 1.2 Si 晶胞参考值

```yaml
# reference/Si_diamond.yaml
system:
  name: Si_diamond
  atoms: 2
  lattice: [5.43, 5.43, 5.43, 90, 90, 90]  # Angstrom
  
input_parameters:
  ecutwfc: 50  # Ry
  scf_thr: 1e-8
  
reference_values:
  total_energy: -15.8445  # Ry/atom
  fermi_energy: 0.253  # eV
  band_gap: 0.56  # eV (LDA低估)
  force_max: 0.0  # eV/Å (平衡位置)
  
precision:
  energy: 1e-6  # Ry
  force: 1e-4  # eV/Å
  stress: 0.01  # kBar
```

### 1.3 Fe 晶胞参考值（磁性）

```yaml
# reference/Fe_bcc.yaml
system:
  name: Fe_bcc
  atoms: 1
  lattice: [2.87, 2.87, 2.87, 90, 90, 90]
  
input_parameters:
  nspin: 2
  ecutwfc: 60
  mixing_beta: 0.2
  
reference_values:
  total_energy: -253.1234  # Ry
  magnetic_moment: 2.2  # μB
  fermi_energy: 12.5  # eV
  
precision:
  energy: 1e-5
  magnetization: 0.01
```

### 1.4 参考值精度等级

| 精度等级 | 能量 (Ry) | 力 (eV/Å) | 应力 (kBar) | 用途 |
|---------|-----------|----------|------------|------|
| **快速** | 1e-4 | 1e-2 | 1 | 开发测试 |
| **标准** | 1e-6 | 1e-4 | 0.1 | CI 测试 |
| **严格** | 1e-8 | 1e-6 | 0.01 | 发布验证 |

---

## 二、误差分析

### 2.1 截断误差

**ecutwfc 收敛测试**:

```bash
# 测试脚本
for ecut in 30 40 50 60 70 80; do
    sed -i "s/ecutwfc.*/ecutwfc $ecut/" INPUT
    ./abacus > log_ecut_$ecut
    grep "E_tot" log_ecut_$ecut >> energy_vs_ecut.dat
done

# 分析脚本
python3 << 'EOF'
import numpy as np
import matplotlib.pyplot as plt

# 读取数据
data = np.loadtxt('energy_vs_ecut.dat')
ecut = data[:, 0]
energy = data[:, 1]

# 计算收敛
delta = np.abs(np.diff(energy))
converged = np.where(delta < 1e-6)[0]

# 绘图
plt.plot(ecut, energy, 'o-')
plt.xlabel('ecutwfc (Ry)')
plt.ylabel('Total Energy (Ry)')
plt.savefig('energy_convergence.png')

print(f"收敛 ecutwfc: {ecut[converged[0]]} Ry")
EOF
```

### 2.2 k 点收敛测试

```bash
# KPT 文件生成
for nk in 4 6 8 10 12; do
    cat > KPT << EOF
K_POINTS
0
Gamma
$nk $nk $nk 0 0 0
EOF
    ./abacus > log_k_$nk
    grep "E_tot" log_k_$nk >> energy_vs_k.dat
done
```

### 2.3 SCF 收敛误差

```python
# scf_error_analysis.py
import re
import numpy as np

def analyze_scf_convergence(log_file):
    """分析 SCF 收敛曲线"""
    
    with open(log_file) as f:
        content = f.read()
    
    # 提取 drho
    drho = []
    for match in re.finditer(r'drho\s*=\s*([\de\.-]+)', content):
        drho.append(float(match.group(1)))
    
    # 分析收敛速度
    if len(drho) > 5:
        early = np.mean(drho[:5])
        late = np.mean(drho[-5:])
        rate = np.log(early / late) / len(drho)
        
        print(f"收敛步数: {len(drho)}")
        print(f"收敛速率: {rate:.3f} (线性收敛参考值 ~0.3)")
        print(f"最终 drho: {drho[-1]:.2e}")
        
        # 判断收敛质量
        if rate < 0.1:
            print("警告: 收敛过慢，考虑调整 mixing_beta")
        elif rate > 1.0:
            print("警告: 可能过收敛，检查结果稳定性")
```

---

## 三、自动化验证框架

### 3.1 测试用例设计

```python
# test_framework.py
import subprocess
import yaml
import numpy as np

class ABACUSTester:
    def __init__(self, abacus_path):
        self.abacus_path = abacus_path
        self.results = {}
    
    def run_case(self, case_dir, reference_file):
        """运行单个测试用例"""
        
        # 读取参考值
        with open(reference_file) as f:
            ref = yaml.safe_load(f)
        
        # 运行 ABACUS
        result = subprocess.run(
            [self.abacus_path],
            cwd=case_dir,
            capture_output=True,
            text=True
        )
        
        # 解析结果
        output = self.parse_output(result.stdout)
        
        # 对比参考值
        errors = {}
        for key, ref_val in ref['reference_values'].items():
            if key in output:
                error = abs(output[key] - ref_val)
                threshold = ref['precision'].get(key, 1e-6)
                errors[key] = {
                    'value': output[key],
                    'reference': ref_val,
                    'error': error,
                    'passed': error < threshold
                }
        
        return errors
    
    def parse_output(self, output):
        """解析 ABACUS 输出"""
        result = {}
        
        # 总能量
        match = re.search(r'E_tot\s*=\s*([\d\.\-e+]+)', output)
        if match:
            result['total_energy'] = float(match.group(1))
        
        # 费米能级
        match = re.search(r'Fermi energy.*?=\s*([\d\.\-e+]+)\s*eV', output)
        if match:
            result['fermi_energy'] = float(match.group(1))
        
        # 磁矩
        match = re.search(r'Total Magnetism.*?(\d+\.\d+)\s*uB', output)
        if match:
            result['magnetic_moment'] = float(match.group(1))
        
        return result
    
    def generate_report(self, results):
        """生成测试报告"""
        
        report = ["# ABACUS 数值验证报告\n"]
        report.append("## 测试结果汇总\n")
        
        for case, errors in results.items():
            report.append(f"### {case}\n")
            report.append("| 指标 | 计算值 | 参考值 | 误差 | 阈值 | 状态 |")
            report.append("|------|--------|--------|------|------|------|")
            
            for key, info in errors.items():
                status = "✅" if info['passed'] else "❌"
                report.append(
                    f"| {key} | {info['value']:.6f} | {info['reference']:.6f} | "
                    f"{info['error']:.2e} | - | {status} |"
                )
        
        return "\n".join(report)
```

### 3.2 回归测试脚本

```bash
#!/bin/bash
# regression_test.sh

ABACUS_NEW="./abacus_new"
ABACUS_REF="./abacus_ref"
CASES_DIR="./test_cases"

# 运行新版本
for case in $CASES_DIR/*/; do
    echo "Testing $case..."
    
    # 备份旧结果
    cp -r $case/output $case/output_ref
    
    # 运行新版本
    cd $case
    $ABACUS_NEW > output_new.log
    
    # 对比结果
    python3 compare_results.py output_ref output_new.log > diff.log
    
    # 检查回归
    if grep -q "FAIL" diff.log; then
        echo "回归错误: $case"
        cat diff.log
    fi
    
    cd - > /dev/null
done
```

### 3.3 CI 集成

```yaml
# .github/workflows/numerical_validation.yml
name: Numerical Validation

on: [pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Build
        run: |
          cmake -B build -DENABLE_LCAO=ON
          cmake --build build -j4
      
      - name: Run Reference Tests
        run: |
          python3 tests/numerical/run_validation.py \
            --abacus ./build/abacus \
            --cases tests/numerical/cases/ \
            --report validation_report.md
      
      - name: Check Results
        run: |
          if grep -q "❌" validation_report.md; then
            echo "数值验证失败"
            cat validation_report.md
            exit 1
          fi
      
      - name: Upload Report
        uses: actions/upload-artifact@v3
        with:
          name: validation-report
          path: validation_report.md
```

---

## 四、精度基准测试

### 4.1 编译器对比

```bash
#!/bin/bash
# compiler_comparison.sh

COMPILERS=("gcc-9" "gcc-11" "gcc-13" "intel")

for compiler in "${COMPILERS[@]}"; do
    echo "Testing with $compiler..."
    
    # 编译
    cmake -B build_$compiler \
        -DCMAKE_CXX_COMPILER=$compiler \
        -DCMAKE_BUILD_TYPE=Release
    
    cmake --build build_$compiler -j4
    
    # 运行测试
    cd tests/integrate
    ./build_$compiler/abacus > log_$compiler.txt
    
    # 提取能量
    grep "E_tot" log_$compiler.txt >> energy_comparison.dat
    
    cd - > /dev/null
done

# 分析差异
python3 analyze_compiler_diff.py energy_comparison.dat
```

### 4.2 硬件对比

```python
# hardware_benchmark.py
import subprocess
import json

def benchmark_abacus(abacus_path, case_dir, nruns=5):
    """硬件基准测试"""
    
    results = []
    
    for i in range(nruns):
        result = subprocess.run(
            [abacus_path],
            cwd=case_dir,
            capture_output=True,
            text=True
        )
        
        # 提取时间和能量
        time = extract_time(result.stdout)
        energy = extract_energy(result.stdout)
        
        results.append({
            'run': i,
            'time': time,
            'energy': energy
        })
    
    # 统计
    times = [r['time'] for r in results]
    energies = [r['energy'] for r in results]
    
    return {
        'avg_time': np.mean(times),
        'std_time': np.std(times),
        'avg_energy': np.mean(energies),
        'std_energy': np.std(energies),
        'reproducibility': np.std(energies) < 1e-10
    }
```

---

## 五、验证清单

### 5.1 发布前验证

```
□ 所有参考测试用例通过
□ 回归测试无新错误
□ 不同编译器结果一致
□ MPI 进程数不影响结果
□ GPU 结果与 CPU 一致
□ 性能无明显退化
```

### 5.2 代码修改验证

```
□ 单元测试全部通过
□ 相关测试用例通过
□ 精度未降低
□ 性能未退化
□ 文档已更新
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 验证指南

---


*Created: 2026-04-07*
*Purpose: Numerical validation framework for ABACUS*