# ABACUS 3.4 发布：代码重构助力开发者加入，性能提升推动大模型生产

> **日期**: 2023/10/07
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/_JFryTw58DMdqINdfAFoZw
> **提取日期**: 2026-04-13

---

2023年10月7日原子算筹（ABACUS）新版本v3.4发布。本次版本是继2023年7月13日v3.3版本之后的又一个大版本发布，期间经历了四次小版本发布（v3.3.1[1]，v3.3.2[2]，v3.3.3[3]，v3.3.4[4]）。为助力开发者加入，ABACUS开发者团队完善并发布了一系列针对开发者和使用者的中文文档，方便感兴趣的研究者从零开始学习第一性原理软件开发和使用，并且在Bohrium Nobebooks上实现了上手案例。西湖大学刘仕教授团队与北京科学智能研究院、深势科技合作，使用ABACUS完成所有第一性原理计算，助力开发了用于钙钛矿氧化物的通用力场模型UniPero。新版本还实现了以ABACUS数值原子轨道文件初始化平面波基函数的新功能，优化了NPT系综的分子动力学功能，修复了Wannier函数的生成和对称性分析等功能中的若干Bugs。新版本还启用了重构后更高效和可靠的数值原子轨道双中心积分算法，重构了数值原子轨道基组下的哈密顿量和密度矩阵基础数据结构和代码框架，多k点计算中MPI并行效率显著提升，同时方便后续更加灵活地开发新算法。此外，为了降低ABACUS的安装门槛，我们添加了ABACUS安装工具链，有益于用户在不同环境下快速安装部署ABACUS。本次版本更新还增加了与国际上较常用的软件包ASE和USPEX的接口，以及添加了ABACUS对一系列实际应用场景的测试，包括电池材料体系和半导体体系。为了提升软件的稳定性，我们还加入了一些针对基础数学函数的精度测试。
从零学习第一性原理软件开发：ABACUS开发入门文档为进一步促进ABACUS的开源，鼓励国内从事第一性原理相关专业工作和学习的科研人员积极了解、学习和从事第一性原理软件的开发工作，降低第一性原理软件开发门槛，弥补国内第一性原理、凝聚态材料计算和量子化学从课本到动手实践间教学的缺口，扩大ABACUS软件开发者范围，在国内建立良好的第一性原理软件开源模式开发生态，ABACUS开发者团队精心准备了对外公开的13篇ABACUS代码阅读入门文档（本次主要针对平面波基组代码），5篇开发者规范文档（代码规范、格式化工具、注释规范、Issues提交和处理规范、线上文档参数撰写规范），以及20余篇ABACUS入门使用的中文文档，这些文档基本都已在Bohrium Notebooks上实现上手案例。文档内容的组织和设计可以降低开发者对于第一性原理软件从使用到开发之间的认知壁垒，为了解基本第一性原理知识和C++编程的读者的第一次在第一性原理领域从事开源软件的开发提供了向导。具体内容除了基本的代码释义，还包含部分C++编程技术简介、第一性原理知识回顾、开发环境搭建、Pull Request（代码修改合并）提交、单元测试等等。从平面波基函数方法到数值原子轨道基函数的基本SCF工作流，从代码细节选讲到程序框架整体设计理念的讨论在文档中穿插组织，同时设置开放性提问供读者思考。
开发者文档已经在GitHub和Gitee pages同步发布：GitHub：https://mcresearch.github.io/abacus-user-guide/develop-path1.htmlGitee：https://mcresearch.gitee.io/abacus-user-guide/develop-path1.html
飞书文档目录（互联网开放）：https://ucoyxk075n.feishu.cn/docx/AQ3TdY6FaoWzuQx5BHmcjlB2nPg
ABACUS中文文档：GitHub：https://mcresearch.github.io/abacus-user-guide/Gitee：https://mcresearch.gitee.io/abacus-user-guide/
Bohrium Notebooks案例广场: ABACUS使用教程合集

链接：https://nb.bohrium.dp.tech/detail/5515465115

助力开发通用力场UniPero基于DPA-1模型的新力场模型能够准确预测钙钛矿氧化物的分子动力学模拟和相变顺序。西湖大学刘仕教授团队与北京科学智能研究院、深势科技合作，采用ABACUS完成所有第一性原理计算，构建了较为精炼的训练数据集，UniPero能够近乎完美的拟合训练数据集中的构型能量与原子力。研究团队已公开发布用于钙钛矿氧化物的训练数据集、力场模型以及相应的力场性能自动测试流程，为UniPero的进一步发展与完善提供支持。前期报道请看：DP+ABACUS还能干这个：钙钛矿氧化物通用力场UniPero
文章链接：https://arxiv.org/abs/2309.06391
模型下载：https://www.aissquare.com/models/detail?pageType=models&name=DPA-1_perovskite_oxides
Notebook教程：
链接：https://nb.bohrium.dp.tech/detail/6516485150
ABACUS安装工具链为方便不同环境的主机、服务器用户方便，高效地配置、安装ABACUS的依赖库，进而编译使用ABACUS，以便于ABACUS的多平台推广，我们在本版本ABACUS正式推出了ABACUS安装工具链脚本集。用户可以在ABACUS仓库的toolchain文件夹下找到工具链[5]，并基于工具链在线或离线地编译安装ABACUS的依赖库。工具链将自动识别机器的硬件情况，并支持在Intel-OneAPI等Intel编译器与数学库环境下基于intel工具链编译安装ELPA、 LibXC等；在gcc环境下编译安装OpenMPI/MPICH、OpenBLAS、ScaLAPACK、ELPA、LibXC等；自动下载配置CEREAL、LibTorch、Libnpy等其他依赖库等一系列编译安装操作，并能在编译过程中保持编译环境的一致性。目前工具链经过多次测试改进，已更新至2023.4版本，并仍在持续开发中，其默认设置已经能满足大部分用户对于ABACUS快速高效安装的需求，并保留给用户很大的安装自由度，更多高级配置方式等待用户探索。
ABACUS与ASE和USPEX软件对接ASE[6] (Atomic Simulation Environment)：ASE和众多分子模拟软件具有灵活接口，为用户提供基于Python编程语言的工作流搭建平台，同时聚合包括经典的CG/BFGS、遗传算法（Genetic Algorithm, GA）、弹性带方法（Nudged Elastic Band, NEB）等多种结构优化和过渡态搜索算法。本季度，ABACUS正式被ASE开发组接收为新的calculator。借ASE可以实现ABACUS的自动化工作流搭建，更加高效进行体系的高通量模拟和多样探索。作为ASE的外部项目(https://gitlab.com/1041176461/ase-abacus)，ASE-ABACUS interface由ABACUS开发人员维护，使用方法请参考ABACUS线上文档和ABACUS论坛文章[7]。
USPEX[8] (Universal Structure Predictor: Evolutionary Xtallography): 全局优化算法（包含晶体结构预测）是计算材料学领域的技术难点和算法开发热点之一。USPEX由Artem R.Oganov教授课题组开发，是该领域的著名软件。USPEX使用进化类算法对结构进行全局优化，支持添加“种子结构”用于定向结构预测，可以大幅提高结构优化效率。结合ABACUS的高精度和高效率计算，可以进一步提高结构预测的效率和可靠性。在西北工业大学的牛海洋教授团队的协助下，本季度我们实现了ABACUS与USPEX的结合使用，并撰写了详细的使用教程[9]。该教程介绍了USPEX-ABACUS接口的实现教程，以单质硅（Si）的结构预测为例，介绍了该接口使用所需的输入文件和参数设置。该接口中需要安装ASE-ABACUS版本的ASE库，并手动添加环境变量。此外，如果更换任务管理系统，需要修改USPEX输入文件和相关函数。
自动化测试工作流在这个季度我们添加了ABACUS对一系列实际应用场景的测试，包括：ABACUS结合+U功能，对电池材料体系的电压和磁矩结果的正确性测试；ABACUS结合HSE杂化泛函，对半导体体系的带隙的正确性测试。同时添加了对一些基础数学函数的精度测试，主要围绕双中心数学积分算法，对球贝塞尔函数、球贝塞尔变换及涉及到的底层数学函数进行多平台的算法、机器精度测试。测试报告：https://deepmodeling-activity.github.io/abacus-test.github.io/。
新功能：以数值原子轨道初始化平面波基函数ABACUS中数值原子轨道来源于以平面波为基函数，在一系列体系进行SCF计算得到波函数的拟合（见"生成给定模守恒赝势的数值原子轨道"[10], "产生高精度数值原子轨道"[11]），因此在一定程度上，具有良好迁移性的数值原子轨道和片段波函数的概念具有相似之处。使用数值原子轨道的线性组合为平面波基波函数（basis_type pw）提供初猜（init_wfc nao），因体系而异地，可以加快波函数的自洽收敛。目前该波函数初始化方法支持esolver_type ksdft，即Kohn-Sham DFT scheme的计算，更多esolver_type的支持将在后续版本陆续引入。
新算法：新双中心积分算法与数值原子轨道模块双中心积分是数值原子轨道基组下的重要数学操作，涉及到哈密顿量中的动能、交叠、赝势非局域项以及DeePKS方法中轨道与描述子交叠等计算。在这个版本中我们启用了基于快速傅里叶变换的双中心积分算法，在保证高效的同时使用户不再担心相关计算受双中心积分的精度影响或参数依赖。另一方面，在这个季度，我们重构了数值原子轨道模块，以数值径向函数与双中心积分为核心提炼了数据结构，提升了代码的扩展性与易读性，为后续基于数值原子轨道基组的方法开发铺平了道路。
请老用户注意的是，新算法大约等效于原先在INPUT内设置"lcao_ecut 2000"。由于这些优化，您可能会发现新版本的计算结果与之前版本在默认值下的结果存在较大差异。我们理解您可能对此产生疑虑，但请放心，这些变化是为了确保您获得更准确和可靠的计算结果。我们的开发团队已经对新版本进行了全面的测试和验证，以确保其性能和准确性。
新模块：新的LCAO哈密顿量和密度矩阵模块ABACUS采用数值原子轨道基组（LCAO）算法的一个重要特点是在实空间构建哈密顿量矩阵，同时原子轨道存在实空间截断半径，该哈密顿量矩阵存在稀疏性。我们采用新开发的HContainer代码容器重构了哈密顿量矩阵计算模块和实空间密度矩阵模块，使基于LCAO基组的代码开发灵活度大幅提升，同时优化了并行数据传输和哈密顿量/密度矩阵傅立叶变换计算的性能，对于需要多k点采样计算体系的综合性能提升10%到40%。
结语经过不断的努力和优化，ABACUS在新版本v3.4中实现了多项重要的更新和改进。我们特别推出了ABACUS开发入门和使用的中文文档，为从零开始学习第一性原理软件开发的人员提供了便利。ABACUS助力开发了用于钙钛矿氧化物的通用力场模型UniPero。同时，我们还添加了ABACUS工具链安装脚本，方便不同环境下的用户快速安装ABACUS。与此同时，我们还实现了与ASE和USPEX等国际知名DFT接口软件的对接，拓宽了ABACUS的应用范围。为了提升软件的稳定性，我们加入了一些基础数学函数的精度测试，并实现了以数值原子轨道初始化平面波基函数的新功能。新双中心积分算法和数值原子轨道模块以及新的LCAO哈密顿量和密度矩阵模块的推出，将提升ABACUS的代码开发灵活度、性能和可靠性，为开发者提供便利，同时更快更好地满足用户的需求。我们希望这些更新和改进能够为用户带来更好的使用体验和更高的研究效率。
快速访问地址ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.4版本的release tag：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.4.0
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
供用户和开发者提问和讨论的地方：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS上手教程（基于Bohrium Notebook）：链接：https://nb.bohrium.dp.tech/detail/1037
ABACUS推荐论文：[1] Jing Wu, Jiyuan Yang, Yuan-jinsheng Liu, et al. A universal interatomic potential for perovskite oxides. (https://arxiv.org/abs/2309.06391)
[2] Renxi Liu, Daye Zheng, Xinyuan Liang, et al. Implementation of the meta-GGA exchange-correlation functional in numerical atomic orbital basis: With systematic testing on SCAN, rSCAN, and r^2SCAN functionals. J. Chem. Phys. 159, 074109 (2023). (https://doi.org/10.1063/5.0160726)
3.3.0版本后详细更新功能和重构更新列表
v3.3.1添加了paw_atom类和测试 by @wenfei-li in #2731PAW中添加了accumulate_rhoij by @wenfei-li in #2734在esolver_lj与esolver_dp中添加输出能量到文件 by @YuLiu98 in #2737增加在晶胞弛豫计算中动态改变“symmetry_prec”的方法 by @maki49 in #2736支持在“Parallel_2D:: set_desc”中复用blacs_ctxt by @maki49 in #2744为hcontainer添加输出接口，为CSR格式稀疏矩阵的输入/输出添加稀疏矩阵类 by @hongriTianqi in #2745在module_io中添加CSR文件读取类 by @hongriTianqi in #2754
v3.3.2添加一个参数symmetry_autoclose，用于控制当对称错误发生时的行为。@maki49 in #2740添加了paw_cell_libpaw模块和相应单元测试（持续开发中）。@wenfei-li in #2815
v3.3.3添加了paw_vnl_psi模块和相应单元测试（PAW功能持续开发中）。@wenfei-li PR#2839添加了paw_nl_psi模块和相应单元测试（PAW功能持续开发中）。@wenfei-li PR#2845添加了新类DensityMatrix和相应单元测试（密度矩阵持续开发中）。@WHUweiqingzhou PR#2832
v3.3.4添加了记录函数时间开销的输出功能到time.json中。@pxlxingliang  PR#2875添加了可在各种服务器环境下在线或离线配置安装abacus的toolchain。@QuantumMisaka PR#2857添加了到libpaw_interface的链接。@wenfei-li  PR#2878添加了对exx的symmetry=0的支持。@maki49  PR#2868在container::Tensor上添加了基于Block-PCG的ABACUS支持。@denghuilu  PR#2896在PW计算中支持PAW（进行中）。@wenfei-li PR#2891
v3.4.0vc-md中的动能修正。@YuLiu98 PR#2908以二进制格式输出lcao基组计算的波函数。@hongriTianqi PR#2931实现PAW。@wenfei-li PR#2941实现能带优先的psi类。@maki49 PR#2938支持upf201格式的uspp。@YuLiu98 PR#2982添加子模块libpaw_interface。@wenfei-li PR#3018通过数值原子轨道初始化平面波基波函数。@kirk0830 PR#2983添加超软赝势所需函数 @YuLiu98 PR #3026支持Wannier90接口输出二进制UNK文件 @Liu-RX PR #3036相关链接[1] https://github.com/deepmodeling/abacus-develop/releases/tag/v3.3.1
[2] https://github.com/deepmodeling/abacus-develop/releases/tag/v3.3.2[3] https://github.com/deepmodeling/abacus-develop/releases/tag/v3.3.3[4] https://github.com/deepmodeling/abacus-develop/releases/tag/v3.3.4[5] https://github.com/deepmodeling/abacus-develop/tree/develop/toolchain[6] https://wiki.fysik.dtu.dk/ase/[7] https://bbs.abacus-dft.com/forum.php?mod=viewthread&tid=4&extra=page%3D1[8] https://uspex-team.org/en[9] https://mcresearch.gitee.io/abacus-user-guide/abacus-uspex.html[10] https://mcresearch.gitee.io/abacus-user-guide/abacus-nac2.html[11] https://mcresearch.gitee.io/abacus-user-guide/abacus-nac3.html上下滑动查看更多推荐阅读

---

*Source: https://mp.weixin.qq.com/s/_JFryTw58DMdqINdfAFoZw*
