# ABACUS v3.9.0.15 主要更新列表

> **日期**: 2025/09/29
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/4jCbfQj4l_pLKUBkc3CTpQ
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年9月29日发布了 v3.9.0.15 版本。本次更新在9月15日发布的 v3.9.0.14 基础上，汇集了来自12位开发者的21个 commits，包含新特性、Bug 修复、代码重构、性能优化、测试与文档五大类更新。ABACUS v3.9.0.15版本带来的重要更新1.新增 DFT-1/2 方法支持      感谢华中科技大学 @Wuming-HUST 的首次贡献。DFT-1/2 方法是一种处理半导体能隙问题的有效修正方案。本次更新在 ABACUS 的平面波（PW）基组中正式引入了 DFT-1/2 及shell DFT-1/2，为半导体材料带隙计算提供了高效精准的计算手段。通过在INPUT中指定dfthalf_type参数以及在STRU中设置SEP_FILES考虑DFT-1/2修正，详情见下面链接：https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html#dfthalf-type。2.代码健壮性与可维护性全面提升本次更新修复了多个内存泄漏和输出问题，并对核心模块进行了大量重构，同时，通过更新输出格式，为未来的 ABACUS 3.11版本迭代开发和发布奠定基础。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.14...v3.9.0.1501 新特性新增对 DFT-1/2 及shell DFT-1/2 方法的支持，目前仅适用于平面波基组。（PR #6490，来自@Wuming-HUST ）02 Bug修复修复了 DeePKS 模块中 deepks_out_freq_elec 重叠矩阵输出问题。（PR #6505 ，来自 @xuan112358 ）修正了线性响应（LR）求解器中的一个输出错误。（PR #6503 ，来自 @maki49 ）修复了在大型体系计算中可能出现的波函数（psi）错误（感谢沐曦集成电路（上海）股份有限公司（MetaX）团队的测试反馈）。（PR #6501 ，来自 @dyzheng ）修复了 v_xc 计时器中的一个微小 Bug。（PR #6514 ，来自 @AsTonyshment ）修复了一个输出错误。（PR #6518 ，来自 @dzzz2001 ）修补了gint 模块中的内存泄漏问题。（PR #6515 ，来自 @dzzz2001 ）将 fflush 替换为 flush。（PR #6521 ，来自 @dzzz2001 ）修补了 dav_subspace 模块中的内存泄漏问题。（PR #6532 ，来自 @Cstandardlib ）03 代码重构将 Exx_Opt_Orb 模块中的 cal_proj() 函数调用重构为 cal_mul()。（PR #6506 ，来自 @linpeize ）对 EXX 的 PW 代码结构进行了重构。（PR #6431 ，来自 @Flying-dragon-boxing ）将 module_fft 模块移至 source_base 目录下。（PR #6508 ，来自 @Critsium-xy ）简化了 ESolver_KS_PW 中与 EXX 相关的代码逻辑。（PR #6530 ，来自 @Flying-dragon-boxing ）将部分代码逻辑从 esolver_fp 中移出。（PR #6527 ，来自 @mohanchen ）改进了 Exx_Opt_Orb 模块的输出精度。（PR #6509 ，来自 @linpeize ）为 FFT（快速傅里叶变换）相关操作增加了新的计时器，便于性能剖析。（PR #6537 ，来自 @mohanchen ）更新了输出格式，为未来的 ABACUS 3.11 版本做准备。（PR #6522 ，来自 @mohanchen ）04 测试更新了 DeePKS 的单元测试（UT），以确保覆盖更多关键检查点。（PR #6480 ，来自 @ErjieWu ）启用了针对 out_wfc_pw 功能的 PW/GPU 测试。（PR #6523 ，来自 @Cstandardlib ）05 文档为 DFT-1/2 方法新增了关键词描述文档。（PR #6528 ，来自 @Wuming-HUST ）06 版本更新更新版本号至3.9.0.15。（PR #6540，来自@Cstandardlib）07 新贡献者感谢@Wuming-HUST在 #6490 做出的首次贡献！感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。08 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/4jCbfQj4l_pLKUBkc3CTpQ*
