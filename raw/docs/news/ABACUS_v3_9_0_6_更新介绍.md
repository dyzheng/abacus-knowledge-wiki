# ABACUS v3.9.0.6 更新介绍

> **日期**: 2025/05/27
> **作者**: 路登辉
> **来源**: https://mp.weixin.qq.com/s/1dUX2DRRdtTRHom1tfq8og
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年5月27日发布v3.9.0.6版本。本次更新在5月13日发布的v3.9.0.5基础上，汇集了来自6位开发者的14个commits（PR的标签从#6130到#6235），包含新特性、Bug修复以及测试改进三大类更新。注：功能迭代版与LTS（Long-Time Support，长期支持版）的区别见LTS版本介绍文章。ABACUS v3.9.0.6版本带来的重要更新平面波基组支持cube格式实空间波函数输出。优化平面波基组电子波函数的输出和读取机制：平面波基组新增对cube格式实空间波函数输出的支持。输入输出规范化与参数更新：统一了波函数文件命名规则，优化了LCAO波函数输出文件名规范，将过时的'bands_to_print'参数更新为'out_pchg'并同步更新相关代码和文档。重要Bug修复和稳定性提升：修复了平面波单精度计算中的段错误问题和'out_chg'参数设置为2时读取函数失败的问题。本次更新完整修改列表如下：01 新特性优化'out_wfc_lcao'参数使用时的输出文件名，用统一规则命名。（PR #6205，代码贡献者@mohanchen）替换过时的'bands_to_print'参数为'out_pchg'并更新相关代码和文档。（PR #6211，代码贡献者@AsTonyshment）
平面波基组支持cube格式实空间波函数输出。（PR #6217，代码贡献者@AsTonyshment）
更新平面波基组电子波函数的输出和读入，用统一规则命名。（PR #6223，代码贡献者@mohanchen）02 Bug修复修复平面波单精度运算中遇到的段错误问题。（Issue #6111）。（PR #6130，代码贡献者@A-006）。修复集成测试中的INPUT参数get_wf相关的输入参数设置问题。（PR #6215，代码贡献者@AsTonyshment）。修复'out_chg'参数设置为2时读取函数失败的问题。（PR #6235，代码贡献者@mohanchen）。03 测试改进以module_base为例实现单元测试的独立化和标准化。（PR #6197，代码贡献者@Critsium-xy）
为RT-TDDFT的GPU实现添加集成测试并修复相关错误。（PR #6201，代码贡献者@AsTonyshment）
修正QO功能的单元测试中临时文件没被及时清理的问题。（PR #6208，代码贡献者@kirk0830）
将module_io、module_hsolver、module_cell的测试独立化。（PR #6218，代码贡献者@Critsium-xy）
将各子目录的测试归属到对应的模块中。（PR #6231，代码贡献者@Critsium-xy）
将Module_Psi、Module_MD、Module_RI的测试独立化。（PR #6232，代码贡献者@Critsium-xy）04 重构暂时将PAW相关代码去除，后期会择机再以更好的代码框架形式实现PAW。（PR#6225，代码贡献者@haozhihan）
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/1dUX2DRRdtTRHom1tfq8og*
