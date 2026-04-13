# ABACUS 文档规范与教程模板

> 文档风格、教程结构与更新流程

---

## 一、文档风格规范

### 1.1 格式规范

**Markdown 格式**:

```markdown
# 一级标题（文档标题）

> 一句话概述文档目的

---

## 二级标题（主要章节）

### 三级标题（子章节）

**加粗** 用于强调
*斜体* 用于术语
`代码` 用于命令/参数

- 无序列表项 1
- 无序列表项 2

1. 有序列表项 1
2. 有序列表项 2

| 表头 1 | 表头 2 |
|--------|--------|
| 内容 1 | 内容 2 |

```bash
# 代码块
command --option value
```

> **注意**: 重要提示使用引用块

**公式**（使用 LaTeX）:

$$E = mc^2$$
```

### 1.2 术语统一

| 术语 | 英文 | 说明 |
|------|------|------|
| **密度泛函理论** | DFT | Density Functional Theory |
| **局域原子轨道** | LCAO | Linear Combination of Atomic Orbitals |
| **平面波** | PW | Plane Wave |
| **自洽场** | SCF | Self-Consistent Field |
| **能带** | Band | 电子能带结构 |
| **态密度** | DOS | Density of States |
| **电荷密度** | Charge Density | 电子密度分布 |
| **截断能** | Cutoff Energy | ecutwfc |
| **赝势** | Pseudopotential | 原子核有效势 |

### 1.3 单位规范

| 物理量 | 单位 | ABACUS 默认 |
|--------|------|-------------|
| **能量** | Ry (Rydberg) | 1 Ry = 13.6057 eV |
| **长度** | Bohr | 1 Bohr = 0.529 Å |
| **力** | eV/Å | 用户常用 |
| **应力** | kBar | 1 kBar = 0.1 GPa |

**换算函数**:

```cpp
// module_base/atom_infor.h
const double Bohr_to_Angstrom = 0.529177;
const double Ry_to_eV = 13.6058;
```

---

## 二、教程模板

### 2.1 基础教程模板

```markdown
# [功能名称] 教程

> 简要描述这个功能/计算类型

---

## 前置条件

列出学习本教程前需要了解的内容：

- [ ] ABACUS 基础使用
- [ ] [相关教程链接](link)

---

## 目标

完成本教程后，你将能够：

- 目标 1
- 目标 2
- 目标 3

---

## 理论背景

简要介绍物理原理（可选）：

$$
公式（如果需要）
$$

---

## 输入文件准备

### STRU 文件

```bash
ATOMIC_SPECIES
Si 28.086 Si.upf

LATTICE_CONSTANT
10.2

LATTICE_VECTORS
1.0 0.0 0.0
0.0 1.0 0.0
0.0 0.0 1.0

ATOMIC_POSITIONS
Direct
Si
0.0
2
0.00 0.00 0.00 0 0 0
0.25 0.25 0.25 0 0 0
```

### INPUT 文件

```bash
INPUT_PARAMETERS
# 参数说明
calculation       scf
ecutwfc           50
```

### KPT 文件

```bash
K_POINTS
0
Gamma
4 4 4 0 0 0
```

---

## 运行计算

```bash
# 运行命令
mpirun -np 4 abacus

# 预期输出
```

---

## 结果分析

### 输出文件

| 文件 | 内容 |
|------|------|
| `running_scf.log` | SCF 过程日志 |
| `OUT.ABACUS/` | 输出数据 |

### 关键结果

```
从日志中提取关键结果示例
```

### 常见问题

**问题 1**: [问题描述]
- 原因: [原因分析]
- 解决方案: [解决方法]

---

## 进阶内容

链接到更高级的教程或文档。

---

## 参考资料

- [ABACUS 官方文档](link)
- [相关论文](link)

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: YYYY-MM-DD*
*Author: XXX*
```

### 2.2 计算类型教程模板

```markdown
# [计算类型] 计算教程

> 如：结构优化、能带计算、DOS 计算等

---

## 适用场景

描述什么情况下使用这种计算类型。

---

## 参数要点

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| param1 | value1 | 说明1 |
| param2 | value2 | 说明2 |

---

## 完整示例

### 1. SCF 计算

首先进行 SCF 计算获得收敛的电荷密度。

```bash
# INPUT
calculation       scf
```

### 2. [计算类型] 计算

```bash
# INPUT
calculation       [type]
# 其他参数
```

### 3. 结果分析

---

## 与其他计算的关联

```
SCF → [本计算] → 下游计算
```

---

## 参考资料
```

### 2.3 功能模块教程模板

```markdown
# [模块名] 使用教程

> 如：DFT+U、DeePKS、PAW 等

---

## 功能概述

简要描述这个功能解决什么问题。

---

## 何时使用

- 场景 1
- 场景 2

---

## 编译选项

```bash
cmake -B build -DENABLE_XXX=ON
```

---

## 参数设置

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| param1 | type1 | default1 | 说明1 |

---

## 完整示例

### 输入文件

### 运行命令

### 结果分析

---

## 验证计算

如何验证结果是否正确。

---

## 常见问题

### 问题 1

**症状**: ...

**原因**: ...

**解决方案**: ...

---

## 参考资料

- [论文引用]
- [官方文档]
```

---

## 三、文档更新流程

### 3.1 版本同步

```bash
# 检查文档是否需要更新
scripts/check_docs_version.sh

# 输出：
# docs/input_parameters.md: 需要更新（v3.0.0 新增 ecutrho 参数）
# docs/lcao.md: 已是最新
```

### 3.2 更新检查清单

```
□ 新增参数是否已添加到参数文档？
□ 默认值变化是否已更新？
□ 新增功能是否已添加教程？
□ API 变化是否已更新？
□ 示例代码是否可运行？
□ 参考链接是否有效？
```

### 3.3 文档审核流程

```
1. 开发者提交 PR
   ↓
2. CI 自动检查
   - 格式检查
   - 链接检查
   - 示例代码运行
   ↓
3. 文档审核
   - 技术准确性
   - 完整性
   - 易读性
   ↓
4. 合并到主分支
   ↓
5. 发布到文档网站
```

### 3.4 自动化检查脚本

```python
#!/usr/bin/env python3
# check_docs.py

import re
import sys
from pathlib import Path

def check_input_parameters(doc_file, source_file):
    """检查参数文档是否覆盖所有参数"""
    
    # 从源码提取参数列表
    with open(source_file) as f:
        source_content = f.read()
    
    source_params = set(re.findall(r'option\("(\w+)"', source_content))
    
    # 从文档提取已记录参数
    with open(doc_file) as f:
        doc_content = f.read()
    
    doc_params = set(re.findall(r'\*\*`(\w+)`\*\*', doc_content))
    
    # 对比
    missing = source_params - doc_params
    
    if missing:
        print(f"❌ 缺少参数文档: {missing}")
        return False
    
    print(f"✅ 参数文档完整 ({len(doc_params)} 个参数)")
    return True

def check_code_examples(doc_file):
    """检查示例代码是否可运行"""
    
    with open(doc_file) as f:
        content = f.read()
    
    # 提取代码块
    code_blocks = re.findall(r'```bash\n(.*?)```', content, re.DOTALL)
    
    for i, code in enumerate(code_blocks):
        # 简单检查
        if 'abacus' in code and 'mpirun' not in code:
            print(f"⚠️  示例 {i+1} 可能缺少 mpirun")
    
    return True

def check_links(doc_file):
    """检查链接是否有效"""
    
    with open(doc_file) as f:
        content = f.read()
    
    links = re.findall(r'\[.*?\]\((.*?)\)', content)
    
    # 过滤内部链接
    external_links = [l for l in links if l.startswith('http')]
    
    import urllib.request
    broken = []
    
    for link in external_links:
        try:
            urllib.request.urlopen(link, timeout=5)
        except:
            broken.append(link)
    
    if broken:
        print(f"❌ 无效链接: {broken}")
        return False
    
    print(f"✅ 所有链接有效 ({len(external_links)} 个)")
    return True

if __name__ == '__main__':
    docs_dir = Path('docs')
    
    all_pass = True
    
    for doc_file in docs_dir.glob('**/*.md'):
        print(f"\n检查: {doc_file}")
        
        all_pass &= check_code_examples(doc_file)
        all_pass &= check_links(doc_file)
    
    sys.exit(0 if all_pass else 1)
```

---

## 四、ABACUS 文档结构

```
docs/
├── index.md                 # 首页
├── getting-started/
│   ├── installation.md      # 安装指南
│   ├── quick-start.md       # 快速开始
│   └── input-files.md       # 输入文件
│
├── user-guide/
│   ├── scf.md              # SCF 计算
│   ├── relax.md            # 结构优化
│   ├── band.md             # 能带计算
│   ├── dos.md              # 态密度
│   └── ...
│
├── advanced/
│   ├── dft+u.md            # DFT+U
│   ├── deepks.md           # DeePKS
│   ├── paw.md              # PAW
│   └── ...
│
├── developer/
│   ├── coding-style.md     # 代码风格
│   ├── testing.md          # 测试指南
│   └── contributing.md     # 贡献指南
│
└── reference/
    ├── parameters.md        # 参数完整列表
    ├── units.md            # 单位说明
    └── faq.md              # 常见问题
```

---

## 五、文档质量标准

### 5.1 可读性

| 指标 | 标准 |
|------|------|
| **标题层级** | 不超过 4 级 |
| **段落长度** | < 5 行 |
| **代码示例** | 每个关键步骤都有示例 |
| **图表** | 复杂概念配图说明 |

### 5.2 完整性

| 内容 | 要求 |
|------|------|
| **前置条件** | 明确列出 |
| **参数说明** | 默认值、范围、推荐值 |
| **示例** | 完整可运行 |
| **错误处理** | 常见错误及解决方案 |

### 5.3 准确性

| 检查项 | 频率 |
|--------|------|
| **参数默认值** | 每个版本 |
| **命令格式** | 每次更新 |
| **链接有效性** | 每周 |
| **示例运行** | 每次 PR |

---

## 来源

> **置信度**: INFERRED (0.8)

---


*Created: 2026-04-07*
*Purpose: Documentation standards and templates*