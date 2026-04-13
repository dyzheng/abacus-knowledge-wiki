# ABACUS v3.9.0.14 主要更新列表

> **日期**: 2025/09/17
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/IURTxVzMchITf5_huYra-Q
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年9月15日发布了 v3.9.0.14 版本。本次更新在9月1日发布的 v3.9.0.13 基础上，汇集了来自11位开发者的18个 commits，包含新特性、Bug 修复、代码重构、性能优化四大类更新。      本次版本的更新感谢沐曦集成电路（上海）股份有限公司（MetaX）作为首次贡献者对国产开源密度泛函理论软件 原子算筹（ABACUS）开发分支所做出的贡献。ABACUS 携手沐曦曦云® C系列 GPU，共同推动“国产软件 + 国产 GPGPU 硬件”的高性能科学计算生态建设与发展。ABACUS v3.9.0.14版本带来的重要更新1.优化了Davison算法的GPU实现（来自@沐曦团队）      优化Diago_DavSubspace Class的GPU版本：通过将CPU 计算逻辑移植至 GPU, 减少主机与设备间内存拷贝；优化normalize kernel中的reduce操作，并通过算子融合进一步提升Davidson算法在GPU上的执行效率。2.在DeePKS中增加基泛函相关信息的输出控制功能在v3.9.0.9更新中引入的对不同电子步DeePKS信息的输出功能中仅包含了目标泛函的相关信息。本次更新通过增加out_deepks_base输入参数，在不改变原功能的情况下增加了代码同时输出基泛函相关信息的功能，用户可以通过该参数同步输出基泛函的numpy格式数据文件。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.13...v3.9.0.1401 新特性增加了机器学习泛函训练脚本对交换能的支持。（PR #6479，来自@sunliang98）增加了deepks_out_base输入参数以支持同时输出基泛函和目标泛函的numpy格式结果文件。（PR #6483，来自@xuan112358）新增`timer_enable_nvtx` 输入参数，支持在计时器中启用NVTX 标记，便于使用Nsight等工具对GPU执行流程进行可视化性能分析。（PR #6495，来自@沐曦团队）02 Bug修复修复pyabacus中的命名冲突。（PR #6466，来自@ErjieWu）修复DeePKS中vdrpre计算数值错误的问题。（PR #6476，来自@ErjieWu）修复在USE_ELPA=OFF且BUILD_TESTING=ON配置下出现的编译错误。（PR #6497，来自@ 沐曦团队）修复了DSP的编译错误问题。（PR #6499，来自@Critsium-xy）修复Debug模式下多GPU并行运行时因设备上下文错误导致的崩溃问题。（PR #6498，来自@沐曦团队）03 代码重构删除了SIAB目录下的无用代码。（PR #6467，来自@mohanchen）移除了INPUTw输入文件，并将相关参数迁移到INPUT中。（PR #6475，来自@kirk0830）增加了运行设备数量相关的输出信息。（PR #6484，来自@dzzz2001）更新了out_dmk和out_dmr输入参数以增加对输出精度的控制。（PR #6481，来自@mohanchen）将硬件初始化功能移动到esolver模块之外。（PR #6494，来自@Critsium-xy）将工作流中actions/setup-python从5升到6。（PR #6492，来自@dependabot[bot]）删除从2D块并行过渡到串行时在Hcontainer(develop)中引入的临时变量DMRGint_full（PR #6489，来自@zgn-26714）04 性能优化通过融合运算符、将CPU计算卸载到GPU以及减少内存传输来优化Davidson相关计算（PR #6493，来自@沐曦团队）05 测试和文档更新增加了对out_alllog参数的测试以确保输出日志文件的名称是正确的（PR #6482，来自@AsTonyshment）06 版本更新更新版本号至3.9.0.14。（PR #6504，来自@ErjieWu）07 新贡献者特别感谢沐曦集成电路（上海）股份有限公司团队的首次贡献，展现了国产软硬件协同创新与共同发展的良好态势。
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。08 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/IURTxVzMchITf5_huYra-Q*
