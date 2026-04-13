# abacus-source-read-input-item-elec-stru

> 电子结构参数读取模块

---

## 文件位置

`source/module_io/read_input_item_elec_stru.cpp`

---

## 功能概述

该文件负责读取和验证电子结构相关的 INPUT 参数：

- `ks_solver`: 哈密顿求解器选择
- `basis_type`: 基组类型
- `nspin`: 自旋设置
- `smearing_method`: 展宽方法
- `smearing_sigma`: 展宽参数
- `mixing_type`: 混合方法
- `mixing_beta`: 混合参数
- `mixing_ndim`: 混合历史维度

---

## 关键参数定义

### nspin (L308-323)

```cpp
{
    Input_Item item("nspin");
    item.annotation = "1: single spin; 2: up and down spin; 4: noncollinear spin";
    read_sync_int(input.nspin);
    item.reset_value = [](const Input_Item& item, Parameter& para) {
        if (para.input.noncolin || para.input.lspinorb)
        {
            para.input.nspin = 4;
        }
    };
    item.check_value = [](const Input_Item& item, const Parameter& para) {
        if (para.input.nspin != 1 && para.input.nspin != 2 && para.input.nspin != 4)
        {
            ModuleBase::WARNING_QUIT("ReadInput", "nspin should be 1, 2 or 4.");
        }
    };
}
```

### mixing_beta (L380-397)

```cpp
{
    Input_Item item("mixing_beta");
    item.annotation = "mixing parameter: 0 means no new charge";
    read_sync_double(input.mixing_beta);
    item.reset_value = [](const Input_Item& item, Parameter& para) {
        if (para.input.mixing_beta < 0.0)
        {
            if (para.input.nspin == 1)
            {
                para.input.mixing_beta = 0.8;
            }
            else if (para.input.nspin == 2)
            {
                para.input.mixing_beta = 0.4;
                para.input.mixing_beta_mag = 1.6;
                para.input.mixing_gg0_mag = 0.0;
            }
            else if (para.input.nspin == 4)
            {
                para.input.mixing_beta = 0.4;
                para.input.mixing_beta_mag = 1.6;
                para.input.mixing_gg0_mag = 0.0;
            }
        }
    };
}
```

### smearing_method (L360-373)

```cpp
{
    Input_Item item("smearing_method");
    item.annotation = "type of smearing_method: gauss; fd; fixed; mp; mp2; mv";
    read_sync_string(input.smearing_method);
    item.check_value = [](const Input_Item& item, const Parameter& para) {
        const std::vector<std::string> methods = {"gauss", "gaussian", 
                                                  "fd", "fermi-dirac",
                                                  "fixed",
                                                  "mp", "mp2", "mp3"
                                                  "marzari-vanderbilt", "cold", "mv"};
        // 检查是否在列表中
    };
}
```

---

## 相关参数页面

- [[extracted/parameters/nspin]]]
- [[extracted/parameters/mixing_beta]]]
- [[smearing_method]]
- [[smearing_sigma]]
- [[ks_solver]]
- [[basis_type]]

---

## 行数统计

- 总行数：约 700 行
- 参数定义：约 30 个参数

---

## 来源

> **置信度**: GUIDE
> **分类**: 通用

---


*Created: 2026-04-07*
*Source: ABACUS source code*