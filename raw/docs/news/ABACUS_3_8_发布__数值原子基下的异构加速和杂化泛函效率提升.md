# ABACUS 3.8 发布——数值原子基下的异构加速和杂化泛函效率提升

> **日期**: 2024/10/08
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/oqp-fX8nEcvKn7193akr7A
> **提取日期**: 2026-04-13

---

ABACUS概述‍‍
原子算筹（ABACUS）是国内自主研发的开源第一性原理计算软件，可根据用户的需求采用平面波基组或数值原子轨道基组进行电子自洽迭代、能带、态密度计算、结构优化、分子动力学模拟、含时密度泛函理论演化等多种计算，此外还支持包含Kohn-Sham DFT、Orbital-Free DFT、Stochastic DFT等多种DFT理论方法。在预测精度方面，ABACUS支持局域密度近似（LDA）、广义梯度近似（GGA）、metaGGA、杂化泛函等多种交换关联泛函，以及结合AI的DeePKS、DeePMD等多种方法。ABACUS开发团队以支持高精度、高稳定性、多平台、大规模计算为建设目标，以开源模式进行线上协同开发，通过构建高通量、跨平台自动化测试工作流，确保ABACUS在功能、性能和可靠性三方面进行快速迭代。
本次版本发布概述
继上季度ABACUS 3.7版本针对特定应用场景进行性能优化并发布测试报告后，ABACUS开发团队收集用户需求，关注用户体验，对ABACUS进行了一系列功能改进和开发。ABACUS 3.8版本对基于数值原子轨道基组（Linear Combination of Atomic Orbitals，简称LCAO）的自洽迭代计算和杂化泛函计算在性能方面进行了重点优化：对包含Gamma点和多k点的LCAO代码进行了异构支持（支持GPU硬件），GPU版本相较于CPU版本性能得到了大幅提升；对LibRI和LibComm进行了版本迭代，提升了杂化泛函计算的效率；结合ATST-tools软件丰富了过渡态搜索方法，提升ABACUS在化学领域应用场景的支持。除此之外，在此版本ABACUS对平面波（Plane Wave，简称PW）和LCAO均实现了电子局域化函数（Electron Localization Function, ELF）分析功能的支持。教程方面，开发团队发布了DeePKS使用的保姆级精品系列教程，以及原子基组对比系列教程（包括固体状态方程和热扩散系数的计算步骤与精度、效率测试），以供用户进行学习和使用。
ABACUS3.8版本发布内容‍‍
基于数值原子轨道的GPU版本
3.8版本的ABACUS支持LCAO基组下的GPU运行，包括单独Gamma点的特殊算法和支持布里渊区多个k点采样的算法。LCAO基组的GPU化主要包含两部分工作，第一部分通过格点积分程序计算局域势部分的哈密顿量矩阵、计算电荷密度以及求力和应力，第二部分是对获得的哈密顿量进行广义本征值求解操作获得体系的特征值和特征向量。ABACUS LCAO基组多卡支持方面，目前支持单计算节点单GPU卡，单节点多GPU卡，多节点多GPU卡。GPU类型目前暂时只支持NVIDIA软硬件。在广义本征值求解器方面，目前已经集成了cuSolver，cuSolverMP，ELPA从而支持单卡和多卡的GPU加速。使用多GPU卡的时候建议尽量使用ELPA作为广义本征值求解器。
具体操作细节请参考：https://abacus.deepmodeling.com/en/latest/advanced/acceleration/cuda.html
编译细节见：https://abacus.deepmodeling.com/en/latest/advanced/install.html#build-with-cuda-support
具体参数见：https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html#device
关于LCAO算法GPU化的arxiv文章可见（https://arxiv.org/abs/2409.09399）
杂化泛函效率提升
ABACUS接入了LibRI的新版本v0.2.0。该版本对核心算法进行了替换。通过提出一种新的张量乘算法，改变了LibRI中每种模式的循环结构，加上与之配套的优化程序，将杂化泛函与RPA的计算时间减少了一个数量级；基于此，在ABACUS中还去除了原有程序中为了加速而引入的两个近似优化：杂化泛函应力的周期性折叠与Cauchy-Schwarz不等式筛选，从而使计算结果更准确、自洽收敛更稳定；另外，本次更新对杂化泛函计算做了两处利用空间群对称性的加速：首先将k点约化至不可约布里渊区，对于多k点的高对称性体系可以大幅减少对角化哈密顿矩阵的时间；之后接入了LibRI-v0.2.1，支持将实空间的精确交换势矩阵约化至不可约区域，使得构建精确交换势的时间在LibRI-v0.2.0新算法的基础上进一步减少数倍。
ATST-Tools更新
ATST-Tools为使用ASE-ABACUS进行过渡态计算提供了即开即用的工作流脚本集，使用户在进行过渡态计算时不需要大量重复的脚本编写工作。继此前首推的CI-NEB计算和AutoNEB计算工作流得到广泛应用之后，ATST-Tools经历了大量迭代，现推出1.5.0版本。该版本重点推出了基于ASE-ABACUS进行单端过渡态计算的工作流套件，包括传统的Dimer法，以及调用Sella过渡态计算库进行基于分部有理函数优化（P-RFO）的高效过渡态计算。同时，在Sella计算库加持下，还可以基于ASE-ABACUS开展内禀反应坐标（IRC）的计算。更新还包括与最新版ASE-ABACUS接口的兼容性，引入基于pymatgen的IDPP插值方法，过渡态和IRC计算案例的更新，以及以DP势为求解器的过渡态计算脚本集等。相关简单教程和Bohrium Notebooks教程链接展示在仓库README中，其中单端法的Notebooks教程计划在近期发布。
ATST-Tools: https://github.com/QuantumMisaka/ATST-Tools
NEB教程：Notebook链接https://dwz.cn/51KflYov
电子局域化函数输出
ABACUS在输入/输出功能上持续优化。对比3.7版本，3.8版本支持了电荷密度实空间的cube文件输出并添加精度控制、电荷密度倒空间二进制格式输出等，不仅可以方便用户进行数据后处理，还可以方便作为高成本SCF计算时续算的检查点。3.8版本原生支持了电子局域化函数的cube文件输出（同时支持ABACUS PW和LCAO功能），同样支持用户自主更改输出精度。电子局域化函数为用户自主进行电子结构分析提供了有力工具，能够更好地支持用户使用ABACUS进行材料、化学应用场景的计算模拟。
具体参数见：https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html#out-elf
DeePKS系列精品教程
DeePKS利用神经网络的修正项来学习基准泛函（如PBE）与目标泛函（如HSE06）之间的能量、力、应力以及能带等标签的差异。这种方法有效地将低精度和高精度的计算结合在一起，利用机器学习技术对低精度泛函的输出进行修正，使得DeePKS方法可以在低精度泛函的效率下获得高精度泛函的结果。自从v3.0以来，ABACUS已经良好支持DeePKS。随着AI4S相关算法在电子结构研究中应用越来越广泛，越来越多的用户开始尝试DeePKS计算。
为了进一步降低ABACUS+DeePKS的上手门槛，ABACUS团队以钙钛矿体系为案例，制作了一系列DeePKS使用的保姆级教程，系统呈现DeePKS模型训练和部署的完整流程，包括算例标签数据准备、模型训练和结果分析。同时，按照由易到难的顺序，这一系列教程从单一元素体系（所有算例包含相同的元素）的能量标签训练出发，逐步扩展到单一元素体系的能量、力、应力和能带等多标签训练，最后过渡到真实的研究体系（包含复杂的元素组成）的能量、力、应力和能带等多标签训练，循序渐进地为读者提供DeePKS上手指导。通过本教程，读者将获得关于DeePKS方法的深入理解，并掌握如何将其应用于实际的DeePKS模型训练和部署。
点击下方小程序或点击推送（ABACUS+DeePKS保姆级实战教程 | 以钙钛矿体系为例）即可上手运行：
合集链接https://dwz.cn/wsZgQFui
数值原子轨道与高斯轨道的对比测试教程
KS-DFT计算中基组选择将极大影响计算的精度和效率。ABACUS所使用的数值原子轨道（NAOs）属于原子基组的一种。原子基组的轨道数量较少，可以在一定的精度保证下大幅提升计算的效率。除了NAOs之外，高斯基组（GTOs）也是常见的原子基组，广泛地应用于分子、表面、晶体和缺陷等体系的计算。GTOs具有良好的解析形式，因此得到了多款软件支持，其中由苏黎世大学等机构开发的CP2K具有一定的代表性。
对比测试可以帮助研究者快速提升第一性计算实践的认知，了解基组、赝势、及其他可变参数等自由度对计算效率和精度的影响，帮助研究者快速选择适合自己感兴趣体系的DFT软件。但对于原子轨道而言，因为各基组实现及支持的技术路线存在较大差异，使得实现平行对比具有较大困难。我们结合CP2K以及全电子软件包ELK，精心呈现了一个完整且详细的第一性原理计算、后处理及结果对比的工作流程。以Si体系的EOS和热导率计算为例，系统地展示了以NAOs、GTOs基组计算时对关键参数进行的收敛性测试，以及如何在多款不同软件中对齐参数和赝势的选择。为了给使用不同赝势计算的结果一个较为准确的标定，我们使用同样展示了如何用全电子软件包ELK进行结果标定。这一系列的教程通过使用ABACUS的NAOs v2.0基组、CP2K的GTOs基组以及ELK FP-LAPW的结果进行系统的测试，帮助熟悉GTOs基组的用户快速建立起对ABACUS的NAOs基组计算结果的认知和信心。
点击下方小程序或点击推送（高斯基组 vs ABACUS数值原子轨道：EOS与热导率的密度泛函计算对比）即可上手运行：
合集链接https://dwz.cn/XTIfjfqj
结语
随着ABACUS的基础功能模块日趋完善，越来越多更加贴合实际应用场景的扩展功能开发工作将陆续提上日程。在这个过程中，ABACUS的使用群体也逐渐增长。团队将继续秉承开源开放的精神，致力于更进一步提升ABACUS的正确性、稳定性、易用性，争取在主要功能上对标国际主流密度泛函理论软件，在一些特色功能上还能有所超越，ABACUS的开源代码开发团队也希望继续获得用户们的支持和帮助。
快速访问地址
ABACUS用户QQ群：759914681
ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.8版本的发行说明：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.8.0
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
ABACUS线上中文文档：https://mcresearch.github.io/abacus-user-guide/
用户与开发者的提问和讨论：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115
ABACUS 3.8版本的公共镜像（基于Bohrium平台）：registry.dp.tech/dptech/abacus:3.8.0
3.7.0版本后功能更新
3.7.1nscf计算中的out_pot输出 @hongriTianqi长度规范TDDFT的电流计算 @ESROAMER极坐标系下的mag输出 @hongriTianqi恢复Exx_Lip并支持lcao-in-pw计算中的out_mat_xc @maki49向HContainer hR添加EXX H(R) @maki49在nscf计算中添加一些信息 @hongriTianqi性能优化：cal_fvnl_dbeta函数优化 @dzzz2001启用deepmd-kit-3.0.0接口 @YuLiu98
3.7.2新增LR-TDDFT功能模块 @maki49LJ势支持多组分计算 @YuLiu98添加deepks_v_delta，改善DeePKS在哈密顿量和能带的训练 @xuan112358LR-TDDFT支持nspin=2计算单态和三重态 @maki49从WFC_NAO文件中读取波段切片以及针对远离HOMO的nocc提供自定义设置，以支持LR-TDDFT。@maki49在LCAO基础下，支持多k点分解的能带电荷密度计算。@AsTonyshment当输出电静态势时同时输出真空能级。@YuLiu98分别输出T, VL, VNL, Hartree和XC项的能带能量。@maki49对力/应力_cc的部分功能实现异构并行加速。@grysgreat当if_separate_k=1时，为多k计算中的部分电荷添加标准化程序。@AsTonyshment支持在lcao基组下的k点并行对角化。@hongriTianqi增加out_dos的输出选项'2'，用于LCAO计算输出PDOS。@Chentao168
3.7.3（用于开发）支持将一般实空间径向函数投影到 PW 基组上：基于 SphericalBesselTransformer 的傅里叶变换@kirk0830使用 PW 基组时，支持分别输出不同 k 点和自旋的部分电荷密度@AsTonyshment如果可能，自动使用 gpu@caic99为 SCF添加以能量为阈值的收敛判定条件 @WHUweiqingzhou为 module_gint 的 CUDA 版本支持多k点计算@dzzz2001根据EXIT文件和关键字设置停止ABACUS计算@YuLiu98
3.7.4更新LibRI v0.2.0 by @PeizeLin添加输出电荷密度cube文件的设置有效数字位数控制 by @kirk0830将diago_dav_subspace模块添加到pyabacus by @a1henu添加T(k)输出的功能，并支持有效数字位数控制（LCAO） @jinzx10
3.7.5自动输出二进制格式的电荷密度 by @kirk0830增加 ELPA 原生的广义特征问题求解器 by @goodchong为 DeePMD 的 esolver 增加帧数与原子的参数 by @YuLiu98 为 Deep potential 增加缩放参数 by @Qianruipku

---

*Source: https://mp.weixin.qq.com/s/oqp-fX8nEcvKn7193akr7A*
