# ABACUS v3.9.0.13 主要更新列表

> **日期**: 2025/09/01
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/ArfVw-OFxMw3-ehQa6q-IA
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 9月 1 日发布了 v3.9.0.13 版本。本次更新在 8 月 18 日发布的 v3.9.0.12 基础上，汇集了来自 8位开发者的 12 个 commits，包含Bug 修复、代码重构、性能优化三大类更新。ABACUS v3.9.0.13版本带来的重要更新1.支持使用多个GPU加速多k点下的对角化计算      在LCAO基组下，对角化部分可以使用GPU求解，此时可以设置ks_solver为cusolver。此前cusolver求解矩阵时，每次只能使用一个GPU来求解矩阵。本次更新改进了cusolver相关算法，在处理多个 k 点时，能让所有可用GPU同时工作，每个GPU负责处理一个k点的矩阵，大大提高了多GPU的利用率。当ks_solver设为cusolver且使用多GPU时，多k点的矩阵对角化速度相比之前有所提升。2.对LCAO中的受力计算提供和优化CUDA支持在大规模原子体系的第一性原理计算中，力的计算是关键环节，GPU 加速对提升其效率至关重要。本次更新为 cal_force_ew 函数添加了 CUDA 支持，同时对 cal_force_cc 函数的 CUDA 实现进行了优化，进一步完善了力计算相关功能在 GPU 平台上的支持与性能表现。3.get_s计算重叠矩阵的性能优化在处理包含大量原子（如 120,000 原子的四层石墨烯）的大型体系时，重叠矩阵等数据的计算与处理速度较慢。本次更新针对#6416中提出的这一问题进行了部分优化，通过避免 cal_overlap 函数中的重复计算、将部分函数改为内联函数等方式提升性能，为后续进一步改进打下基础。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.12...v3.9.0.1301 Bug修复修复RPA中的部分漏洞并优化out_struc。（PR #6445，来自@Fisherd99）修复version_check.yml中提取版本的正则表达式模式。（PR #6446，来自@sunliang98）更新toolchain以适应更新版本的Intel oneapi。（PR #6451，来自@kluophysics）修复由libtorch>=2.6.0引发的问题。（PR #6461，来自@ErjieWu）02 代码重构构建（依赖）：将actions/checkout从4升级到5。（PR #6444，来自@dependabot[bot]）构建（依赖）：将actions/upload-pages-artifact从3升级到4。（PR #6456，来自@dependabot[bot]）更新SIAB代码。（PR #6462，来自@mohanchen）03 性能优化为cal_force_ew函数添加CUDA版本。（PR #6448，来自@dzzz2001）优化cal_force_cc函数的CUDA版本。（PR #6450，来自@dzzz2001）加速get_s计算中的cal_overlap。（PR #6460，来自@ErjieWu）cuSOLVER支持多k点矩阵的并行求解（有助于了解如何使用不同的GPU对角化来自不同k点的矩阵）。（PR #6464，来自@dzzz2001）04 版本更新更新版本号至3.9.0.13。（PR #6465，来自@AsTonyshment）05 新贡献者@Fisherd99 在pr #6445 做出了首次贡献！
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。06 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/ArfVw-OFxMw3-ehQa6q-IA*
