# （补）ABACUS v3.9.0.1 主要更新列表

> **日期**: 2025/12/31
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/St1jJGpM20HhzOd_HYvNhA
> **提取日期**: 2026-04-13

---

摘要
      （【重要补更：补全遗漏的v3.9.0.1版本更新说明】）      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年3月4日发布了 v3.9.0.1版本。ABACUS v3.9.0.1版本带来的重要更新1.支持GPU版本的实时含时密度泛函理论      背景介绍：实时含时密度泛函理论（RT-TDDFT）是模拟电子激发态动力学的关键方法，但其大规模计算对算力要求极高。此前ABACUS的RT-TDDFT仅支持CPU计算，难以满足长时程或大体系模拟需求。      功能介绍：通过PR#5773，RT-TDDFT现已支持GPU计算。用户可通过设置device=gpu启用此功能，显著提升计算速度。     链接：RT-TDDFT GPU Acceleration : RT-TD now fully support GPU computation.by@AsTonyshment in https://github.com/deepmodeling/abacus-develop/pull/57732.在OFDFT计算中支持机器学习动能泛函背景介绍：传统OFDFT（无轨道密度泛函理论）依赖于解析动能泛函，但其精度有限，相比之下，机器学习（ML）模型可提供更精确的动能预测。功能介绍：通过PR#5777，新增对机器学习动能泛函的支持，且支持GPU加速。用户可通过of_kinetic参数指定使用的ML泛函类型（支持ml,mpn,cpn5三种选项），其它相关参数及介绍见输入参数文档。此功能适用于研究合金、半导体等体系。链接：Feature: Support machine-learning based kinetic energy density functional for OFDFT by @sunliang98 in https://github.com/deepmodeling/abacus-develop/pull/57773.支持进行Meta-GGA泛函计算时使用文件初始化电荷密度（刘裕）背景介绍：Meta-GGA方法在复杂材料体系中应用广泛，但此前版本无法通过文件初始化电荷密度。原因是Meta-GGA初始化时不仅需要电荷密度，还需要动能密度，而此前版本不会输出动能密度。功能介绍：通过PR#5792的修改，现允许在Meta-GGA计算中设置init_chg=file，支持从已有电荷密度文件及动能密度文件初始化，提升计算效率与灵活性。链接：Feature: enable init_chg=file for metagga by @YuLiu98 in https://github.com/deepmodeling/abacus-develop/pull/57924.支持在BPCG中的平面波并行和能带并行背景介绍：BPCG方法用于高效求解Kohn-Sham方程，但此前并行策略有限，制约了大规模计算效率。功能介绍：通过PR#5873和PR#5849，BPCG方法新增平面波基组并行和能带并行支持。用户可结合两种并行策略，显著提升计算规模与速度，适用于超胞或高精度计算场景。链接：Feature: Add planewave parallization support for BPCG method by @Cstandardlib in https://github.com/deepmodeling/abacus-develop/pull/5849Feature: Make BPCG support band parallelism by @Qianruipku in https://github.com/deepmodeling/abacus-develop/pull/58735.解决DeePKS使用mpirun并行时异常退出的问题背景介绍：用户反馈在调用MPI并行运行DeePKS方法时，程序会异常终止退出。功能介绍：通过PR#5886的修复，优化了DeePKS任务中的MPI进程同步逻辑，解决了并行计算时的崩溃问题。用户现在可通过mpirun -np N安全启动多进程DeePKS计算，提升大规模任务的稳定性。链接：Fix: Solve mpi bug for DeePKS by @ErjieWu in https://github.com/deepmodeling/abacus-develop/pull/5886
ABACUS v3.9.0.1 更新软件更新详情可见：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.1
     感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/St1jJGpM20HhzOd_HYvNhA*
