# 8ABACUS v3.9.0.4 更新介绍

> **日期**: 2025/04/29
> **作者**: 陈诺
> **来源**: https://mp.weixin.qq.com/s/GSbiwUhthrpVXK0-2N-NjA
> **提取日期**: 2026-04-13

---

摘要国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年4月28日发布v3.9.0.4版本。本次更新在4月14日发布的v3.9.0.3基础上，汇集了来自9位开发者的15个commits（PR的标签从#6149到#6172） ，包含新特性、Bug修复、性能优化、代码重构、测试改进五大类更新。注：功能迭代版与LTS（Long-Time Support，长期支持版）的区别见LTS版本介绍文章。ABACUS v3.9.0.4版本带来的重要更新支持平面波基组下的局域态密度（LDOS）计算模式，提供高斯展宽LDOS输出功能。新增<phi|dphi>矩阵输出功能，其中phi是数值原子轨道（NAO）。修复了DeePKS方法中因DMR(real-space density matrix)更新错误导致的段错误问题。优化周期性边界条件搜索逻辑，强制启用search_pbc=true避免错误结果。更新了输出波函数的get_wf代码及输出格式。本次更新完整修改列表如下：01 新特性新增<phi|dphi>矩阵输出功能，用户可通过设置out_mat_ds=1输出交叠矩阵导数，格式与out_mat_dh一致，为动力学性质分析提供基础数据（PR#6149，修改来自开发者dyzheng）。新增平面波基组下的与基于高斯展宽的传统DOS类似的LDOS计算输出，用户可通过out_ldos参数控制。（PR#6167，修改来自开发者YuLiu98）。02 Bug修复修复DeePKS中DMR更新逻辑错误：解决当deepks_out_labels>0但deepks_scf=0时，DMR数据未正确更新导致的结果错误问题（PR#6155，修改来自开发者ErjieWu）。强制启用search_pbc修复周期性边界条件影响导致物理上不合理结果的错误（PR#6163，修改来自开发者AsTonyshment）。完善MPI退出流程。在程序终止函数QUIT中添加MPI_Finalize调用，避免退出时可能引发的mpi警告或者段错误（PR#6160，修改来自开发者Critsium-xy）。修复DeePKS弛豫计算段错误。调整ld.init_DMR位置至before_scf阶段，解决DeePKS的md/relax计算中潜在的段错误（PR#6170，修改来自开发者xuan112358）。03 性能优化提升DeePKS计算效率。在calculate_HR函数中复用phialpha数据，减少冗余计算（PR#6159，修改来自开发者ErjieWu）。04 代码重构减少sts_line中的read-in循环次数，提升效率（PR#6148，修改来自开发者YuLiu98）。重构rt-TDDFT集成测试。删除冗余测试用例，增强测试覆盖性与可维护性（PR#6157, PR#6165，修改来自开发者mohanchen）。更新ModuleGint命名空间，修改相关类（PR#6169，修改来自开发者linpeize）。重构波函数输出模块。优化get_wf相关代码，修改输出格式，并重构相关测试（PR#6154，修改来自开发者mohanchen）。05 测试改进删除冗余集成测试。清理已被单元测试覆盖的过时集成测试用例，缩短CI/CD流程耗时（PR#6152, PR#6164，修改来自开发者mohanchen）。新增GPU基础测试。为pw_basis和pw_basis_k，针对float和double类型添加了单元测试。现在pw_basis支持在GPU上进行快速傅里叶变换（FFT）。（PR#6087，修改来自开发者A-006）。
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/GSbiwUhthrpVXK0-2N-NjA*
