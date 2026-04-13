# ABACUS 3.3 发布：自动化测试工作流赋能高效研发，为代码质量保驾护航

> **日期**: 2023/04/01
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/IelmHC-Ck4-Stsagu_7HUA
> **提取日期**: 2026-04-13

---

2023年7月12日原子算筹（ABACUS）新版本v3.3发布，本次版本是继2023年4月1日v3.2版本之后的又一个大版本发布，期间经历了五次小版本发布（v3.2.1[1]，v3.2.2[2]，v3.2.3[3]，v3.2.4[4]，v3.2.5[5]）。这种持续的版本迭代和优化，体现了DeepModeling开源社区不断改进和创新的理念。新版本v3.3支持了LibRI的接入，实现了高效率、高并行度的RI模型计算，并已加入若干高阶电子结构计算方法；添加了与ShengBTE的接口，可进行材料的热导性质计算；新增了针对LCAO基组代码开发的HContainer代码模块，便于后续的性能优化，新算法开发和测试。随着新版的发布，同时上线了针对ABACUS的测试报告[6]，可定期地监测其功能和性能，同时新版本中的单元测试覆盖率提升到70%，总体覆盖率提升到80%，为用户提供了更加稳定和可靠的软件体验，也为开发者开源合作中程序的健壮性提供了强力保障。
新功能：自动化测试工作流在这个季度，我们开发了一款自动化测试工作流应用，可定期地批量地执行一些大型测试任务，并提取关键测试指标，以监测ABACUS的功能稳定性和计算性能。此应用基于Bohrium® Apps[7]进行开发，拥有前端界面，可通过网页简单填写参数设置进行测试的运行，并可对选取的指标进行图表展示。当前每日会自动化的运行大量实际算例，并把结果汇总成测试报告发送给开发者，同时也会定期在网上更新测试报告（https://deepmodeling-activity.github.io/abacus-test.github.io/），保障ABACUS的功能和性能。
新功能：接入LibRI，可使用杂化泛函进行MD和RELAX的计算开源程序库LibRI是由中科院物理所任新国研究组的林霈泽博士等人开发，其实现了高效率、高并行度的RI模型计算，并已加入若干高阶电子结构计算方法。LibRI主体部分为抽象RI模型的计算，该数学模型不涉及实际物理信息。LibRI最大的特点在于，对统一RI模型所开发的所有计算技巧，诸多超越传统DFT近似的高阶方法皆可适用。而高阶方法的开发无需考虑程序优化相关代码，只需专注于物理问题。该解耦大大降低了两方面各自的开发难度。对于RI模型的计算，开发团队设计了一系列优化算法，从各方面提高计算速度。同时也设计了一系列并行相关的算法，在并行分配与数据通讯都达到较好的并行加速比。由此，可用较少的计算资源，实现数千原子高阶方法计算。LibRI现已接入ABACUS。对于以数值原子轨道为基组的杂化泛函，可进行电子结构的自洽计算、结构驰豫计算、分子动力学模拟。此外，基于LibRI的低标度RPA与G0W0功能的开发工作也已基本完成，目前正在内部测试中。在ABACUS中，使用LibRI相关的功能，需要在编译过程设置-DENABLE_LIBRI=ON，具体请参考文档[8]。
新功能：添加与ShengBTE的接口
ShengBTE是由深圳大学李武研究员团队[9]开发的求解声子玻尔兹曼输运方程的开源软件包[10]，它主要用于计算体相固体材料和纳米线的晶格热导率。ShengBTE完全无参数，在适用范围内，可以与实验产生出色的一致性。与参数化方法相比，ShengBTE还可用于预测未经表征甚至尚未合成材料的晶格热导率。作为输入，ShengBTE需要二阶和三阶原子间力常数，通常使用DFT软件包（如VASP或Quantum Espresso）获得这些输入。本次，ShengBTE与ABACUS建立接口，可以使用ABACUS借助Phonopy获得二阶力常数，以及借助李武研究员团队开发的thirdorder[11]来获得三阶力常数，最后使用ShengBTE计算材料的晶格热导率，具体可参考线上文档[12]。
测试驱动开发的新模块随着ABACUS代码的单元测试覆盖率的进一步提高，这个季度我们开始采用测试驱动开发（TDD）的开发模式进行新功能开发。测试驱动开发（TDD）是一种软件开发方法，开发人员先进行设计和构建一系列测试，然后编写代码来满足这些测试用例，最后提交PR时同时包含代码和相应单元测试。这种方法可以帮助开发人员更快地发现和修复错误，提高代码质量和可维护性。
新版本中新加入了三个采用该范式开发的模块。module_hcontainer模块是为LCAO基组实空间哈密顿量矩阵便捷存储设计的容器，未来将采用该模块进行LCAO基组代码的新算法开发与重构。module_container模块是为异构计算开发的基础多维张量容器，未来将采用该模块进行GPU异构计算开发。module_nao模块是为ABACUS数值原子轨道及双中心积分功能设计的新模块，未来将采用该模块进行LCAO基组代码的重构。
单元测试覆盖率进一步提升这个版本，我们为module_relax，module_tddft，module_elecstate，module_neighbor等已有模块添加了单元测试。新添加模块采用了测试驱动开发模式，同时具备单元测试覆盖，包括module_container, module_nao和module_hcontainer等。单元测试覆盖率提升到71.3%，进一步使总体代码覆盖率达到80.2%，从而保证了代码的稳定性和正确性。
功能迭代与用户体验改进DeePKS新功能：在当前版本中，进行DeePKS模型的训练时，可添加应力作为标签。此外，已支持ABACUS + DeePKS进行SOC相关的计算。ABACUS+Hefei-NAMD新功能：支持异步交叠矩阵的输出。在ABACUS的OFDFT中实现Luo-Karasiev-Trickey（LKT）KEDF（交换相关泛函），以提高计算材料性质的精度和效率。ABACUS中的rt-TDDFT功能得到持续发展，正确性和稳定性都得到提升。ABACUS中MD功能进一步完善，新增MD过程中 Mulliken-charge 输出功能，优化了NPT功能的压强涨落方式。输出文件中新增了对体系零温(smearing_sigma->0)能量的估计。新增了scf_thr_type参数用于选取实空间或倒空间的密度收敛判据，为用户提供了更灵活的选择。新增密度矩阵混合功能，采用LIBRI计算EXX功能时选用plain和pulay密度混合的效率得到提升。修复了PW基组费米能级输出与LCAO基组不一致的问题。新增了PW基组OpenMP并行支持。新增ABACUS版本号的输出，可使用abacus --version或-v或-V查询使用的ABACUS版本。新增kspacing关键词可分别为晶胞三个方向设置K点间隔的功能。优化文档说明：在新版本的参数说明文档[13]中，对每个参数的说明，使用统一的格式，标注了相应的单位、说明和默认值等。结语新版本的ABACUS在功能强大的同时，始终关注测试的重要性，确保软件的稳定性、可靠性和易用性。随着自动化测试工作流的使用和单元测试覆盖率的提升，不仅保证了软件功能的正确性，同时也为未来的开发和维护工作提供了有力的支持。测试的自动化和规范化，使得软件在迭代过程中始终保持高水平的稳定性和可靠性，大大降低了潜在的风险。我们相信，通过不断完善和严谨的测试，ABACUS将为用户带来更加高效、准确的计算体验，进一步提升用户在科研和工程应用中的工作效率。
快速访问地址ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.3版本的release tag：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.3.0文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
供用户和开发者提问和讨论的地方：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS上手教程（基于Bohrium Notebook）

Notebook 链接：https://nb.bohrium.dp.tech/detail/1037
3.2.0版本后详细更新功能和重构更新列表
v3.2.1添加与Hefei-NAMD程序的接口更新，实现异步重叠矩阵计算 by @lyb9812 in  #2131增加在md_prec_level=1中使用各向同性的NPT系综的功能 by @YuLiu98 in #2197添加在PW模块中使用OpenMP by @Alcanderian in #2070优化电荷密度对称化的效率 by @maki49   in #2171优化RI部分代码 by @PeizeLin in   #2072
v3.2.2添加分子动力学过程中对mulliken电荷文件的追加输出 by @YuLiu98 in #2261添加了新的数据容器结构 by @denghuilu in #2304统一实空间电子密度和势的输出函数 by @sunliang98 in #2203更新分子动力学续算的接口 by @YuLiu98 in #2236调整了输出cube文件的精度 by @sunliang98 in #2276去除relaxation模块中的全局类 by @YuLiu98 in #2335整理了module_ri模块 by @maki49 in #2325
v3.2.3支持ShengBTE软件接口和相关文档及算例 by @Chentao168 in #2413对于orbital-free DFT实现了Luo-Karasiev-Trickey (LKT)动能密度泛函 by @sunliang98 in #2354并入了更加完善的rt-TDDFT代码 by @lyb9812 in #2356、by @ESROAMER in #2423对于杂化泛函中的exact exchange(EXX)项实现了plain以及pulay mixing by @1041176461 in #2183标准化rt-TDDFT计算吸收光谱绘制流程 by @ESROAMER in #2375新的FFT-based球贝塞尔变换方法 by @jinzx10 in #2402实现了STRU文件与DP模型元素种类自动匹配 by @YuLiu98 in #2440增加了版本号输出函数 by @pxlxingliang in #2445增加了密度矩阵mixing功能 by @PeizeLin in #2442
v3.2.4添加可选择scf计算的收敛准则 by @sunliang98 in #2470去除部分全局类：by @maki49 in #2485，#2542，by @haozhihan in #2529，by @Qianruipku in #2537在elecstate中添加获取相关全局类属性的getter函数 by @hongriTianqi in #2480添加和重构程序类的部分接口和输出函数：LCAO_DEEPKS添加接口函数 by @hongriTianqi in #2517，添加输出接口类 by @hongriTianqi in #2562，重构esolver_ks_lcao中的out_dos by @hongriTianqi in #2519将Charge类中的cal_nelec移动到UnitCell by @hongriTianqi in #2575添加用于数值径向函数的类NumericalRadial by @jinzx10 in #2471修改calculation的取值ienvelope和istate为get_wf和get_pchg by @YuLiu98 in #2548支持更多三次样条差值的边界条件 by @jinzx10 in #2540
v3.2.5添加E_KS的输出(sigma->0) by @Chentao168 in #2571为容器添加get_value和inner_most_ptr方法 by @denghuilu in #2620在Gint_inout接口中使用rho/kin_r而不是Charge by @maki49 in #2591将GlobalC:: GridD从global_fp.h移动到sltk_grid_driver.h by @hongriTianqi in #2584在module_nao模块添加新类"RadialSet"和"AtomicRadials" by @jinzx10 in #2585将write_potential移动到module_io by @hongriTianqi in #2582输出pw基组计算的efermi by @YuLiu98 in #2604在module_nao模块添加新类"BetaRadials"和"RadialCollection" by @jinzx10 in #2610增加统一函数输出SCF收敛和费米能量 by @pxlxingliang in #2618从module_esolver模块中删除不必要的模板变量。by @denghuilu in #2621删除“using namespace std”以避免命名空间污染 by @Satinelamp in #2644
v3.3.0tdft增加续算功能 by @lyb9812 in #2628支持读取不匹配的电荷密度 by @YuLiu98 in #2668实现PAW by @wenfei-li in #2633 #2694新增用于LCAO相关计算的基础数据结构“module_hcontainer” by @dyzheng in #2578在vc-md中支持网格不匹配的电荷外推方法 by @YuLiu98 in #2681更新LibRI的内容 by @PeizeLin in #2712去除部分模块中的“using namespace std” by @Satinelamp in #2647 #2660 #2685在球Bessel变换函数中添加求积法的实现 by @jinzx10 in #2678重构radialCollection类，使其可用性增强 by @jinzx10 in #2687修改默认设置，启用容器张量 by @denghuilu in #2673重构2D块并行类Parallel_Orbitals by @maki49 in #2692在NumericalRadial和新球Bessel变换函数中，支持更多的网格类型 by @jinzx10 in #2693去除电荷外推过程中不需要的警告信息 by @YuLiu98 in #2718分开HS矩阵和wfc文件的输出 by @lyb9812 in #2612
相关链接[1]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.1[2]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.2[3]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.3[4]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.4[5]https://github.com/deepmodeling/abacus-develop/releases/tag/v3.2.5[6]https://deepmodeling-activity.github.io/abacus-test.github.io/[7]https://bohrium.dp.tech[8]https://abacus.deepmodeling.com/en/latest/advanced/install.html#build-with-libri-and-libcomm[9]https://ias.szu.edu.cn/info/1116/3192.htm[10]https://bitbucket.org/sousaw/shengbte[11]https://bitbucket.org/sousaw/thirdorder/src/master/[12]https://abacus.deepmodeling.com/en/latest/advanced/interface/ShengBTE.html[13]https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html上下滑动查看更多推荐阅读

---

*Source: https://mp.weixin.qq.com/s/IelmHC-Ck4-Stsagu_7HUA*
