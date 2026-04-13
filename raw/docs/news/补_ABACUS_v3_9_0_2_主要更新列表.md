# （补）ABACUS v3.9.0.2 主要更新列表

> **日期**: 2025/12/31
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/8cZyIOmL47gKyaAMPmENqw
> **提取日期**: 2026-04-13

---

摘要
      （【重要补更：补全遗漏的v3.9.0.2版本更新说明】）      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年3月14日发布了 v3.9.0.2版本。ABACUS v3.9.0.2版本带来的重要更新1.支持平面波基组下的杂化泛函计算背景介绍：杂化泛函计算此前仅支持在数值原子轨道基组下计算，而并不支持平面波基组计算。平面波基组在收敛性测试以及周期性体系中更有优势功能介绍：通过PR#5940的修改，现支持在杂化泛函计算中使用平面波基组，为固体材料和大尺度模拟提供了更高精度的电子结构研究工具。链接：Feature: Hybrid functionals for planewave basis by @Flying-dragon-boxing in https://github.com/deepmodeling/abacus-develop/pull/59402.解决实时含时密度泛函理论计算在长度规范下的异常退出问题背景介绍：用户反馈当进行实时含时密度泛函理论（RT-TDDFT）的长度规范计算时，当使用特定核数进行计算时，程序会异常退出。功能介绍：通过PR#5959的修复，修复了以上崩溃问题，并进行了测试，保证在不同核数情况下计算结果一致。链接：Fix: Fix crash in RT-TDDFT current calculation with length gauge when using > 20 MPI processes. by @AsTonyshment in https://github.com/deepmodeling/abacus-develop/pull/59593.在DeePKS方法中添加R空间哈密顿量的输出背景介绍：此前DeePKS方法在多k点情况下，仅支持对于k空间哈密顿量的输出，R空间哈密顿量对于计算更加灵活。功能介绍：支持在多k点DeePKS计算中添加实空间哈密顿量标签所需的相关.npy文件计算与输出。链接：Feature: Add HR output label for DeePKS. by @ErjieWu in https://github.com/deepmodeling/abacus-develop/pull/59684.为受力应力等计算提供更好的OpenMP支持背景介绍：在常规计算第一性原理计算时，经常涉及受力，应力计算，以及对于结构的检查时，但这些函数对于OpenMP的支持并不好，限制了在大规模体系中的运用。功能介绍：通过PR#5956增加了对于受力以及应力计算相关函数的OpenMP支持，通过PR#5962增加了对于结构检查时的性能优化以及OpenMP支持，均显著提升了计算速度。链接：perf the compute of check_atom_stru and add openmp by @A-006 in https://github.com/deepmodeling/abacus-develop/pull/5962Perf: openmp for cal_force_stress by @dzzz2001 in https://github.com/deepmodeling/abacus-develop/pull/5956
ABACUS v3.9.0.2 更新软件更新详情可见：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.2
     感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/8cZyIOmL47gKyaAMPmENqw*
