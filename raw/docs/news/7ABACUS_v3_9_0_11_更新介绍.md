# 7ABACUS v3.9.0.11 更新介绍

> **日期**: 2025/08/06
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/V6onMLDJBcJyIE8mnxy19A
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 8 月 4 日发布了 v3.9.0.11 版本。本次更新在 7 月 20 日发布的 v3.9.0.10 基础上，汇集了来自 6 位开发者的 14 个 commits，包含新特性、Bug 修复、代码重构三大类更新。ABACUS v3.9.0.11版本带来的重要更新1.实现了平面波杂化泛函的GPU化在之前的版本中，平面波的杂化泛函功能完全在CPU上运行。该版本通过调用cuSolver实现了平面波杂化泛函的GPU化，能够获得显著的加速效果。该功能目前只支持使用CUDA API的GPU。2.大量代码整理与依赖消除该版本移除了代码中对blas_connector.h，lapack_connector.h等头文件的无效引用，同时通过代码重构消除了之前编译GPU版本时产生的大量Warning，大幅优化了编译GPU版本时的用户体验。3.修复了exx_gamma_extrapolation函数的MPI报错退出问题在之前的版本中，由于is_mp变量未能在MPI各进程之间及时同步，导致该函数在运行时会产生MPI错误退出。该版本修复了这个问题，提升了平面波基组杂化泛函的使用稳定性。4.修复了Pseudopot_upf::set_empty_element()函数中的Bug该版本中修复了BSSE修正方法中，空原子赝势处理函数Pseudopot_upf::set_empty_element()内部对变量直接赋值0产生的Bug。
本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.10...v3.9.0.1101 新特性支持平面波基组的杂化泛函在GPU上运行。（PR #6407，来自@Flying-dragon-boxing）02 Bug修复修复了CUDA包含内部头文件时产生的编译警告。（PR #6399，来自@Cstandardlib）修复了由于没有完全重载*_mixing.h中的函数产生的编译警告。（PR #6401，来自@Cstandardlib）修复rdmft_tools中occNum_func的控制流，以包含默认值控制流。（PR #6403，来自@Cstandardlib）修复了exx_gamma_extrapolation的MPI错误。（PR #6404，来自@Flying-dragon-boxing）修复了RT-TDDFT的崩溃问题。（PR #6410，来自@ESROAMER ）移除了单元测试中对blas/lapack_connector.h的无效引用（PR #6413，来自@Cstandardlib）修复了pyabacus中的数值错误。（PR #6414，来自@ErjieWu）修复了CUDA的"lapack"接口中的错误命名。（PR #6411，来自@Flying-dragon-boxing）修复了Pseudopot_upf::set_empty_element()函数中的Bug。（PR #6423，来自@linpeize）03 代码重构移除了scalapack_connector中没有被使用的头文件依赖。（PR #6396，来自@Cstandardlib）移除了代码中对blas_connector.h的无效引用。（PR #6398，来自@Cstandardlib）移除了代码中对lapack_connector.h的无效引用。（PR  #6400，来自@Cstandardlib）使用codeload 更改了creal的代码链接。（PR #6408，来自@kluophysics）
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。04 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/V6onMLDJBcJyIE8mnxy19A*
