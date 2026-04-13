# ABACUS 集成测试设计指南

> 测试用例模板、CI 配置与测试管理

---

## 一、集成测试目录结构

```
tests/
├── integrate/                    # 集成测试主目录
│   ├── CASES.txt                # 标准 CPU 测试用例列表
│   ├── CASES_GPU.txt            # GPU 测试用例列表
│   ├── CASES_COVERAGE.txt       # 覆盖率测试用例
│   │
│   ├── 101_SCF_Si/              # 测试用例目录
│   │   ├── INPUT                # 输入文件
│   │   ├── KPT
│   │   ├── STRU
│   │   ├── result.ref          # 参考结果
│   │   └── run.sh              # 运行脚本（可选）
│   │
│   └── ...
│
├── unit/                        # 单元测试
│   └── ...
│
├── performance/                  # 性能测试
│   └── ...
│
└── CI/
    ├── run_integrate_test.sh    # CI 运行脚本
    └── check_result.py         # 结果检查脚本
```

---

## 二、测试用例设计

### 2.1 命名规范

| 前缀 | 类型 | 示例 |
|------|------|------|
| `1xx` | SCF 单点计算 | `101_SCF_Si` |
| `2xx` | 结构优化 | `201_Relax_Si` |
| `3xx` | 晶胞优化 | `301_CellRelax_Al` |
| `4xx` | NSCF/能带 | `401_Band_Si` |
| `5xx` | DOS | `501_DOS_Si` |
| `6xx` | 特殊功能 | `601_DFTU_Fe` |
| `7xx` | GPU 专用 | `701_GPU_SCF_Si` |
| `9xx` | 回归测试 | `901_Regress_Issue123` |

### 2.2 测试用例模板

**目录结构**:

```
101_SCF_Si/
├── INPUT
├── KPT
├── STRU
├── Si.upf          # 赝势文件
├── result.ref      # 参考结果
└── README.md       # 用例说明（可选）
```

**INPUT 文件模板**:

```bash
INPUT_PARAMETERS
#                    # 注释行
calculation         scf
ecutwfc             50
scf_nmax            100
scf_thr             1.0e-6
mixing_beta         0.3
```

**result.ref 文件模板**:

```bash
# 参考结果
# 格式: 关键词 值 允许误差
etot -15.8445 1e-5
fermi 0.253 1e-4
scf_steps 10 5
```

### 2.3 测试用例设计原则

**原则 1: 最小化原则**

```
测试用例应该尽可能小，能验证目标功能即可。

好: 2 原子 Si 晶胞，测试 SCF
不好: 100 原子体系测试 SCF（太大）
```

**原则 2: 覆盖边界条件**

```bash
# 边界条件测试
test/
├── 101_SCF_Si/           # 标准 SCF
├── 102_SCF_Fe_nspin2/    # 自旋极化
├── 103_SCF_Cu_metal/     # 金属体系
└── 104_SCF_O2_molecule/  # 分子体系
```

**原则 3: 覆盖计算类型**

```bash
# 计算类型覆盖
├── 1xx_SCF/              # SCF 计算
├── 2xx_Relax/            # 结构优化
├── 3xx_CellRelax/        # 晶胞优化
├── 4xx_NSCF/             # NSCF/能带
└── 5xx_DOS/              # 态密度
```

---

## 三、测试运行脚本

### 3.1 主运行脚本

```bash
#!/bin/bash
# Autotest.sh - ABACUS 集成测试主脚本

set -e

# 默认参数
NP=4
CASE_FILE="CASES.txt"
ABACUS_BIN="./abacus"
TIMEOUT=3600

# 解析命令行参数
while getopts "n:f:t:s:" opt; do
    case $opt in
        n) NP=$OPTARG ;;
        f) CASE_FILE=$OPTARG ;;
        t) TIMEOUT=$OPTARG ;;
        s) SANITIZER=$OPTARG ;;
        *) echo "Usage: $0 [-n np] [-f cases_file] [-t timeout] [-s sanitizer]"
           exit 1 ;;
    esac
done

# 测试结果统计
PASS=0
FAIL=0
SKIP=0

# 运行测试
run_test() {
    local case=$1
    local case_dir="integrate/$case"
    
    echo "=========================================="
    echo "Testing: $case"
    echo "=========================================="
    
    # 检查用例存在
    if [ ! -d "$case_dir" ]; then
        echo "SKIP: Case directory not found"
        ((SKIP++))
        return
    fi
    
    # 进入测试目录
    cd "$case_dir"
    
    # 清理旧结果
    rm -rf OUT.ABACUS *.log
    
    # 运行 ABACUS
    timeout $TIMEOUT mpirun -np $NP $ABACUS_BIN > output.log 2>&1
    local exit_code=$?
    
    # 检查运行状态
    if [ $exit_code -eq 124 ]; then
        echo "FAIL: Timeout after ${TIMEOUT}s"
        ((FAIL++))
        cd - > /dev/null
        return
    elif [ $exit_code -ne 0 ]; then
        echo "FAIL: ABACUS exited with code $exit_code"
        ((FAIL++))
        cd - > /dev/null
        return
    fi
    
    # 检查结果
    if [ -f "result.ref" ]; then
        python3 ../check_result.py output.log result.ref
        if [ $? -eq 0 ]; then
            echo "PASS"
            ((PASS++))
        else
            echo "FAIL: Result mismatch"
            ((FAIL++))
        fi
    else
        echo "PASS (no result check)"
        ((PASS++))
    fi
    
    cd - > /dev/null
}

# 读取测试列表并运行
while IFS= read -r case; do
    # 跳过注释和空行
    [[ "$case" =~ ^#.*$ ]] && continue
    [[ -z "$case" ]] && continue
    
    run_test "$case"
done < "$CASE_FILE"

# 输出统计
echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo "PASS: $PASS"
echo "FAIL: $FAIL"
echo "SKIP: $SKIP"
echo "Total: $((PASS + FAIL + SKIP))"
echo "=========================================="

# 返回状态
if [ $FAIL -gt 0 ]; then
    exit 1
fi
```

### 3.2 结果检查脚本

```python
#!/usr/bin/env python3
# check_result.py

import re
import sys
import numpy as np

def parse_log(log_file):
    """解析 ABACUS 输出日志"""
    
    with open(log_file) as f:
        content = f.read()
    
    results = {}
    
    # 总能量
    match = re.search(r'E_tot\s*=\s*([\d\.\-e+]+)', content)
    if match:
        results['etot'] = float(match.group(1))
    
    # 费米能级
    match = re.search(r'Fermi energy.*?=\s*([\d\.\-e+]+)\s*eV', content)
    if match:
        results['fermi'] = float(match.group(1))
    
    # SCF 迭代次数
    scf_count = content.count('SCF iteration')
    results['scf_steps'] = scf_count
    
    # 力
    forces = re.findall(r'TOTAL-FORCE.*?(\d+)\s+([\d\.\-e+]+)\s+([\d\.\-e+]+)\s+([\d\.\-e+]+)', content, re.DOTALL)
    if forces:
        results['max_force'] = max(abs(float(f[1])) for f in forces)
    
    # 能量分量
    match = re.search(r'E_kinetic\s*=\s*([\d\.\-e+]+)', content)
    if match:
        results['ekinetic'] = float(match.group(1))
    
    return results

def parse_ref(ref_file):
    """解析参考结果文件"""
    
    refs = {}
    
    with open(ref_file) as f:
        for line in f:
            # 跳过注释和空行
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            parts = line.split()
            if len(parts) >= 2:
                key = parts[0]
                value = float(parts[1])
                tolerance = float(parts[2]) if len(parts) > 2 else 1e-6
                refs[key] = {'value': value, 'tolerance': tolerance}
    
    return refs

def check_results(log_file, ref_file):
    """检查结果是否符合参考值"""
    
    results = parse_log(log_file)
    refs = parse_ref(ref_file)
    
    all_pass = True
    errors = []
    
    for key, ref in refs.items():
        if key not in results:
            errors.append(f"  {key}: MISSING (expected {ref['value']})")
            all_pass = False
            continue
        
        actual = results[key]
        expected = ref['value']
        tolerance = ref['tolerance']
        
        diff = abs(actual - expected)
        
        if diff > tolerance:
            errors.append(f"  {key}: FAIL")
            errors.append(f"    Expected: {expected}")
            errors.append(f"    Actual:   {actual}")
            errors.append(f"    Diff:     {diff} (tolerance: {tolerance})")
            all_pass = False
        else:
            print(f"  {key}: PASS (diff={diff:.2e})")
    
    if not all_pass:
        print("\nResult mismatch:")
        for error in errors:
            print(error)
    
    return all_pass

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: check_result.py <log_file> <ref_file>")
        sys.exit(1)
    
    success = check_results(sys.argv[1], sys.argv[2])
    sys.exit(0 if success else 1)
```

---

## 四、测试用例清单

### 4.1 标准 CPU 测试

```
# CASES.txt - 标准 CPU 测试用例

# SCF 计算
101_SCF_Si
102_SCF_Fe_nspin2
103_SCF_Cu_metal
104_SCF_O2_molecule

# 结构优化
201_Relax_Si
202_Relax_Fe_magnetic
203_Relax_Al

# 晶胞优化
301_CellRelax_Al
302_CellRelax_Si

# 能带计算
401_Band_Si
402_Band_Fe

# DOS 计算
501_DOS_Si
502_DOS_Fe

# 特殊功能
601_DFTU_Fe
602_DeePKS_test
```

### 4.2 GPU 测试

```
# CASES_GPU.txt

# GPU SCF
701_GPU_SCF_Si
702_GPU_SCF_Fe
703_GPU_Relax_Si

# GPU 性能对比
751_GPU_Perf_Si64
752_GPU_Perf_Si512
```

---

## 五、CI 配置

### 5.1 GitHub Actions

```yaml
# .github/workflows/integrate_test.yml
name: Integration Test

on:
  push:
    branches: [main, develop]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        np: [1, 2, 4]
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Build
        run: |
          cmake -B build -DBUILD_TESTING=ON
          cmake --build build -j4
      
      - name: Run Tests
        run: |
          cd tests
          bash Autotest.sh -n ${{ matrix.np }} -f CASES.txt
      
      - name: Upload Results
        if: failure()
        uses: actions/upload-artifact@v3
        with:
          name: test-results-np${{ matrix.np }}
          path: tests/integrate/*/output.log
```

### 5.2 测试矩阵

```yaml
strategy:
  matrix:
    include:
      # CPU 测试
      - name: CPU-NP1
        np: 1
        cases: CASES.txt
        
      - name: CPU-NP4
        np: 4
        cases: CASES.txt
      
      # GPU 测试
      - name: GPU
        np: 4
        cases: CASES_GPU.txt
        gpu: true
      
      # 覆盖率测试
      - name: Coverage
        np: 2
        cases: CASES_COVERAGE.txt
        coverage: true
```

---

## 六、测试维护

### 6.1 添加新测试用例

```bash
# 1. 创建测试目录
mkdir -p tests/integrate/XXX_Description

# 2. 准备输入文件
cp template/* tests/integrate/XXX_Description/

# 3. 编辑输入文件
# INPUT, KPT, STRU

# 4. 运行并生成参考结果
cd tests/integrate/XXX_Description
mpirun -np 4 abacus > output.log
python3 ../extract_result.py output.log > result.ref

# 5. 添加到测试列表
echo "XXX_Description" >> CASES.txt

# 6. 提交
git add tests/integrate/XXX_Description
git commit -m "test: add XXX test case"
```

### 6.2 更新参考结果

```bash
# 当参考结果需要更新时
cd tests/integrate/XXX_Description
mpirun -np 4 abacus > output.log
python3 ../extract_result.py output.log > result.ref

# 验证
python3 ../check_result.py output.log result.ref

# 提交
git commit -m "test: update reference for XXX"
```

### 6.3 调试失败用例

```bash
# 详细输出
cd tests/integrate/XXX_Description
mpirun -np 4 abacus 2>&1 | tee debug.log

# 单进程调试
mpirun -np 1 abacus

# 检查中间文件
ls OUT.ABACUS/
```

---

## 来源

> **置信度**: GUIDE
> **分类**: 开发指南

---


*Created: 2026-04-07*
*Purpose: Integration testing guide for ABACUS*