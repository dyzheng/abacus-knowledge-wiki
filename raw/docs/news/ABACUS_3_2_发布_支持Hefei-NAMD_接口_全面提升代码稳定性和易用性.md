# ABACUS 3.2 发布：支持Hefei-NAMD 接口，全面提升代码稳定性和易用性

> **日期**: 2022/10/01
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/lB9Q3JiSuMmipkhd2-_ylA
> **提取日期**: 2026-04-13

---

2023年4月1日原子算筹（ABACUS）新版本v3.2发布，本次版本是继2023年1月1日v3.1版本之后的又一个大版本发布，期间经历了四次小版本发布（v3.1.1[1], v3.1.2[2], v3.1.3[3], v3.1.4[4]）。新版本v3.2支持了非绝热动力学软件Hefei-NAMD（https://hefei-namd.org/code/）的接口，能够对凝聚态体系进行ab initio非绝热动力学的计算。随新版本发布的还有分子动力学后处理程序，能够便捷地进行动力学性质的数据处理及结果分析。同时，新版本上线了标准化性能测试看板，为代码优化相关开发工作提供了标准化的测试流程。新版本中的单元测试覆盖率提升到60%，总体覆盖率达到了76%，为开发过程中程序的鲁棒性提供了强力保障。
此外，我们还在Bohrium Notebook上发布了ABACUS的快速上手案例，方便大家边学边试用。
新功能：与非绝热动力学程序Hefei-NAMD的接口激发态动力学一直是凝聚态物理中的重要问题，在激发状态下，凝聚态体系中的准粒子会发生复杂的相互作用，涉及到不同时间尺度的超快过程，因此，研究凝聚态体系的激发态动力学不仅需要从时间、空间、能量和动量等多个维度对其进行描述，还需要描述不同准粒子之间的动态耦合，而目前商用的第一性原理软件无法满足这样的需求。针对这一问题，中国科学技术大学赵瑾教授团队[5]发展了自主可控的激发态动力学软件Hefei-NAMD[6]，基于面跳跃算法（Surface Hopping）与经典路径近似，初步实现激发态动力学在时间、空间、动量、能量、自旋等多个维度上的描述，并可以研究激发态电子、空穴、激子、声子、极化子等准粒子的动态相互作用。Hefei-NAMD 程序采用模块化架构，包含单粒子动力学、自旋动力学、动量空间动力学以及GW+rtBSE 模块。目前程序使用周期性边界条件，可处理上百个原子，且与密度泛函软件 VASP、Quantum Espresso等存在接口，本次Hefei-NAMD和ABACUS v3.2建立的接口（主要针对局域轨道算法，涉及波函数与局域轨道下的交叠矩阵等信息，用来计算非绝热耦合项和电子跃迁概率）和提供的相关案例，可以进一步拓宽Hefei-NAMD的使用范围。（by涂又友和郑奇靖等同学）
新功能：分子动力学后处理程序为了方便使用分子动力学用户进行数据的后处理，我们本次推出了分子动力学后处理程序CANDELA[7]。CANDELA使用C++语言，目前支持ABACUS、Quantum Espresso、VASP等多种分子动力学轨迹的输出文件格式。本次版本提供了径向分布函数、静态结构因子和均方位移三种分子动力学轨迹的分析功能。其中，径向分布函数、静态结构因子两种分析支持MPI并行。网站上也提供了完整的文档、测试与例子供用户使用。
AI辅助算法功能的提升及优化ABACUS+DeePKS支持能带学习
在ABACUS的电子结构计算中使用DeePKS方法，可以通过深度神经网络学习高阶泛函的计算精度，从而极大降低高精度泛函的计算量。本次新版本增加了能带学习功能。具体方法为提取目标泛函每个k点的能隙作为标签，并加入DeePKS模型的训练。测试结果表明多k点能隙标签的加入能够帮助DeePKS较为准确地复现目标泛函的能带、能隙及态密度。（欧琪等完成）
ABACUS+新版本DeepH
由清华大学物理系的段文晖院士、徐勇教授团队开发的DeepH方法能实现由材料构型快速、高精度地预测密度泛函理论哈密顿量，可极大加速电子结构计算。DeepH方法充分利用了电子性质的局域性原理，只需要利用小体系数据集训练的模型便可以在大尺度材料体系给出准确预测。近来，开发团队基于先前的DeepH方法，发展了一种普适的E(3) (三维欧几里得群) 协变的神经网络架构DeepH-E3[8]，能更好地处理对称性要求，将DFT哈密顿量的预测精度提升至亚meV。新版本ABACUS已支持该功能接口。（李贺等完成）
提升ABACUS+DP-GEN易用性
近年来广泛流行的Deep Potential Molecular Dynamics（DPMD）需要采用第一性原理计算产生的数据作为标签。目前ABACUS结合DP-GEN（采用平面波或数值原子轨道基矢量均可）已经大规模的用于产生DPMD势函数，本次版本更新优化了DP-GEN中使用ABACUS的体验，采用FP做第一性原理计算时会基于STRU文件的定义复制赝势和轨道文件，在多元素混合的大模型训练中减少冗余文件的产生。（彭星亮等完成）
其他功能优化完善对称性分析模块，实现电子密度的倒空间对称化
在v3.1版本及之前版本，对称性分析模块对于某些特殊的布拉维格子和点群结果会判断错误，并且对于某些体系的第一布里渊区进行对称性分析时，存在k点简化不够彻底的情况，新版本对所有对称性分析代码进行了全面的检查和错误修复。此外，之前的版本对电子密度的对称性操作都是在实空间进行的，新版本支持在倒空间对电子密度进行对称性操作，该功能支持平面波和数值原子轨道基矢量计算，使得电子迭代得到的结果更加稳定。（曹宇完成）
DFT+U算法的优化和稳定性提升
本次3.2版本对DFT+U算法进行了大幅度的优化，提升了DFT+U方法的稳定性，添加了对on-site density matrix独立做mixing的功能，修复了做结构优化有时候会意外中止的情况，新的DFT+U代码在电池材料等体系做了系统测试，目前DFT+U功能已较为稳定。（李文菲完成）
支持国产DCU硬件上进行平面波基矢量的KS方程求解
在3.1版本支持GPU硬件的基础上，本次新版本支持在国产DCU硬件进行平面波基矢量的Kohn-Sham方程求解，以及后续原子受力和应力的计算，支持的交换关联泛函包括LDA、GGA和meta-GGA。（路登辉和韩昊知完成）
优化的OpenMP并行效率
ABACUS的OpenMP并行计算性能在过去几个月持续增长。我们推荐使用单计算节点提交ABACUS v3.2版本的LCAO基组计算任务的用户尝试OpenMP多线程并行的并行策略。执行命令为"OMP_NUM_THREADS=ncores mpirun -np 1 abacus" ，其中ncores为该节点上的物理核心数。预期可以得到的提升为：1）在v3.2版本之前，对于二维材料或含真空层体系，如果真空层沿着z方向，则使用MPI并行计算时并行效率较低。但是，使用v3.2版本的用户可以使用OpenMP多线程进行计算，避免了手动调整体系坐标方向的不便利。2）OpenMP多线程并行方案相比MPI多进程并行方案，消耗的内存更低，计算性能更高。（商汤科技HPC团队完成）
rt-TDDFT功能的持续完善
ABACUS的real-time (rt) TDDFT功能目前仍在发展，过去三个月，采用rt-TDDFT进行吸收谱测试功能已趋于完善，ABACUS开发团队系统的重构了TDDFT的所有输入参数，修复了多k点运行时存在的bug，添加了单元测试和完整性测试，预期不久的将来rt-TDDFT功能将正式被启用测试。（李源波和赵昊天等完成）
代码框架重构基本完成
本季度我们对src目录下的代码持续进行重构，目前source文件夹下已经按照功能分为如下模块：module_base（提供基本函数操作）、module_basis（包含原子轨道基矢量模块module_ao和平面波基矢量模块module_pw）、module_cell（包含读入晶胞、原子位置、赝势、对称性分析、k点、寻找近邻点等功能）、module_elecstate（存储电子结构信息）、module_esolver（提供Kohn-Sham DFT、Orbital-Free DFT、Stochastic DFT、rt-TDDFT、DPMD等功能的计算流程）、module_hsolver（提供平面波和局域轨道基矢量下的哈密顿量求解器）、module_io（管理输入输出操作）、module_psi（存储多种硬件下的电子波函数）、module_relax（做原子结构弛豫）、module_md（做分子动力学模拟）、module_hamilt（计算体系哈密顿量）等。（郑大也等完成）
单元测试覆盖率的提升和自动测试工作流建立
通过为ABACUS已有代码新增单元测试，我们更加全面和系统地测试代码中的相关模块和功能，从而发现和修复了代码中的潜在问题和漏洞。这些单元测试可以模拟各种情况和场景，包括边界情况、异常情况等，有效提高了软件的可靠性和稳定性。大幅提升的单元测试覆盖率提升了v3.2版本的稳定性和可靠性。更有来自国内外优秀的志愿者积极参与进了为ABACUS添加单元测试的工作，其中包括北卡罗来纳大学的周瑞祎同学和北京科技大学的吴梦远同学等。开发了一个自动化的测试流程，定期地执行测试任务，对ABACUS的功能和计算性能进行监控，保障其功能和性能的稳定。（赵天琦和彭星亮等完成）
Bug修复、安装和编译等事项
我们在从3.1.1到3.1.4的小版本发布过程中，持续修复了多处bug。同时，我们也通过自动内存检测报告，修复了多处内存泄漏，对一些内存占用情况进行了优化，并且运行过程中程序会自动记录一些重要的内存消耗并显示在输出文件里。在安装和编译方面也保持进展。具体可参考每个小版本的发布日志。（蔡淳和白晓旷等完成）
用户体验升级随着软件功能的逐步完善以及稳定性的逐步提升，越来越多的用户开始使用 ABACUS，我们根据收集到的用户反馈，在3.2版本里进行了如下用户体验方面的改进：
优化了电子自洽迭代流程中的参数
1）在此前的版本中，用户在计算含金属元素体系时需要不断调节 mixing_beta 和 mixing_gg0等电子密度混合方法的参数。此次新版本，我们优化了默认参数的设置，使之能够根据体系自动调优，减少了手动调节的困扰。如果您仍然遇到收敛问题，请提交Issue向我们反馈，帮助我们进一步优化。2）新版本里，bx/by/bz参数的默认值根据体系的大小进行了自动优化，用户不需要再自行设置该参数。（郑大也完成）
优化了输入参数
1）自动根据存放原子构型的STRU文件统计元素种类，用户不需要再设置INPUT中的ntype参数，但通过设置该参数屏蔽STRU文件中部分元素的特殊用法依然支持。2）将scf_nmax的默认值由50改为100。3）允许在STRU文件中为每种元素或原子设置初始磁矩。4）增加了输入参数out_mat_t和out_mat_dh，用于输出LCAO下的动能矩阵以及H导数。5）优化了exx相关输入参数的默认值，并在文档中补充相关知识。6）为轨道生成功能增加了一系列关于贝塞尔函数的输入参数。7）新增和重新命名了部分MD输入参数，将out_force重命名为dump_force，新增dump_vel,dump_virial。8）增加输入参数out_app_flag，控制输出矩阵是追加还是覆盖（包括out_mat_r, out_mat_hs2, out_mat_t, out_mat_dh）。9）增加两个输入参数md_prec_level和ref_cell_factor，控制cell可变的MD的精度。(孙亮、刘裕、郑大也等完成)
优化了输出文件
1）将程序输出的电荷密度文件修改为了能直接用Vesta软件可视化的cube文件格式（SPIN1_CHG.cube），用于程序续算的密度文件也已调整为相应格式。2）out_mul参数控制的"mulliken.txt"输出文件中包含了原子磁矩信息，支持共线磁矩和非共线磁矩两种情况，帮助用户更好分析磁性体系的计算结果。3）优化了MD的输出文件（MD_DUMP命令），如果在MD中设置out_mat_r 1，每一步MD都会在matrix目录下输出一次R矩阵，文件为*_data-rR-sparse.csr。4）修复了nscf计算中输出带隙的数值问题。5）优化了原子过于靠近时屏幕上的WARNING信息。6）为TDDFT增加了输出dipole的功能。7）修复了没有istate.info输出文件的问题。8）修复了out_mat_hs2,out_mat_r会追加输出而非覆盖输出的问题。9）将out_mat_hs和out_wfc_lcao的输出由覆盖改为追加，方便对接Hefei-NAMD。10）修复了out_pot=1的功能，将有效势的输出格式由SPIN_POT改为SPIN_POT.cube。11）在MD过程中输出所有的能量项，将MD中输出的能量单位统一为Ry。12）统一MD和scf中能量输出的格式。13）修复了out_mat_hs输出不同k点矩阵的功能。(孙亮、刘裕、郑大也等完成)
快速上手使用ABACUS在Bohrium Notebook上，我们准备了ABACUS的快速上手案例，大家可以扫描下方二维码（或点击文末阅读原文跳转）直接体验：

结语在GPT-4的浪潮来袭背景下，结合机器学习的电子结构计算功能更加的让人充满期待。相信不久的将来，AI辅助的原子和电子计算将为科学研究提供更加精准、高效的工具。但在那一天到来之前，我们还需要把当下的原子和电子尺度模拟软件平台ABACUS打磨得更加稳定、更加功能强大。本次v3.2版本的发布，我们衷心感谢中科大赵瑾老师团队的帮助和信任，希望接下来能一起推动国产电子结构软件的发展。此外，我们ABACUS开发团队还将持续的致力于推动AI算法、新功能、高性能计算、程序架构、单元测试、自动测试等各方面的稳步更新，全方面提升稳定性和易用性。我们也希望通过举办哥伦布训练营这样的类似活动，能够让更多用户使用到可靠稳定和功能强大的第一性原理软件，甚至能够参与到发展国产第一性原理软件的队伍中来。
| 快速访问地址
ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.2版本的release tag：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.0
文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
供用户和开发者提问和讨论的地方：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS使用教程（基于Bohrium Notebook）
https://bohrium.dp.tech/notebook/722c84cb234841e29451b16e4578f260
| 3.1.0版本后详细更新
功能更新列表
v3.1.1在多个硬件平台的计算中添加对单精度计算的支持 by @denghuilu in #1729 #1763 #1767为平面波基矢量下的Meta-GGA添加多硬件平台计算的支持 by @denghuilu in #1733添加在ROCm上进行计算的支持（当前仅限于PW基组）by @denghuilu in #1726在DeePKS的计算中添加对NSCF计算以及多k点能带训练的支持 by @ouqi0711 in #1746 #1731在Gint_k::folding_vl_k、OperatorLCAO::folding_fixed和Local_Orbital_Charge::cal_dk_k的计算中添加OpenMP的支持 by @Alcanderian（来自商汤科技HPC团队） in #1764 #1772 #1773在+u的计算中增加对占据矩阵（occupation matrix）的混合 by @wenfei-li in #1743添加支持使用lj/dp势进行relax和cell-relax的计算 by @YuLiu98 in #1762添加tddft中计算相关的参数td_print_eij（输出矩阵元e_ij）和td_edm（设置计算密度矩阵的方法） by @lyb9812 in #1789
v3.1.2添加out_mat_t函数以输出动能矩阵 by @wenfei-li in #1874优化cal_psir_ylm函数 by @Alcanderian in #1875添加DeePKS+SOC算例 by  @ouqi0711 in #1866优化bx/by/bz的默认值 by @dyzheng in #1861添加rho_init和Charge_Mixing中的OpenMP并行计算功能 by @Alcanderian in #1847优化cal_force_cc和cal_force_scc计算时的OpenMP并行功能 by @Alcanderian in #1840重用ylm数组以避免重新分配内存空间 by @caic99 in #1837在每个MD步输出R矩阵 by @1041176461 in #1825添加加载DeePKS模型的SOC计算功能 by @ouqi0711 in #1814添加处理INPUT文件中数字表达式序列的函数功能 by @1041176461 in #1801
v3.1.3新增输出哈密顿量矩阵对原子位置求导的功能 by @wenfei-li in #1880新增在TDDFT计算中输出电极矩功能 by @lyb9812 in #1887新增在TDDFT计算中支持多电场模拟功能 by @1041176461 in #1889修改了数值原子轨道基组生成功能中INPUT文件的贝塞尔函数相关控制参数名 by @PeizeLin and @dyzheng in #1891优化代码细节提升了程序性能 by @caic99 in #1885, @dyzheng in #1895, @Alcanderian in #1901新增POC版本测试报告https://github.com/deepmodeling/abacus-develop/discussions/1948
v3.1.4优化了对赝势文件的psi初始化的内存消耗 by @dyzheng in #1950减少了SDFT后处理中的内存消耗 by @Qianruipku in #1991为 PW_Basis_K 添加了OpenMP并行 by @Alcanderian in #1998Symmetry中添加了一些新功能和单元测试，并修复了一些问题 by @maki49 in #1904优化了 mixing_beta 和 mixing_gg0 的默认设置 by @dyzheng in #2036
v3.2.0添加了测试输出专用的宏(__DEBUG) by @dyzheng in #2076根据Hefei-NAMD接口适配了输出格式 by @lyb9812 in #2085增加了矩阵输出的格式控制参数 by @YuLiu98 in #2115对于变胞动力学模拟实现了三种不同精度 by @YuLiu98 in #2123增加了libxc6.1的支持 by @caic99 in #2079添加了Hefei-NAMD接口使用文档 by @lyb9812 in #2106添加大量单元测试 by @yuhuan12 in #2050 #2066 #2138；by @jinzx10 in #2073；by @hongriTianqi in #2077 #2081 #2091 #2116 #2118 #2121；by @KCJ2000 in #2059 #2117；by @dyzheng in #2088；by @SeptemberMy in #2098 #2126；by @Qianruipku in #2109；by @haozhihan in #2140；by @wenfei-li in #2093相关链接[1]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.1.1[2]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.1.2[3]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.1.3[4]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.1.4[5]http://www.hfnl.ustc.edu.cn/detail?id=11448[6]https://github.com/QijingZheng/Hefei-NAMD[7]https://github.com/MCresearch/Candela[8]https://github.com/Xiaoxun-Gong/DeepH-E3上下滑动查看更多推荐阅读

---

*Source: https://mp.weixin.qq.com/s/lB9Q3JiSuMmipkhd2-_ylA*
