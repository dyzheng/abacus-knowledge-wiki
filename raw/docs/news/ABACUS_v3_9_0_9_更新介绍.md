# ABACUS v3.9.0.9 更新介绍

> **日期**: 2025/07/08
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/MEMqomrN8phWikwWDf9yCw
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于 2025 年 7 月 8 日发布了 v3.9.0.9 版本。本次更新在 6 月 24 日发布的 v3.9.0.8 基础上，汇集了来自 13 位开发者的 25 个 commits，包含新特性、Bug 修复以及代码重构三大类更新。ABACUS v3.9.0.9版本带来的重要更新1.支持DeePKS实空间哈密顿量标签输出；旧版本的DeePKS模块仅支持以哈密顿量在倒空间的信息为标签。本次更新在DeePKS模块中添加了实空间哈密顿量的标签输出，用户可以通过设置输入参数deepks_v_delta=-1/-2实现实空间哈密顿量标签文件和训练相关的中间变量文件的输出。2.新的格点积分模块gint；格点积分模块经过彻底重构，代码逻辑更加清晰，同时新增了metagga 泛函相关计算的 GPU 加速支持。3.支持DeePKS 标签在电子步级别进行输出；旧版本的DeePKS模块信息输出发生在自洽迭代过程的最后一步，仅输出最终的标签信息。本次更新通过添加deepks_out_freq_elec输入参数使得用户能够控制DeePKS标签在指定电子步间隔下多次输出，以获得更多训练可能需要的信息。4. 使用 Spencer-Alavi 截断库仑势实现杂化泛函长程矫正新增支持长程矫正的分程杂化泛函功能，提高杂化泛函对复杂系统的计算精度。本次更新完整修改列表：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.901 新特性支持deepks_v_delta参数设为 -1 或 -2 以实现实空间哈密顿量标签输出（PR #6245，代码贡献者@ErjieWu）添加deepks_out_freq_elec参数以控制 DeePKS 标签在电子步级别进行输出（PR #6325，代码贡献者@xuan112358）
使用 Spencer-Alavi 截断库仑势实现杂化泛函长程矫正（PR #6351，代码贡献者@1041176461）02 Bug修复修复c10::complex的reinterpret_cast导致的错误（PR #6321，代码贡献者@ErjieWu）重新格式化运行日志、删除 INPUT 中的'printe' 命令并修复本征值信息输出问题（PR #6326，代码贡献者@mohanchen）修复在mix_dmr在最后一步迭代后仍然进行的问题（PR #6331，代码贡献者@dzzz2001）修复CUDA 版本 > 12.9 时的编译错误（PR #6337，代码贡献者@Flying-dragon-boxing）修复：修复不同 MPI 进程间计算类型不一致问题，确保当out_alllog=1时日志文件名正确（PR #6356，代码贡献者@AsTonyshment）修复：为 ekb 能带能量张量添加 MPI 同步，恢复GPU CI/CD测试用例 07_NO_EDM_TDDFT_GPU 的功能（PR #6354，代码贡献者@AsTonyshment）03 代码重构将Exx_Info_Global::coulomb_param从unordered_map改为map（PR #6318，代码贡献者@linpeize）修改INPUT exx_参数以支持coulomb_param的线性组合（PR #6316，代码贡献者@linpeize）将module_basis重命名为source_basis，module_cell重命名为source_cell（PR #6319，代码贡献者@Critsium-xy）解除INPUT文件中注释行长度的限制（原<150）（PR #6329，代码贡献者@kirk0830）清理Davidson代码，移除已废弃的重叠矩阵 scc 相关代码（PR #6330，代码贡献者@Cstandardlib）重命名module_elecstate、module_psi和module_hamilt_pw（PR #6334，代码贡献者@Critsium-xy）移除INPUT参数nbands_istate，统一实空间波函数和部分电荷密度的命名（PR #6336，代码贡献者@AsTonyshment）重构格点积分gint模块（替换旧积分代码的重大 PR）（PR #6296，代码贡献者@dzzz2001）重命名module_md,module_relax, module_hamilt_lcao和module_io（PR #6340，代码贡献者@Critsium-xy）在每次离子步后添加"#TOTAL ENERGY#"输出（PR #6342，代码贡献者@mohanchen）将module_ri移至source_lcao/module_ri，将module_rdmft移至source_lcao/module_rdmft，并修正部分文档（PR #6344，代码贡献者@Critsium-xy）重构：更新ccp参数框架以支持EXX中Vq项的Ewald求和 （PR #6350，代码贡献者@1041176461）重构Esolver_OF中KEDF相关类（PR #6349，代码贡献者@sunliang98）使用std::complex替代自定义complex类型提高类型安全性（PR #6346，代码贡献者@kluophysics）重命名module_tddft, hamilt_ofdft, hamilt_stodft 和hamilt_pwdft（PR #6353，代码贡献者@Critsium-xy）移除无用且过时的write_psi_r_1接口，并改进相关文档和示例（PR #6345，代码贡献者@AsTonyshment）
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/MEMqomrN8phWikwWDf9yCw*
