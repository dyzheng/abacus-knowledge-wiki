# ABACUS v3.9.0.12 更新介绍

> **日期**: 2025/08/22
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/j_xnPLcSf19S3bXUSB1DtQ
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 8 月 18 日发布了 v3.9.0.12 版本。本次更新在 8 月 4 日发布的 v3.9.0.11 基础上，汇集了来自 5位开发者的 7 个 commits，包含新特性、Bug 修复、性能提升三大类更新。ABACUS v3.9.0.12版本带来的重要更新1.新增LibRPA对称性信息输出功能在电子结构计算中，对称性分析对于理解材料性质至关重要。LibRPA作为ABACUS的重要模块，此前缺乏对称性信息的系统输出。本次更新后，LibRPA模块现在可以输出体系的对称性信息，有助于用户更深入地分析计算结果。2.RT-TDDFT中长度规范电场和离子力的修正实现实时含时密度泛函理论(RT-TDDFT)是研究电子动力学的重要工具，其中电场处理方式直接影响计算精度。本次更新修正了长度规范下电场和离子力的实现，解决了原有实现中的若干问题，使RT-TDDFT计算更加准确可靠。3.超软赝势(USPP)的dav_subspace修正修复了dav_subspace与超软赝势不兼容，导致SCF结果出错的问题。4.并行计算中日志文件命名的修正在并行计算中，不同MPI进程的计算类型信息不一致会导致日志文件命名混乱。此版本修复了并行计算中日志文件命名不一致的问题，确保当out_alllog=1时，所有MPI进程生成的日志文件名正确且一致。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.11...v3.9.0.1201 新特性新增LibRPA对称性信息输出功能。（PR #6435，来自@maki49）修正RT-TDDFT中长度规范电场和离子力的实现。（PR #6441，来自@AsTonyshment）02 Bug修复修复超软赝势(USPP)的dav_subspace计算问题。（PR #6428，来自@YuLiu98）修复并行计算中日志文件命名不一致的问题。（PR #6437，来自@AsTonyshment）修正自旋轨道耦合参数soc_lambda的误导性注释。（PR #6438，来自@maki49）03 性能优化为cal_force_loc函数添加CUDA加速支持。（PR #6427，来自@dzzz2001）04 版本更新更新版本号至3.9.0.12。（PR #6442，来自@sunliang98）感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。05 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/j_xnPLcSf19S3bXUSB1DtQ*
