# ABACUS 3.9 发布——平面波基组计算效率大幅提升，新增恒电势模拟功能

> **日期**: 2024/12/31
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/LNNJu5cZoib6AF5av_Y71w
> **提取日期**: 2026-04-13

---

原子算筹（ABACUS）是国内多家单位合作自主研发的开源第一性原理计算软件，支持基于密度泛函理论的电子结构计算和分子动力学模拟。ABACUS支持用户选择平面波基组或数值原子轨道基组进行电子自洽迭代、能带、态密度计算、结构优化等多种功能，此外还支持包含Kohn-Sham DFT、Real-time TDDFT、Stochastic DFT、Orbital-Free DFT在内的多种DFT理论方法。ABACUS支持局域密度近似（LDA）、广义梯度近似（GGA）、metaGGA、杂化泛函等多种交换关联泛函。ABACUS同时为AI辅助算法DeePKS、DeePMD、DeePTB、DeepH等多种方法提供良好的支持。ABACUS开发团队以支持高精度、高稳定性、多平台、大规模计算为建设目标，以开源模式进行线上协同开发，通过构建高通量、跨平台自动化测试工作流，确保ABACUS在功能、性能和可靠性三方面进行快速迭代。
本次版本发布概述
ABACUS 3.9版本对于用户反馈较多的平面波基组的效率问题进行了集中优化。平面波基组求解耗时主要集中在对角化部分，ABACUS团队通过优化Davidson对角化的实现细节，使得Davidson对角化计算效率大幅提升。优化后的ABACUS平面波计算在CPU上耗时可减少一倍以上，计算效率达到国际同类软件先进水平。DCU版本的平面波计算效率也有30%左右的提升。此外，开发团队还开发支持了磁性非共线计算中自旋轨道耦合效应对原子受力和晶格应力的贡献，目前包含SOC的非共线磁性计算的Force和Stress的差分测试均可高精度通过。ABACUS团队还在新版本增加了恒电势模拟的功能并准备了开箱即用的教程，为表面化学的模拟提供更多的工具。新版本还对用户反馈的部分体系弛豫困难的问题开展了优化，目前已经新增了标准的BFGS算法，新的BFGS在测试中表现良好。
ABACUS 3.9版本发布内容
PW基组下Davidson迭代法效率优化
ABACUS中平面波基组（PW）采用迭代法求解哈密顿量对角化，目前支持两种Davidson对角化求解方法，根据是否在Davidson子空间扩展算法中保持正交性分为标准Davidson方法（关键字:ks_solver dav）和非正交子空间的Davidson方法（关键字：ks_solver dav_subspace）, 3.9版本中优化了dav_subspace方法的计算效率，在CPU上的计算效率相比传统的Davidson算法（关键字：ks_solver dav）提升接近一倍，在GPU或曙光DCU上也能得到显著效率提升。目前使用ABACUS的PW基组进行模守恒赝势的计算时，推荐使用的对角化相关INPUT设置为：ks_solver dav_subspace+pw_diag_ndim 2。
图：对于不同的算例，之前的ks_solver=dav，以及v3.9发布的ks_solver=dav_subspace的效率对比
非共线自旋下原子受力和晶格应力计算
非共线电子自旋计算（noncollinear-spin）和自旋轨道耦合（spin-orbit-coupling）均会自动设置nspin=4, 在解析计算原子受力和晶格应力计算中需要额外考虑加入电子自旋非共线和旋轨耦合引发的作用力修正项，3.9版本支持PW基组和LCAO基组对于nspin=4的原子受力（cal_force 1）和晶格应力（cal_stress 1）计算功能, 解析计算结果均能通过严格的能量差分测试。
恒电势法
电催化体系微观尺度计算模拟是探究相关机理不可或缺的研究手段，在实验中，电化学表面反应的工作电极电位由外部电路控制，电势在反应过程中保持恒定。但电极或催化剂材料表面和溶液共同构成的电化学开放系统对计算模拟具有很高的挑战性，在传统的电子结构理论方法中，基于密度泛函理论的第一性原理计算通常处理的是正则系综，即计算模拟电化学反应通常是基于恒定的电子数，是在恒定电荷条件下进行，模拟过程中，材料表面的电荷密度以及相应的电势会发生剧烈变化。计算反应初、末态的电势往往会有很大差别，从而忽略了电势对实验中反应性的影响，很难准确描述一个带电体系基本性质。因此，电化学界面的准确建模，对于理解电极上的电化学和电催化至关重要。这要求电极电位（费米能级）是固定的，而电子总数可以在原子水平上变化。清华大学肖海课题组基于牛顿方法开发了一种高效的全收敛固定电势（fully converged constant-potential, FCP）算法 [1], 其能够高效地将模拟体系收敛到预设的电化学势。我们基于ASE的Python接口，使用ABACUS作为其方法的第一性原理计算器实现了恒电势计算。用户可以点击教程《固定电势方法在ABACUS中的实现 | Bohrium》学习如何基于ABACUS进行恒电势模拟。
结构弛豫中的标准BFGS方法
ABACUS支持对原子位置或晶格做弛豫计算寻找稳定结构的优化功能(calculation relax/cell-relax)，根据用户的Issue反馈，在部分体系中ABACUS已实现的BFGS (Broyden-Fletcher-Goldfarb-Shanno) 算法收敛效率不够高，而结合ASE+ABACUS使用标准的BFGS算法在这些体系的优化更高效。在3.9版本中新增了使用标准BFGS算法进行结构优化计算的功能（关键参数：relax_method bfgs_trad）。直接使用ABACUS进行优化使用更加便利，且会开启电荷密度外插等初猜优化功能，加速relax/cell-relax计算过程中SCF的收敛速度。
结语
用户的反馈是ABACUS不断前进最为宝贵的助力，ABACUS开发团队在3.9版本开发期间针对用户反馈较多的问题，如平面波基组效率不高、非共线计算应力差分误差偏大、希望支持恒电势模拟、部分体系弛豫难以收敛等进行了开发。新版本ABACUS进行平面波计算的效率有100%以上的提升，非共线计算的Force和Stress精确可靠。此外还支持了恒定电势模拟，以及新的BFGS弛豫算法。ABACUS团队计算接下来一个版本会支持并优化更多的弛豫算法。团队将继续秉承开源开放的精神，致力于更进一步提升ABACUS的正确性、稳定性、易用性，争取在主要功能上对标国际主流密度泛函理论软件，在一些特色功能上还能有所超越，ABACUS的开源代码开发团队也希望继续获得用户们的支持和帮助。
快速访问地址
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS 3.9版本的发行说明：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
ABACUS线上中文文档：https://mcresearch.github.io/abacus-user-guide/
用户与开发者的提问和讨论：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
ABACUS用户QQ群：759914681
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115
ABACUS 3.9版本的公共镜像（基于Bohrium平台）：registry.dp.tech/dptech/abacus:3.9.0
参考文献[1] Xia, Z. & Xiao, H. Grand Canonical Ensemble Modeling of Electrochemical Interfaces Made Simple. Journal of Chemical Theory and Computation (2023) doi:10.1021/acs.jctc.3c00237.

---

*Source: https://mp.weixin.qq.com/s/LNNJu5cZoib6AF5av_Y71w*
