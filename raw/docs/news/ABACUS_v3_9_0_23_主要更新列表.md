# ABACUS v3.9.0.23 主要更新列表

> **日期**: 2026/01/27
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/96KGmzmBkvh-CAO0gWZ3fQ
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2026年1月19日发布了 v3.9.0.23 版本。本次更新在2026年1月5日发布的 v3.9.0.22 基础上，汇集了来自12位开发者的29个 commits，涵盖新特性、Bug修复、代码重构优化、测试四大类更新，进一步提升了软件的准确性、稳定性与可维护性。ABACUS v3.9.0.23版本带来的重要更新1.引入init_chg hr，支持使用hrs1_nao.csr 文件初始化电荷密度。      自洽场迭代一般从原子电荷密度叠加或随机波函数开始；在许多情况下，用户已经拥有一个高质量的哈密顿量近似（例如机器学习势生成的有效哈密顿量或低精度计算结果），将这个实空间哈密顿量作为初猜可以大幅加速收敛。2.修复平面波基组在启用 k 点并行时局域赝势能量输出的问题。在 ABACUS 中使用平面波基组的k点并行（即设置 kpar > 1）时，程序会将所有 k 点分配到多个 MPI 进程组中进行并行计算；在输出局域赝势能量E_local_pp 时，程序错误地使用了全局 MPI 归约操作，导致局域赝势能量被重复累加了 kpar 次，输出结果有误，但不影响最后计算结果，本次更新修复了此bug。本次ABACUS v3.9.0.23 更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.22...v3.9.0.2301 新特性引入 init_chg hr，支持使用 hrs1_nao.csr 文件初始化电荷密度。（贡献者 @dyzheng, #6791）02 Bug修复修复 DSP 中的 kpar 检查问题（贡献者@Cstandardlib，#6825）。修复平面波基组在启用 k 点并行时局域赝势能量输出的问题（贡献者@A-006，#6827）。修复在结构弛豫中使用溶剂化模型时的内存泄漏问题（贡献者@LKFEIYI，#6835）。修复工作流中 Docker 目录权限的问题（贡献者@ZhouXY-PKU，#6845）。修复铝（Al）的ESP（electronic stopping power）结果不一致问题，并增加波函数归一化（贡献者@lyb9812，#6853）。修复 EXX 平面波（PW）中自旋极化计算时 act_op_kpar 函数中的另一个错误索引问题（贡献者@Flying-dragon-boxing，#6847）。修复与 nvc++ 编译器的兼容性问题（贡献者@dzzz2001，#6854）。修正自旋轨道耦合（SOC）相关文档（贡献者@dyzheng，#6856）。修复与文档：对于非 Monkhorst-Pack（MP）k 点列表，不再覆盖 k 点权重（贡献者@dyzheng，#6857）。修复 get_wf 接口不返回 k 点权重的问题（贡献者@dyzheng，#6859）。修复 LAPACK 单元测试，跳过 MPI 测试（贡献者@dyzheng，#6861）。通过使用正确的设备指针，修复 cudaErrIllegalAddress 错误（贡献者@Cstandardlib，#6862）。03 代码重构优化重构，将所有暴露的数学库接口替换掉（贡献者@Critsium-xy，#6828）。  简化 Matrix_Orbs 和 Center2_Orb 中的 Lmax 与 rmesh（贡献者@linpeize，#6829）。  重构 DensityMatrix 类（贡献者@linpeize，#6831）。  添加对 init_wfc 的检查，以确保使用合适的原子或随机初始波函数（贡献者@Cstandardlib，#6833）。  新增 DensityMatrix<complex, complex> 模板特化（贡献者@linpeize，#6834）。  重构隐式溶剂化模型（贡献者@LKFEIYI，#6836）。  重构：移除文件操作对 shell 命令的依赖（贡献者@A-006，#6826）。  重构：减少 Leps2 中的 FFT 调用次数（贡献者@LKFEIYI，#6839）。 重构：完全清理暴露的数学库接口（贡献者@Critsium-xy，#6838）。 重构：彻底重写 diago_lapack 模块（贡献者@Critsium-xy，#6843）。  重构并修复本征值输出中平面波数量的并行处理逻辑（贡献者@A-006，#6844）。  重构 ModuleESolver::init_esolver() 函数（贡献者@linpeize，#6849）。  重构：简化 snap_psibeta_half_tddft.cpp 文件（贡献者@dzzz2001，#6846）。04 测试在LCAO 仅 gamma 点计算的集成测试中新增测试用例，并更新索引以统计结构弛豫/分子动力学（MD）步数；现在所有步数从 1 开始计数，而非从 0 开始（贡献者@mohanchen，#6821）。05 其他优化install_openmpi.sh脚本。（贡献者@19hello, #6863）更新版本号至 v3.9.0.23。（贡献者@Cstandardlib, #6866）06 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/96KGmzmBkvh-CAO0gWZ3fQ*
