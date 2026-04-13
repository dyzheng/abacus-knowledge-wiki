# ABACUS v3.9.0.17 主要更新列表

> **日期**: 2025/10/29
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/qJBmhLEnUFNskpstROQLHA
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年10月27日发布了 v3.9.0.17 版本。本次更新在10月13日发布的 v3.9.0.16 基础上，汇集了来自13位开发者的26个 commits，包含新特性、Bug 修复、代码重构、测试与文档五大类更新。ABACUS v3.9.0.17版本带来的重要更新1.集成了 NEP 神经进化势求解器      本次更新成功将 NEP (Neuroevolution Potential) 作为一种新的求解器集成到 ABACUS 中。NEP 是一种高效的机器学习势，此次集成极大地扩展了 ABACUS 的模拟能力，使其能够利用高精度的机器学习势进行更大规模、更长时间尺度的材料模拟计算，为结合第一性原理精度与机器学习效率的研究提供了强大的工具。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/66032.增强了TD-OFDFT 的功能在先前版本实现 TD-OFDFT 的基础上，本次更新为其添加了电流依赖势。这一改进对于更精确地模拟磁场下的电子动力学和输运性质至关重要，进一步完善了 TD-OFDFT 在非平衡态物理问题中的应用。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/pull/65933.完善了安装工具链本次更新发布全面重构的202503版本工具链。新版安装工具链功能更加完善，对系统环境的识别更加充分，各项依赖均有新旧两个版本供用户选择，界面清晰美观，预计将为用户提供更舒适便捷的安装体验。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/pull/66154.核心代码架构持续优化与重构

本次更新进行了大规模的重构工作，核心聚焦于提升代码的清晰度、可维护性和扩展性。主要工作包括：将 LapackConnector 从类重构为命名空间，简化了 ESolver 的逻辑结构，将电荷混合等模块化代码移至独立模块，并彻底清理了旧的 gint 模块代码。这些改动为未来的功能开发和性能优化奠定了坚实的基础。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.16...v3.9.0.1701 新特性为 TD-OFDFT 添加了电流依赖势。（贡献者 @lyb9812 PR #6593）将NEP作为求解器集成，接入ABACUS。（贡献者 @MoseyQAQ PR #6603）工具链202503版本更新。（贡献者 @QuantumMisaka PR #6615）在 blas_connector 中添加了浮点数拷贝函数。（贡献者 @Critsium-xy PR #6625）02 Bug修复更新update_cell.cpp 以避免数值精度误差问题。（贡献者  @ZhouXY-PKU PR #6594）修复了E_bandgap 的输出问题。（贡献者 @sunliang98 PR #6590）修复了DiagoIterAssist::diag_subspace 中不匹配的计时器计数。（贡献者 @Cstandardlib PR #6598）修复了 k 点和能带并行计算下的cal_bandgap 问题。（贡献者 @sunliang98 PR #6602）修复了工具链中elpa-gpu 的安装问题。（贡献者 @QuantumMisaka PR #6632）修复了 AOCL 链接问题及其他 ver-202503 补丁。（贡献者 @QuantumMisaka PR #6623）修复了DeePKS 在使用MPI 时的一个输出错误。（贡献者  @ErjieWu PR #6626）修复了 relax_method 参数错误。（贡献者 @19hello PR #6605）03 代码重构使用命名空间代替类来实现LapackConnector。（贡献者 @Cstandardlib PR #6581）在esolver_ks_pw 中为psi 添加了接口。（贡献者 @mohanchen PR #6599）删除了ESolver中的update_pot()。（贡献者 @mohanchen PR #6614）重构ESolver：将电荷混合代码移至 module_charge。（贡献者 @mohanchen PR #6616）移除 BFGS 中的 vector 和 const number。（贡献者 @19hello PR #6613）更新 esolver_ks.cpp 中 pw_wfc 的初始化，同时删除了一些旧的 gint 代码，E_bandgap 已更改为 E_gap(k)，struct efermi 已更改为 Efermi。（贡献者  @mohanchen PR #6617）统一LAPACK 的标准/广义特征值驱动程序。（贡献者 @Cstandardlib PR #6610）将 Exx_Abfs::Abfs_Index 移至 Element_Basis_Index。（贡献者 @linpeize PR #6622）更新ESolver 的psi 并删除部分gint 代码。（贡献者   @mohanchen PR #6619）删除旧的 gint 模块代码。（贡献者  @dzzz2001 PR #6635）04 测试修改 BFGS 测试代码。（贡献者 @19hello PR #6575）修复用于测试deepks_bandgap>1 的脚本。（贡献者 @ErjieWu PR #6604）05 文档更新dft_functional 的相关文档。（贡献者 @ahxbcn PR #6591）06 新贡献者感谢@MoseyQAQ 在 #6603 做出的首次贡献！感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。07 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/qJBmhLEnUFNskpstROQLHA*
