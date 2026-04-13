# ABACUS v3.9.0.21 主要更新列表

> **日期**: 2025/12/24
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/pfeafhxnoKlNsMK-ZMsYhQ
> **提取日期**: 2026-04-13

---

摘要
      国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年12月22日发布了 v3.9.0.21 版本。本次更新在12月8日发布的 v3.9.0.20 基础上，汇集了来自8位开发者的12个 commits，涵盖Bug 修复、新特性、代码重构与优化、测试与构建四大类更新，进一步提升了软件的准确性、稳定性与可维护性。ABACUS v3.9.0.21版本带来的重要更新1.修复 GPU 版 RT-TDDFT 中一个导致结果错误的问题      本次更新修复了一个 Bug：在 GPU 上运行实时含时密度泛函理论（RT-TDDFT）计算时，可能输出错误的物理结果。该问题的根源在于 v3.9.0.10 的一次更新后，演化步长在 GPU 的代码中被错误设置，导致实际的演化步长与用户设置的演化步长在某些情况下并不一致。该问题已在 PR #6767 中彻底解决，强烈建议所有使用 RT-TDDFT GPU 版本的用户立即升级至本版本，以避免因该 Bug 导致的错误结论。详情见下面链接：https://github.com/deepmodeling/abacus-develop/pull/67672.修复 RT-TDDFT 中因离子穿越晶胞周期性边界导致的能量不连续问题      在使用数值原子轨道基组的 RT-TDDFT 模拟中，当离子在含时演化过程中穿越周期性边界时，其坐标会被模 1 重置，但先前时间步的哈密顿量、重叠矩阵及波函数系数未同步修正其相位，从而导致物理量（如总能量）出现非物理的突变，而常规的基态分子动力学由于采用哈密顿量对角化（而非连续演化）则不会出现这种问题。PR #6779 通过在Atom类中引入boundary_shift成员变量，追踪每个原子穿越边界的次数，并在每一步动力学前自动对上一时刻的矩阵和波函数施加相应的 k 点相位修正，从而严格保持波函数等物理量在周期边界下的连续性。修复后，RT-TDDFT 能量演化曲线恢复平滑，显著提升长时间模拟的物理保真度。详 情 见 下 面 链 接 ：https://github.com/deepmodeling/abacus-develop/pull/67793.新增对角化平均迭代步数输出，助力 SCF 收敛行为诊断     为帮助用户更精细地分析自洽场（SCF）收敛效率，PR #6795 在 PW 基组求解器中新增了每个 k 点对角化过程的平均迭代步数输出，该信息将在每次 SCF 循环后打印至运行日志（running_[calc].log）。同时，内部对角化器（DiagoCG）现会记录各电子态/能带的实际迭代次数，并在编译开启DEBUG模式的情况下输出详细迭代分布，便于开发者和高级用户诊断收敛瓶颈、调优对角化阈值等参数。详 情 见 下 面 链 接 ：https://github.com/deepmodeling/abacus-develop/pull/6795
本次ABACUS v3.9.0.21 更新完整修改列表：https://github.com/deepmodeling/abacus-develop/compare/v3.9.0.20...v3.9.0.2101 Bug修复修复 GPU 版 RT-TDDFT 中一个导致结果错误的问题。（贡献者 @AsTonyshment in #6767）修复 RT-TDDFT 中因离子穿越晶胞周期性边界导致的能量不连续问题。（贡献者 @ESROAMER in #6779）在使用 DSP 版的 ABACUS 时，若用户设置的 KPAR 不被支持（KPAR ≠ NPROC），程序将报错并退出，避免计算错误或运行时崩溃。（贡献者 @Cstandardlib in #6771）支持使用 C++17 与 CUDA 13 编译 ABACUS。（贡献者 @ZhouXY-PKU in #6777）02 新特性新增 SCF 输出中 k 点平均对角化迭代步数统计信息。（贡献者 @Cstandardlib in #6795）03 代码重构与优化重构并优化计算非局域势的snap_psibeta_half_tddft函数，提升速度规范 RT-TDDFT 的计算效率。（贡献者 @dzzz2001 in #6765）统一CUDA 版本兼容层，将分散在各模块中的版本判断逻辑统一收归至新增的cuda_compat.h文件中。（贡献者 @Cstandardlib in #6770）04 测试与构建更新23_OF_LPS测试参数与参考结果，以消除在 AVX-512 节点上的浮点差异问题。（贡献者 @sunliang98 in #6774）完善 RT-TDDFT CI/CD 测试，新增混合规范与td_dt参数的 CPU/GPU 测试用例。（贡献者 @AsTonyshment in #6776）将单元测试中的exit()替换为 ABACUS 统一的错误退出机制WARNING_QUIT，新增并重构了ParaGlobal的单元测试。（贡献者 @Cstandardlib in #6781）依赖更新：将 GitHub Actions upload-artifact 从 v5 升级至 v6。（贡献者 @dependabot[bot] in #6783）版本号更新至 v3.9.0.21。（贡献者 @xuan112358 in #6797）       感谢所有开发者和用户对 ABACUS 项目的持续贡献与宝贵建议！欢迎广大用户升级体验最新版本，并通过 GitHub Issues 反馈使用中的问题与建议！       特别地，强烈建议所有 RT-TDDFT 用户，尤其是使用 GPU 计算的用户，尽快升级至 v3.9.0.21 版本以确保计算结果的准确性。05 快速访问地址 ABACUS网站访问：
http://abacus.ustc.edu.cn/GitHub仓库地址为：
https://github.com/deepmodeling/abacus-developGitee镜像仓库地址为：
https://gitee.com/deepmodeling/abacus-developABACUS线上文档教程：https://abacus.deepmodeling.com/en/latest/ABACUS线上中文教程：
https://mcresearch.github.io/abacus-user-guide/Github仓库Issues区：
https://github.com/deepmodeling/abacus-develop/issuesGithub仓库讨论区：
https://github.com/deepmodeling/abacus-develop/discussionsFAQ：
https://abacus.deepmodeling.com/en/latest/community/faq.htmlABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/pfeafhxnoKlNsMK-ZMsYhQ*
