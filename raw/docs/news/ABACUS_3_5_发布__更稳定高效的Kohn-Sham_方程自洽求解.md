# ABACUS 3.5 发布——更稳定高效的Kohn-Sham 方程自洽求解

> **日期**: 2023/12/29
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/qrCMik68qZMwg78ZdnNIBA
> **提取日期**: 2026-04-13

---

原子算筹（ABACUS）是源自国内的开源第一性原理材料计算软件，主要实现的是基于量子力学的密度泛函理论（Density Functional Theory，简称DFT）计算功能。作为国内开发人数众多以及更新迭代快速的材料计算软件，ABACUS能同时支持平面波和数值原子轨道两种基组，并且支持多种DFT理论框架算法如Kohn-Sham DFT、Orbital-Free DFT、Stochastic DFT等。ABACUS目前已初步具备各种场景下的高效计算能力和面向电子和原子尺度新算法开发的较大灵活性。例如，ABACUS与近两年兴起的DeePKS（AI辅助泛函）、DP-GEN（主动学习生成势函数）、DeepH和DeePTB（AI辅助构造哈密顿量）等机器学习原子尺度新算法和软件结合，可以进一步提升电子和原子尺度计算的精确度和效率，并且已为最新发布的DPA-2原子大模型提供了数十万个由DFT计算生成的训练数据。ABACUS还持续的提供多种后处理工具接口支持结合其他科学计算软件完成一些更复杂的工作流，支持多种国产高性能集群并行计算，并在部分功能上实现了GPU/DCU异构加速。过去三年，ABACUS项目涌现出了许多优秀的年轻开发者和热心用户，相信在他们的帮助下，ABACUS的稳定性和易用性在新的一年里还会不断提升。接下来，随着软件框架的不断优化和重构，ABACUS面向AI新算法和国产高性能机器会持续推陈出新、这些特点使得ABACUS在面向材料和物质科学研究和相关落地的工业应用中展现出了巨大的应用前景。2023年12月29日原子算筹（ABACUS）新版本v3.5发布。本次版本是继2023年10月07日v3.4版本之后的又一个大版本发布，期间经历了四次小版本发布（v3.4.1[1]，v3.4.2[2]，v3.4.3[3]，v3.4.4[4]）。在v3.4版本重构后的代码基础上，v3.5版本主要围绕Kohn-Sham方程自洽求解这个密度泛函理论计算的核心功能展开重构和优化工作，众多开发者针对不同应用场景对该计算过程进行了深度优化。例如，为了尽可能降低ABACUS电子自洽迭代的收敛步数，团队成员大幅改进了电荷密度混合模块的算法，显著改进了磁性材料计算的收敛稳定性。此外，使用超软赝势可以大幅度降低求解Kohn-Sham方程所需要的能量阶段值，团队成员实现了平面波基组下的超软赝势，包括求力，求应力和平面波下的各种并行方案都已通过测试。基于Kohn-Sham方程的稳定高效求解，我们对半导体材料计算、合金材料计算、电池材料计算三个实际应用场景进行了针对性的代码开发和优化，并发布基于自动化的测试工作流测试并生成的五份应用场景测试报告。为进一步降低更多ABACUS用户的使用门槛，开发团队启动了ABACUS赝势-轨道库建设项目，计划逐步向用户开放赝势测试工作流、前五周期元素推荐赝势包和测试结果、前五周期元素推荐赝势-轨道组合和测试结果等文件和数据。此外，新版本还新增了固定原子磁矩的功能，修复了把数值原子轨道基用平面波基展开（LCAO_in_PW）后进行自洽计算的功能，大幅优化了在ABACUS多种基矢量计算下的Wannier90接口功能。
升级电子自洽迭代中的电荷密度混合算法ABACUS新版本全面优化了电荷密度混合算法。新版本不再使用简单的Kerker预处理，转而使用更为有效的Thresh预处理策略。此外新版本采用电荷密度、磁密度的分开混合新算法替换不同自旋分量密度混合的旧算法。针对非共线磁性计算，新版本不仅实现了电荷密度、磁密度的分开混合的传统DIIS方法，还实现了角度混合的全新算法，为解决传统DIIS方法难以正确找到非共线磁矩基态的问题提供了新的选择。经过大量的测试，我们发现新算法极大提升了ABACUS在自洽计算中，尤其是面对磁性体系的收敛性表现。实现平面波基组支持超软赝势计算的功能ABACUS新版本新增了平面波基组下对超软赝势的支持，并且实现了原子受力和晶格应力的计算。超软赝势可以降低平面波基组对能量截断值目前ABACUS支持读取upf201格式的超软赝势文件，可以采用LDA和GGA两类交换关联泛函，支持非自旋极化和自旋极化计算（nspin = 1/2）。
相关算例可以参考：https://github.com/deepmodeling/abacus-develop/tree/develop/examples/ultrasoft/bcc_Fe
实现自适应的自旋约束密度泛函算法（DeltaSpin）ABACUS中的DeltaSpin功能实现是基于中国工程物理研究院研究生院徐贲团队已发表的理论方法：A self-adaptive first-principles approach for magnetic excited states[5]，可实现自旋约束的DFT计算。尽管已发表的DeltaSpin功能主要针对非共线磁性体系，但其在共线磁性体系计算中完全适用，因而ABACUS中的DeltaSpin功能对两者都有完整实现。此外，ABACUS中的DeltaSpin功能实现是基于数值原子轨道基组，因此也有潜在的用于大体系磁性计算的优势。
使用方法请参考：
Notebook链接https://nb.bohrium.dp.tech/detail/18421733825
优化Wannier90软件接口我们对Wannier90接口进行了重构，现支持PW、LCAO_in_PW及新增的纯LCAO计算方法。LCAO_in_PW适用于小体系，通过提高ecutwfc可提升精度。纯LCAO方法则采用格点积分，加快了大体系计算速度。所有方法均支持电子非共线自旋计算。同时，我们修复了一些bug，并增加了每个输出文件的控制开关。
修复数值原子轨道在平面波基组下展开计算功能（LCAO_in_PW）ABACUS LCAO_in_PW功能为数值原子轨道在平面波基组下展开，进行波函数相关计算的特殊basis_type。基于ABACUS 3.4.0版本中实现的psi_initializer模块支持平面波基组使用数值原子轨道进行初始化，本次更新修复了ABACUS的LCAO_in_PW功能，支持nspin = 1/2/4实现完整的SCF计算流程，同时修复后的该功能也支持了ABACUS和wannier90的接口。
新增应用场景测试报告为了方便ABACUS的新老用户随时评估ABACUS软件在不同的应用场景中的精度表现，ABACUS开发团队对一系列相关材料体系进行了系统化的测试，相关的测试报告结果可在网页端查看：https://deepmodeling-activity.github.io/abacus-test.github.io/。当前包含：平面波（PW）/数值原子轨道（LCAO）基组在不同的编译环境和并行方式下的测试；结合DFT+U功能计算电池材料电压的测试；结合HSE杂化密度泛函计算半导体材料带隙的测试；对不同元素和合金体系的状态方程（EOS）/结构优化（RELAX）/电子自洽计算（SCF）等计算正确性的测试；以及对一些基础数学函数的精度测试，主要围绕双中心数学积分算法，对球贝塞尔函数、球贝塞尔变换及涉及到的底层数学函数进行多平台的算法、机器精度测试。随着测试报告的不断完善，用户和开发者也能及时获得更好的参考信息。
建设ABACUS赝势-轨道库为了使得ABACUS用户易于获取具有更加高计算精度和计算效率赝势和数值原子轨道，进一步降低ABACUS的使用难度，并为特殊体系赝势-数值原子轨道测试提供快速测试，ABACUS-AISI开发团队启动了ABACUS赝势-轨道库（ABACUS Pseudopotential-Numerical Atomic Orbital Square, APNS）建设。在当前版本的APNS项目中，支持“指定体系->Materials Project结构自动拉取->测试文件自动生成与打包”工作流程，支持ABACUS基于basis_type pw的赝势大规模测试。后续更新将按项目建设进度依次向用户提供前五周期元素推荐赝势包与测试结果、推荐赝势配套数值原子轨道包与测试结果等。
如用户有自行测试需求，请参考仓库README进行配置：https://github.com/kirk0830/ABACUS-Pseudopot-Nao-Square
结语ABACUSv3.5.0的成功发布离不开开源社区内开发者和用户的支持，感谢开源社区开发者们的集体贡献，我们才能不断推进软件的性能，优化用户体验，并努力确保每一次更新都能带给用户实质性的提升。感谢用户对ABACUS的持续支持与信任，这是ABACUS不断前进的最大动力。
快速访问地址ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.5版本的release tag：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.5.0
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
供用户和开发者提问和讨论的地方：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussionsFAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS使用教程合集：
Notebook链接​https://nb.bohrium.dp.tech/detail/5515465115‍
3.4.0版本后详细更新功能和重构更新列表
v3.4.1实现PAW的并行化 by @wenfei-li in #3054初始化vnl中的uspp部分 by @YuLiu98 in #3045实现PAW的nspin = 2 by @wenfei-li in #3059更新PAW的能量计算 by @wenfei-li in #3077将所有esolver输出的力和应力统一为相同的格式 by @YuLiu98 in #3067为DensityMatrix添加一些单元测试和注释 by @WHUweiqingzhou in #3041将force/stress_symmetry通用化为symmetrize_vec3/mat3 by @maki49 in #3022更改某些函数中#include的顺序 by @Satinelamp in #3008混合模块 by @Qianruipku in #2998模板化ESolver_KS_LCAO，统一ops/opsd, psi/psid；Davidson算法支持实数 by @maki49 in #3037支持gint_kernel_rho的不对称DM by @maki49 in #3087
v3.4.2修复 symmetry_prec by @maki49 in #3096在命令行和运行_scf日志中输出硬件信息，by @denghuilu in #3127改进 kerker 预处理器的实现 by @WHUweiqingzhou in #3133实现 deltaspin by @hongriTianqi in #3050EXX-DM by @maki49 in #3068
v3.4.3完善了与PAW相关的⼀系列功能 by @wenfei-li in #3160, #3164, #3178, #3192优化了sKG函数 by @Qianruipku in #3145添加了initsto_ecut关键词 by @Qianruipku in #3149优化了tensor的表现 by @denghuilu in #3171优化了HContainer by @dyzheng in #3162加⼊了库伦势的计算 by @Qianruipku in #3214CG法⽀持双精度 by @maki49 in #3153修改了对称性分析相关的关键字默认值 by @pxlxingliang in #3175, #3193PW_Basis_Big类继承PW_Basis_Sup by @YuLiu98 in #3218
v3.4.4实现新的磁性计算密度混合算法 by @WHUweiqingzhou in #3226实现共线（collinear）体系的DeltaSpin计算 by @hongriTianqi in #3220实现PAW的force计算 by @wenfei-li in #3238实现使用mgga设置nspin=2时的stress计算 by @wenfei-li in #3263添加电导率计算中对smearing方法（cond_smear）的设置 by @Qianruipku in #3282使用类hartree的形式来统一drho的定义 by @WHUweiqingzhou in #3258简化esolver_of.cpp by @sunliang98 in #3248封装所有的HContainer对象 by @dyzheng in #3213重构电荷插值相关代码 by @Qianruipku in #3250在球Bessel函数中实现一个更好的zero-finding方法 by @jinzx10 in #3269添加参数sc_scf_nmin ，用于控制进行旋转约束之前的最小scf步长 by @hongriTianqi in #3270重构cusolver by @A-006 in #3261优化Deepks计算的性能 by @dyzheng in #3256重构构型弛豫计算 by @maki49 in #3247
相关链接[1]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.4.1[2]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.4.2[3]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.4.3[4]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.4.4[5]https://link.springer.com/article/10.1007/s44214-023-00041-1

---

*Source: https://mp.weixin.qq.com/s/qrCMik68qZMwg78ZdnNIBA*
