# ABACUS v3.9.0.10 更新介绍

> **日期**: 2025/07/27
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/JX5P78t1Lql5AAm1WREN4g
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 7 月 20 日发布了 v3.9.0.10 版本。本次更新在 7 月 8 日发布的 v3.9.0.9 基础上，汇集了来自 13 位开发者的 21 个 commits，包含新特性、Bug 修复、代码重构、性能优化四大类更新。ABACUS v3.9.0.10版本带来的重要更新1.修复由新gint模块引入的内存泄漏问题新gint模块拷贝而非引用传递导致HContainer资源重复持有，引发未释放内存泄漏。由于Hcontainer类所占的内存空间较大，因此添加HContainer的拷贝禁用设计operator= delete，从而消除类似错误再次发生的可能。2.实现混合规范实时含时密度泛函理论（TDDFT）方法实现了混合规范实时TDDFT方法，为周期体系提供更快更可靠的结果。通过分离电子传播和离子步骤，静态计算加速30%-200%。同时支持速度规范和混合规范的重启计算以及自旋轨道耦合（SOC）与RT-TDDFT的联合计算。3.支持LCAO基组下cal_force_cc的GPU版本旧版本代码在LCAO基组下，设置计算设备类型为GPU时。cal_force_cc 函数在依然使用CPU计算设备，因此修改计算逻辑：当计算设备类型设为 GPU 时，cal_force_cc函数会调用其 GPU 实现版本，而非使用 CPU 版本。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.9...v3.9.0.1001 新特性实现Xu-Wang-Ma动能泛函 (Xu-Wang-Ma KEDF)。（PR #6359，来自@sunliang98）当 kpar > 1 时，在运行日志中打印所有 k 点的特征值。（PR #6367，来自@lanshuyue）
上传混合规范rt-TDDFT（Hybrid gauge rt-TDDFT）实现。（PR #6369，来自@ESROAMER）支持 EXX PW 计算中库仑参数 (coulomb_param) 的线性组合。（PR #6371，来自@Flying-dragon-boxing）添加 use sw 选项并修复浮点计算异常。（PR #6372，来自@A-006）支持输出对称操作 (symm_ops) 的矩阵表示（PR #6390，来自@kirk0830）支持device=gpu时输出实空间波函数和部分电荷密度。（PR #6391，来自@AsTonyshment）02 Bug修复修复新gint模块引入的内存泄漏问题。（PR #6375，来自@dzzz2001）修复几何弛豫后的输出问题。（PR #6395，来自@mohanchen）03 代码重构将module_parameter 移至source_io 并重整 source_lcao目录结构。（PR #6358，来自@Critsium-xy）重构LRI_CV中的初始化方案。（PR #6363，来自@1041176461）从ESolver类中移除冗余的Input_para。（PR #6370，来自@sunliang98）重构Exx_Opt_Orb模块。（PR #6378，来自@linpeize）优化 RT-TDDFT 偶极矩输出格式。（PR #6393，来自@AsTonyshment）将grid、genelpa重命名为module_grid、module_genelpa。（PR #6386，来自@Critsium-xy）将module_lr移至 source_lcao，并在 source_base 中添加新文件夹 module_external。（PR #6388，来自@Critsium-xy）改进 MD 计算中应力在运行日志中的输出。（PR #6366，来自@lanshuyue）更新 RT-TDDFT 的输出格式。（PR #6381，来自@mohanchen）更新几何弛豫的输出。（PR #6387，来自@mohanchen）04 性能优化支持用GPU计算LCAO基组下的cal_force_cc。（PR #6392，来自@dzzz2001）感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/JX5P78t1Lql5AAm1WREN4g*
