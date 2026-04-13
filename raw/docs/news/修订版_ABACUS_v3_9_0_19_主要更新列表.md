# （修订版）ABACUS v3.9.0.19 主要更新列表

> **日期**: 2025/12/31
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/EGnSEPtplRCiXqF0mTVA5g
> **提取日期**: 2026-04-13

---

摘要
      （【重要补更：补全遗漏的v3.9.0.19版本更新说明】）      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年11月24日发布了 v3.9.0.19 版本。本次更新在11月10日发布的 v3.9.0.18 基础上，汇集了来自19位开发者的24个 commits，涵盖新特性、Bug 修复、代码重构与文档四大类更新。ABACUS v3.9.0.19版本带来的重要更新1.支持 DSP 硬件多节点计算      本次更新新增 DSP（Digital Signal Processing，数字信号处理） 硬件多节点计算功能，并通过INPUT 参数支持 DSP 卡数量灵活配置，适配异构计算环境的规模化部署需求。该特性为大规模原子模拟提供了更高效的硬件利用方案，尤其适用于需要多节点并行的高维度计算场景。详情见下面链接：
https://github.com/deepmodeling/abacus-develop/pull/6708&https://github.com/deepmodeling/abacus-develop/pull/67172.修复EXX PW自旋极化体系 k 点索引错误      针对 EXX（Exact Exchange Energy，精确交换能）平面波模块中 nspin=2 的自旋极化体系，修复了因 k 点索引错误导致的轨道作用混淆问题，同时解决了 kpar 无法整除 k 点数量时的程序崩溃隐患。该修复确保了自旋极化体系的 EXX 计算准确性，为材料科学领域的高精度电子结构模拟提供了关键保障。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/67213.DeePKS 参数封装与 HR 预计算输出更新     本次更新对 DeePKS 模块的核心参数进行封装简化，降低了用户配置复杂度，并同步更新了实空间哈密顿量的预计算输出。该优化提升了机器学习势在材料性质预测中的使用效率，使 DeePKS 相关的第一性原理计算流程更简洁易用。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/67064.补充交换关联泛函输出信息      新增交换关联（exchange correlation, XC）泛函的详细输出功能，在计算日志中补充 XC 泛函相关关键参数与中间结果。该特性便于用户实时验证泛函配置的正确性，同时为计算结果的可重复性与调试优化提供了重要参考依据。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/6715
本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.18...v3.9.0.1901 新特性支持 DSP 硬件多节点计算。（贡献者  @Critsium-xy in #6708）新增交换关联泛函输出信息。（贡献者  @linpeize in #6715）02 Bug 修复为 cusolver.h 添加 iostream 头文件。（贡献者  @ieiue in #6696）修复角动量矩阵计算的搜索半径错误。（贡献者  @maki49 in #6705）修复 Intel 编译器导致的编译错误。（贡献者  @dzzz2001 in #6703）完善支持 PEXSI 的 Intel 编译测试（第二部分）。（贡献者  @ZhouXY-PKU in #6707）修复 EXX PW 自旋极化（nspin=2）体系 k 点索引错误。（贡献者  @Flying-dragon-boxing in #6721）更新 FindCereal.cmake 中的 Cereal URL。（贡献者  @ZhouXY-PKU in #6722）更新 FindLibRI.cmake 中的 LibRI URL，适配 codeload 下载。（贡献者  @kluonj in #6723）修复覆盖率测试相关问题。（贡献者  @sunliang98 in #6725）03 代码重构移除 GlobalC::dftu。（贡献者  @mohanchen in #6694）精简 esolver_ks_lcao 类的大小。（贡献者  @mohanchen in #6697）DeePKS 参数封装简化与 HR 预计算输出更新。（贡献者  @ErjieWu in #6706）调整 rdmft_tools.cpp 中模板类声明位置。（贡献者  @ZhouXY-PKU in #6712）提供一个 INPUT 参数来调整 DSP 卡数量。（贡献者  @Critsium-xy in #6717）使用 Tensor 重构 RT-TDDFT 的 EDM（Energy-Density Matrix）计算。（贡献者  @AsTonyshment in #6726）04 文档Toolchain 配置与文档内容修改。（贡献者  @QuantumMisaka in #6718）修改 BFGS 参数描述文档。（贡献者  @19hello in #6710）       感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。05 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/EGnSEPtplRCiXqF0mTVA5g*
