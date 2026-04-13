# ABACUS v3.9.0.18 主要更新列表

> **日期**: 2025/11/11
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/6dvxmhKQRIfNeUYcRlnFGQ
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年11月10日发布了 v3.9.0.18 版本。本次更新在10月27日发布的 v3.9.0.17 基础上，汇集了来自20位开发者的27个 commits，包含新特性、Bug 修复、代码重构、测试与文档五大类更新。ABACUS v3.9.0.18版本带来的重要更新1.实现平面波杂化泛函的布里渊区k点并行功能      本次更新实现了EXX（Exact Exchange Energy精确交换能）平面波模块中对K点进行并行处理，适用于自旋极化(nspin=2)与非自旋极化(nspin=1)体系，目前主要用于 ACE（Adaptively Compressed Exchange，自适应压缩交换）计算。通过引入k点并行机制，本次更新显著提升了混合泛函计算在多k点体系下的并行效率与可扩展性，为大规模精确交换能计算提供了更高的性能支持。      详情见下面链接：
      https://github.com/deepmodeling/abacus-develop/pull/66482.实现平面波杂化泛函的单独能量截断设置本次更新在EXX平面波模块中引入新的能量截断参数ecutexx，使精确交换能计算可独立于ecutrho设置能量截断。由于杂化泛函的精确交换项通常无需与ecutrho相同的高截断能量，用户可通过单独设置较低的ecutexx来降低计算成本，提升杂化泛函计算的效率与灵活性。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/66503.增加PBEsol泛函的DFT-D3 zero-damping色散修正参数本次更新参考了Stephan Grimme教授课题组公开的参数(zero_damping)，为PBEsol泛函补充了所需的D3 zero-damping参数d3_0，完善了ABACUS做DFT计算时交换关联泛函的范德华修正功能。      详情见下面链接：      https://github.com/deepmodeling/abacus-develop/pull/66604.新增LAPACK程序与cuSolver接口支持

本次更新在ABACUS的基础数学库模块中新增了一些LAPACK程序接口，并实现了对应的 lapackConnector 与 cuSolverConnector 接口，从而增强了程序在CPU与GPU端调用 BLAS/LAPACK库的范围，同时为新接口添加了单元测试以验证功能正确性。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/6658
本次更新完整修改列表如下: https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.17...v3.9.0.1801 新特性EXX PW 支持K点并行。（贡献者 @Flying-dragon-boxing  PR #6648 ）EXX PW 支持单独设置能量截断值ecutexx 。（贡献者  @Flying-dragon-boxing  PR #6650 ）增加PBEsol的DFT-D3（0）修正参数。（贡献者 @kirk0830 PR #6660）增加新的 blas/lapack 界面接口和测试。（贡献者 @Cstandardlib PR #6658）02 Bug修复修复 BLAS/LAPACK 函数声明中的参数定义错误。（贡献者 @dzzz2001 PR #6637 ）在 source/source_lcao/edm.cpp文件里引入elecsatate_lcao模块。（贡献者 @ZhouXY-PKU PR #6644 ）修复 CMakeLists.txt 中关于MKL_SCALAPACK 的重复链接问题。（贡献者 @sunliang98 PR #6645 ）修复ssyevx_函数中多余参数rwork的错误。（贡献者  @kluonj PR #6647）修复邻居搜索半径及矩阵计算相关问题，提升计算准确性。（贡献者 @kirk0830 PR #6653 ）修复在 Intel oneAPI 2025.3 容器中的编译错误。（贡献者 @sunliang98 PR #6677 ）修复在调用 Hk_laststep 和 Sk_laststep 的 data<std::complex>() 方法时缺少 template 关键字导致的潜在编译错误。（贡献者 @AsTonyshment PR #6678 ）修复source_base下单元测试的编译错误。（贡献者 @sunliang98 PR #6679 ）修复在 Sunway 机器上的编译错误，并验证该修改在 Sunway 系统上可正常运行。（贡献者 @Critsium-xy PR #6683 ）03 代码重构简化 sparse_format 类中 cal_HContainer_* 系列函数。（贡献者 @ErjieWu  PR #6606 ）更新 ESolver 模块，简化 ESolver_KS_LCAO 类的结构。（贡献者 @mohanchen PR #6636 ）重构和优化 RT-TDDFT 求解器 ESolver_KS_LCAO_TDDFT 模块。（贡献者 @AsTonyshment  PR #6668 ）重构 stress_ewa 模块以优化代码结构和可读性。（贡献者  @dzzz2001 in #6669 ）修改deepks_projdm.dat 文件的读取目录。（贡献者 @ErjieWu PR #6673 ）重构 RT-TDDFT 模块，优化 ctrl_output_td 和 Parallel_Orbital 调用。（贡献者 @AsTonyshment PR #6674 ）移除elecstate模块中的DM。（贡献者 @mohanchen PR #6675 ）重构 RT-TDDFT 模块的能量-密度矩阵计算，将原始的 ScaLAPACK 和 BLAS 调用替换为 ScalapackConnector 与 BlasConnector接口。（贡献者 @AsTonyshment PR #6687 ）重构PEXSI模块中密度矩阵部分的代码。（贡献者  @mohanchen PR #6689 ）04 测试为OF-DFT模块的out_chg功能新增集成测试。（贡献者 @sunliang98 PR #6640 ）修复测试脚本version_check.yml和 FindMKL.cmake中两个错误。（贡献者 @sunliang98 PR #6642 ）将 PEXSI 加入 Intel DockerFile 与 Intel 编译测试。（贡献者 @ZhouXY-PKU PR #6688 ）05 文档修复文档中参数td_ttype 的 LaTeX 渲染问题，移除多余的 $ 符号（贡献者 @AsTonyshment PR  #6692 ）06 新贡献者感谢@kluonj在 #6647做出的首次贡献！感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。07 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/6dvxmhKQRIfNeUYcRlnFGQ*
