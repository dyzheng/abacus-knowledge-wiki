# module_io

> ABACUS 输入输出模块

---

## 基本信息

| 属性 | 值 |
|------|-----|
| **路径** | source/module_io/ |
| **功能** | 处理所有输入输出操作 |
| **重要性** | ⭐⭐⭐⭐⭐ |

---

## 核心文件

| 文件 | 功能 |
|------|------|
| **input_conv.cpp** | INPUT 文件读取和参数转换 |
| **cal_dos.cpp** | DOS 计算 |
| **nscf_band.cpp** | 能带计算 |
| **cif_io.cpp** | CIF 文件读写 |
| **binstream.cpp** | 二进制流操作 |

---

## 关键功能

### INPUT 读取（input_conv.cpp）

```cpp
// 读取 INPUT 文件并设置参数
void Input_Conv::Convert(const std::string& fn, Input_para& input)
```

**参数转换逻辑**：
1. 解析 INPUT 文件格式（键值对）
2. 类型转换（string → int/float/bool）
3. 参数验证（范围检查）
4. 默认值处理

### 输出文件

| 文件 | 功能 |
|------|------|
| **OUT.ABACUS** | 主输出文件 |
| **running_scf.log** | SCF 运行日志 |
| **running_relax.log** | 弛豫运行日志 |
| **SPIN*_CHG** | 自旋电荷密度 |
| **BAND.dat** | 能带数据 |
| **DOS** | 态密度 |

---

## INPUT 文件格式

```
INPUT_PARAMETERS
#Parameters (1.General)
suffix                  Fe2O3
calculation             relax
ecutwfc                 60

#Parameters (2.Iteration)
scf_nmax                100
scf_thr                 1.0e-6
```

**解析规则**：
- `#` 开头为注释
- 每行一个参数：`key  value`
- 参数分组用 `#Parameters (N.GroupName)`

---

## 错误处理

当参数不合法时，输出错误信息：

```cpp
// 示例：ecutwfc 检查
if (ecutwfc <= 0) {
    WARNING("ecutwfc must be positive");
}
```

---

## 与其他模块的关系

```
module_io
    ↓ 读取 INPUT
module_parameter (存储参数)
    ↓ 提供参数
module_esolver (执行计算)
    ↓ 输出结果
module_io (写入输出)
```

---

## 源码位置

- **INPUT 读取**: `source/module_io/input_conv.cpp`
- **参数定义**: `source/module_parameter/input_parameter.h`

---

## 关联 wiki 页面

- [[abacus-module-parameter]] - 参数定义模块
- [[abacus-docs-input-main]] - 官方 INPUT 文档

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-06*
*Source: abacus-develop/source/module_io/*