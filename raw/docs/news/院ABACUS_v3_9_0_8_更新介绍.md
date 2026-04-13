# 院ABACUS v3.9.0.8 更新介绍

> **日期**: 2025/06/24
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/ChUM9h5LMLd-4-LsuSTmCw
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 6 月 24 日发布了 v3.9.0.8 版本。本次更新在 6 月 9 日发布的 v3.9.0.7 基础上，汇集了来自 14 位开发者的 27 个 commits（PR 的标签从 #6253 到 #6320），包含新特性、Bug 修复、代码重构以及测试改进四大类更新。ABACUS v3.9.0.8版本带来的重要更新1.新增交换关联泛函的通用参数化功能，支持用户自定义泛函参数；通过新增xc_exch_ext和xc_corr_ext参数，用户可以为交换关联泛函进行自定义参数化。例如，用户现在可以通过指定 PBE0 泛函的形式，更改其参数 "b" 来调节 Hartree-Fock 成分比例，实现 PBE0-1/3、PBE38 等泛函。2.新增输出交换关联泛函的各阶导数功能；基于Libxc，可计算并输出在实空间格点下，交换关联xc项对密度与密度梯度的0~4阶导数。用户可通过输入参数 out_xc_r 开启该功能并控制输出阶数。3.重构代码中输出控制逻辑，实现离子步输出间隔的统一管理；通过重构out_interval参数的控制逻辑，现在可以统一管理如电荷密度、局域势、静电势、Mulliken 布居等各类输出信息的离子步间隔步数，提高了代码的可维护性。4.更改杂化泛函相关的输入参数；将输入参数中，杂化泛函库伦势的具体形式改为由 exx_fock_alpha 、exx_erfc_alpha 、exx_erfc_omega 共同控制，为后续更通用的泛函形式做准备。当用户通过 dft_functional 指定常规泛函如 HF、PBE0、B3LYP、HSE、SCAN0 时，无需自行修改以上三个参数。删除输入参数中已被废弃的exx_schwarz_threshold、exx_cauchy_threshold、exx_cauchy_force_threshold、exx_cauchy_stress_threshold、exx_distribute_type。5.完善杂化泛函 EXX 模块的文件检查机制，增强非自洽计算的稳定性；在 HSE 等杂化泛函的非自洽计算（NSCF）中增加了HexxR文件的完整性检查，同时添加了 MPI 进程数一致性的提示信息。确保 SCF 和 NSCF 计算使用相同的 MPI 进程数，避免因文件不完整导致的计算错误。6.结构优化 relax 模块重构与功能增强。合并module_relax/relax_new与module_relax/relax_old中的算法与测试算例。同时，在传统 BFGS 优化（bfgs_trad）过程中新增几何结构信息输出，方便用户监控优化过程和分析结果。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.801 新特性为nonlocal_pw计算新增Mt_Gemm矩阵乘法优化（PR #6253，代码贡献者 @A-006）实现交换关联泛函的通用参数化功能（PR #6270，代码贡献者 @kirk0830）
添加复数 erf 函数族支持，为范围分离杂化（RSH）泛函做准备（PR #6301，代码贡献者 @1041176461）
新增 EXX 模块的 NSCF 文件检查功能（PR #6288，代码贡献者 @linpeize）添加write_libxc_r功能（PR #6293，代码贡献者 @linpeize）合并module_relax/relax_new与module_relax/relax_old中的算法与测试算例（PR #6303，代码贡献者 @19hello）在bfgs_trad优化过程中输出几何结构信息（PR #6314，代码贡献者 @lanshuyue）02 Bug修复修复out_mat_dh功能中的 bug（PR #6283，代码贡献者 @dzzz2001）03 代码重构重构代码中的输出间隔控制逻辑，实现离子步输出间隔的统一管理（PR #6272，代码贡献者 @mohanchen）重构get_s命令及相关描述，统一 DOS 输出文件名格式，out_dm更名为out_dmk，out_dm1更名为out_dmr（PR #6278，代码贡献者 @mohanchen）将 DeePKS 输出信息从屏幕移至日志文件（PR #6281，代码贡献者 @ErjieWu）用ENABLE_MLALGO宏替换原来的ENABLE_DEEPKS和ENABLE_MLKEDF（PR #6271，代码贡献者 @haozhihan）将机器学习动能泛函描述符的计算和输出迁移到module_io（PR #6287，代码贡献者 @sunliang98）优化 DeePKS 中的检查函数（PR #6285，代码贡献者 @ErjieWu）优化K_Vectors的代码结构（PR #6263，代码贡献者 @Flying-dragon-boxing）大量更新 ABACUS 中的 examples 示例文件（PR #6291，代码贡献者 @mohanchen）将main.cpp, driver.h, driver.cpp, driver_run.cpp, version.h迁移到source_main文件夹下（PR #6290，代码贡献者 @Critsium-xy）重构交换关联泛函库仑势参数系统，新增Coulomb_Type枚举类替代原有的Ccp_Type，支持更灵活的库仑势类型定义（PR #6295，代码贡献者 @linpeize）更新能带分解电荷密度（partial charge）的输出文件名（PR #6299，代码贡献者 @mohanchen）重命名module_esolver为source_esolver（PR #6300，代码贡献者 @Critsium-xy）重命名module_hsolver为source_hsolver（PR #6305，代码贡献者 @Critsium-xy）重构库仑矩阵构建（CCP）参数框架，突破原有双中心积分方法的限制（PR #6307，代码贡献者 @1041176461）重命名module_base为source_base（PR #6311，代码贡献者 @Critsium-xy）将输入关键词force_thr_ev2更名为force_zero_out以提高可理解性（PR #6313，代码贡献者 @kirk0830）移除已弃用的杂化泛函模块的输入参数（PR #6317，代码贡献者 @linpeize）04 测试改进新增版本检查工作流，验证version.h中的代码版本号与发布标签是否匹配（PR #6273，代码贡献者 @sunliang98）新贡献者 @lanshuyue 在 PR #6314 中做出了首次贡献！感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/ChUM9h5LMLd-4-LsuSTmCw*
