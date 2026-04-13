# ABACUS v3.9.0.20 主要更新列表

> **日期**: 2025/12/10
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/x0ip-0mMCTj3nrkkhcPLKA
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年12月8日发布了 v3.9.0.20 版本。本次更新在11月24日发布的 v3.9.0.19 基础上，汇集了来自12位开发者的16个 commits，包含新特性、Bug 修复、代码重构与构建系统与发布四大类更新。ABACUS v3.9.0.20版本带来的重要更新1.新增编译信息查询功能，助力用户快速了解软件构建环境      本次更新新增了-i/-I/--info命令行参数，用户可以通过该参数快速查看软件的详细构建信息，包括版本号、编译器信息以及库支持情况。该功能大大提升了用户对软件构建环境的了解，有助于解决潜在的兼容性问题。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/67342.修复 GPU 检测崩溃问题，提升 ABACUS 的稳定性      本次更新修复了在没有 GPU 的机器上运行启用了 CUDA 支持的 ABACUS 时出现的 CUDA GPU 检测崩溃问题。修复后启用了 CUDA 支持的 ABACUS 可以在纯CPU环境运行，显著提升了软件在各种硬件环境下的兼容性和稳定性，使用户无需担心硬件配置差异带来的运行问题。该修复由GitHub Copilot @Copilot 贡献本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/pull/67593.新增 init_chg dm 选项支持，优化计算重启流程      本次更新新增了init_chg dm选项支持，允许用户使用 DMR (实空间密度矩阵) 文件来重启计算，相较于读取电荷密度重启计算，精度更高。这一功能特别适用于需要多次迭代计算的场景，通过重用先前计算得到的 DMR 信息，可以显著加速 SCF (自洽场) 收敛过程，大幅缩短计算时间，提高计算效率。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/pull/6753
本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.19...v3.9.0.2001 新特性新增`-i/-I/--info`参数显示配置和编译详情。（贡献者  @ZhouXY-PKU in #6734）支持 `init_chg dm` 选项重启计算。（贡献者  @dyzheng in #6753）为 ABACUS + Phonopy 添加选择性动力学工具。（贡献者  @YuLiu98 in #6755）支持 RT-TDDFT EDM (能量密度矩阵) GPU 加速计算。（贡献者  @AsTonyshment in #6762）02 Bug修复移除 CMakeLists 中的无用代码。（贡献者  @Critsium-xy in #6732）移除write_rhog函数中错误的gamma_only_local参数。（贡献者  @YuLiu98 in #6733）过滤输入中的非 ASCII 字符。（贡献者  @goodchong in #6739）提高 187_PW_MD_SDFT_ALL_GPU 测试的容差阈值。（贡献者  @Qianruipku in #6742）将 save_sparse 函数中的 int 改为 long long 以避免溢出。（贡献者  @ErjieWu in #6743）修复 EXX PW 在 nspin=2 时的占据数问题并支持 CUDA-Aware MPI 宏。（贡献者  @Flying-dragon-boxing in #6750）修复在没有 GPU 的机器上的 CUDA 检测崩溃问题。（贡献者  @Copilot in #6759）03 代码重构重构电荷密度初始化调用代码。（贡献者  @mohanchen in #6744）更新 DeepKS 测试名称并重构部分 OFDFT 代码。（贡献者  @mohanchen in #6754）04 构建系统与发布将GitHub Actions checkout 从 v5 升级到 v6。（贡献者  @dependabot[bot] in #6728）将GitHub Actions upload-artifact 从 v4 升级到 v5。（贡献者  @dependabot[bot] in #6729）版本号更新至 3.9.0.20。（贡献者  @Flying-dragon-boxing in #6764）感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。05 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/x0ip-0mMCTj3nrkkhcPLKA*
