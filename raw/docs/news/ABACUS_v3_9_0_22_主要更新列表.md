# ABACUS v3.9.0.22 主要更新列表

> **日期**: 2026/01/23
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/v_EhSiCv9mvb0wiF7k9q1w
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2026年1月5日发布了 v3.9.0.22 版本。本次更新在2025年12月22日发布的 v3.9.0.21 基础上，汇集了来自8位开发者的11个 commits，涵盖新特性、Bug修复、代码重构与性能优化、版本发布四大类更新，进一步提升了软件的准确性、稳定性与可维护性。ABACUS v3.9.0.22版本带来的重要更新1.增加输入out_freq_td，便于用户更加灵活地控制RT-TDDFT计算中的输出频率      在旧版本的RT-TDDFT计算中，输出信息的频率同时依赖三个内部参数ctrl_output_fp，ctrl_scf_lcao和ctrl_output_td控制，不便于开发者管理及用户使用。本次更新将相应参数在RT-TDDFT的计算中统一交由输入参数out_freq_td控制，在每N次电子演化步后触发，以更加准确地控制信息的输出频率。详 情 见 下 面 链 接 ：https://github.com/deepmodeling/abacus-develop/pull/67962.新增输入参数exx_cs_inv_thr支持，避免获取逆库仑矩阵时的数值问题     本次更新增加了exx_cs_inv_thr输入参数用于避免数值问题。默认情况下，逆库仑矩阵的求解通过LU分解实现，当采用大量辅助基函数时，该方法可能存在数值不稳定性。当设置该新参数为正的阈值，逆库仑矩阵的求解将被替换为利用矩阵对角化方式实现，通过舍弃小于该参数阈值的本征值以增强计算中的数值稳定性。详 情 见 下 面 链 接 ：https://github.com/deepmodeling/abacus-develop/pull/67933.GPU架构适配升级为适配NVIDIA软硬件升级，本次更新移除了部分CUDA未来将会启用的版本，增加了CUDA 13+版本的架构支持，便于用户后续的使用。详 情 见 下 面 链 接 ：      https://github.com/deepmodeling/abacus-develop/pull/6810
本次ABACUS v3.9.0.22 更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.21...v3.9.0.2201 Bug修复修复输出大的实空间哈密顿量稀疏矩阵时indptr溢出的问题。（贡献者 @ErjieWu in #6803）增加阈值限制以防止绝缘体计算中出现E_gap(k)=0。（贡献者 @LKFEIYI in #6802）修复NEP接口以匹配NEP_CPU的更新。（贡献者 @MoseyQAQ in #6804）修复deriv_drhoc_scc在GPU上的内存泄漏问题。（贡献者 @dzzz2001 in #6809）替换已弃用的CUDA_VERSION并满足CUDA 13+架构要求。（贡献者 @Flying-dragon-boxing in #6810）02 新特性增加新参数out_freq_td以控制RT-TDDFT计算的输出频率。（贡献者 @AsTonyshment in #6796）增加新参数exx_cs_inv_thr以灵活控制逆库仑矩阵计算。（贡献者 @AroundPeking in #6793）03 代码重构与性能优化性能优化：为snap_psibeta_half函数添加CUDA加速（包含关于大幅改进snap_psibeta_half函数的有用信息）。（贡献者 @dzzz2001 in #6808）简化Center2_Orb和Matrix_Orbs中的Lmax。（贡献者 @linpeize in #6806）进一步简化 Center2_Orb和 Matrix_Orbs中的Lmax和ORB_gaunt_table。（贡献者@linpeize in #6819）04 版本发布版本号更新至 v3.9.0.22。（贡献者 @ErjieWu in #6820）05 新贡献者感谢 @LKFEIYI 在 #6802 做出的首次贡献！感谢 @AroundPeking 在 #6793 做出的首次贡献！ 感谢所有开发者和用户对 ABACUS 项目的持续贡献与宝贵建议！欢迎广大用户升级体验最新版本，并通过 GitHub Issues （可扫描下方二维码）反馈使用中的问题与建议！06 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/v_EhSiCv9mvb0wiF7k9q1w*
