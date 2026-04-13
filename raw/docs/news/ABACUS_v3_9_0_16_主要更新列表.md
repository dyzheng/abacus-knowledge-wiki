# ABACUS v3.9.0.16 主要更新列表

> **日期**: 2025/10/14
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/kH9oXNVzn5nwOM8oVmcIIQ
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年10月13日发布了 v3.9.0.16 版本。本次更新在9月29日发布的 v3.9.0.15 基础上，汇集了来自11位开发者的22个 commits，包含新特性、Bug 修复、代码重构三大类更新。ABACUS v3.9.0.16版本带来的重要更新1.完成了 TD-OFDFT 功能的实现      含时轨道自由密度泛函理论（TD-OFDFT）是一种高效的ab-initio计算方法，用于计算大型体系的电子动力学。与标准TD-DFT相比，它无论体系大小如何，都只需计算单个电子态，但它需要一个额外的含时泡利势项。非局域非绝热TD-OFDFT对金属体系具有精确性，对半导体具有半定量性。这项工作为TD-OFDFT在材料非平衡电子和电子-核动力学中的广泛应用开辟了道路。该次更新完成了 TD-OFDFT 的主要功能实现。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/65382.对DSP硬件的重新适配由于在DSP硬件上的编译测试流程较为复杂，在更新过程中合并的一些改动导致无法在DSP上正确编译运行。这次更新修复了这些问题，且适配了DSP硬件最新版本的BLAS，FFT专用数学库。3.代码可维护性全面提升本次更新进行了大量重构，全面重构并简化了核心模块ESolver的代码结构。同时重构并且合并了部分杂乱的数学接口，大幅提升了代码可维护性。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.1601 新特性适配了DSP硬件上最新版本的MTFFT，MTBLAS。（贡献者 @Critsium-xy PR #6548）实现了TD-OFDFT的主要功能。（贡献者 @lyb9812 PR #6538）为正交输入提供了子空间对角化方法。（贡献者 @Cstandardlib PR #6559）通过实时计算方案的方式优化了EXX PW的内存消耗。（贡献者 @Flying-dragon-boxing PR #6560）在Exx_Opt_Orb 类中添加了 ABFS_ORBITAL 与 ABFS_JLES_ORBITAL 参数，这是面向开发者的接口更新。（贡献者 @linpeize PR #6561）02 Bug修复修复了"AtomicAdd"在编译LibTorch-GPU时发生的错误。（贡献者 @ZhouXY-PKU PR #6551）修复了用LibTorch-GPU编译ABACUS时产生的错误。（贡献者 @sunliang98 PR #6554）修复了EXX PW GPU的Bug。（贡献者 @Flying-dragon-boxing PR #6564）恢复了了OFDFT的out_chg。（贡献者 @sunliang98 PR #6570）修复了DFT-1/2的内存问题，并且添加了集成测试。（贡献者 @Wuming-HUST PR #6573）修复了最新版ABACUS无法在DSP硬件上编译的一些问题。（贡献者 @Critsium-xy PR #6577）03 代码重构重命名了dngvd_op。（贡献者 @Cstandardlib PR #6542）将一些输出信息从ESolver_KS_PW移出。（贡献者 @mohanchen PR #6541）重命名了dngvd文件名。（贡献者 @Cstandardlib PR #6543）在 Hcontainer 中从 2D 块并行转换为串行时删除了临时变量 hr_Gint_full_。（贡献者 @zgn-26714 PR #6510）更改了BFGS命名，缩短了lattice_change_cg与ions_move_cg。（贡献者 @19hello PR #6517）简化了ESolver。（贡献者 @mohanchen PR #6557）进一步简化了ESolver。（贡献者 @mohanchen PR #6565）再次清理重构了ESolver。（贡献者 @mohanchen PR #6567）更新了DeePKS并且进行了部分重构。（贡献者 @mohanchen PR #6576）整合了LAPACK Connector。（贡献者  @Cstandardlib PR #6579）04 新贡献者感谢@ZhouXY-PKU 在 #6551 做出的首次贡献！感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。05 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/kH9oXNVzn5nwOM8oVmcIIQ*
