# ABACUS：一款开源开放的AI4S 时代电子结构软件包

> **日期**: 2025/03/27
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/V2WVr_O2_LJ-VJ09MaHaqQ
> **提取日期**: 2026-04-13

---

背景介绍‍‍
ABACUS团队从2021年2月和DeepModeling开源社区达成战略合作 [1]，开始以开源形式进行协同开发。这四年来，ABACUS开发团队秉承着做“源自中国、开源开放的AI4S时代的密度泛函软件”的目标共同努力。自从v3.0版本以来，ABACUS团队以平均每三个月发布一个大版本、每两周发布一个小版本的频率，对于软件进行快速迭代。截至目前，ABACUS团队已经发布了v3.0-v3.9共10个大版本。这些版本凝聚了ABACUS开源社区接收的来自近100位不同开发者共计3700余次PR（Pull Requests），解决了用户所反馈的近2100个Issues。所有努力汇聚在一起，使得ABACUS在功能上不断完善，并在正确性、稳定性、易用性上持续进步。计算速度、收敛表现等关键指标达到了国际先进水平。同时开源开放的社区氛围激励着开发者和用户共同建设ABACUS开源生态，目前用户人数和科研成果的数量都在快速增长。

近日，何力新，任新国，陈默涵为共同通讯，北京科学智能研究院（AI for Science Institute, 以下简称AISI）、中国科学技术大学、北京大学、中科院物理所、合肥综合性国家科学中心人工智能研究院等五家核心共建单位的研究人员和合作者们在arXiv上预发表了名为《ABACUS: An Electronic Structure Analysis Package for the AI Era》的文章 [2]。文章系统性介绍了ABACUS的基础核心功能，基于平面波基组或者数值原子轨道基组开发的特色功能，以及建设AI4S时代的电子结构基础设施的努力（见图1）。这些努力包括高性能工程化、赝势精度测试助力大原子模型OpenLAM的建设；开发AI辅助交换关联泛函修正方法DeePKS、AI辅助动能密度泛函MPN-KEDF；以及对于各类AI辅助电子结构/分子动力学计算软件包的接口支持。这篇文章通过功能介绍、实现细节、实例测试和应用案例等多个角度帮助读者快速且细致地了解AI4S时代的开源密度软件计算软件ABACUS。
图1：ABACUS开发团队致力于建设AI4S时代电子结构的基础设施 [2]
基础核心功能
ABACUS是一款基于密度泛函理论（Density Functional Theory，简称DFT）的电子结构和分子动力学第一性原理计算软件。ABACUS所需的输入文件非常简洁，分为5类文件：
INPUT：设置计算所需的基本信息，如计算类型、收敛标准等
STRU：设置体系的晶格、原子种类、原子位置、初始磁矩等信息
KPT：设置倒空间的K点采样（ABACUS目前仅支持周期性边界条件）
*.upf：赝势文件，ABACUS目前支持模守恒赝势和超软赝势
*.orb：数值原子轨道基组计算需要，平面波计算无需提供，可在官网[3]进行下载
ABACUS同时支持平面波基组（Plane Wave Basis，简称PW）以及数值原子轨道基组（Numerical Atomic Orbital Basis，简称NAO）。在普通计算资源下，PW基组适合于百原子以下小体系的精确计算，而NAO基组对于千原子级的大体系计算则更具优势。两款基组计算所需的输入文件格式几乎完全一致，主要区别是NAO基组的计算需要额外准备轨道文件，两个基组的转换几乎零门槛，用户可以根据自身需求进行选择。
如图1和图2所示，在ABACUS中PW和NAO均支持基于Kohn-Sham DFT的自洽场迭代（SCF）基态求解、原子位置和晶胞的弛豫计算、以及第一性原理的分子动力学模拟。交换关联泛函支持LDA/GGA/meta-GGA等方法。此外，用户还可以使用两款基组进行Solvation Model表面化学修正。
除了这些基础的核心功能之外，两款基组还各有一些极具特色的功能，可以在特定的应用场景下发挥重要作用。例如PW基组支持随机态密度泛函理论（stochastic DFT，简称sDFT）可用于温稠密物质的计算；NAO基组支持杂化泛函、DFT+U等方法，可用于更为准确地计算带隙等信息。这些特色功能极大扩展了ABACUS的应用范围，我们将在下面分别介绍。
图2：ABACUS软件的框架 [2]
特色功能（平面波基组）
Stochastic DFT
不同于传统的KS-DFT使用对角化求解KS轨道，Stochastic DFT（sDFT）使用随机态求迹技术，通过随机态统计得到算符的期望值，计算精度随着样本数目的增加而提高。MDFT则在sDFT的基础上，加入一定量的确定性KS轨道以达到精度效率上更好的平衡。ABACUS在PW基组之中实现了sDFT和MDFT算法，可用于温稠密物质的高效模拟（如图3所示）。
图3：ABACUS中sDFT和MDFT方法的计算效率随着温度的测试 [2]
无轨道密度泛函理论
不同于KS-DFT将动能项写成单电子波函数的泛函，无轨道密度泛函理论（OF-DFT）将总能完全写为电荷密度的泛函，可以通过直接优化能量的方式获得基态，避开了对角化等耗时操作，适用于大尺度的第一性原理模拟。对于OF-DFT而言，其计算精度主要由动能泛函（KEDF）决定。ABACUS基于PW基组实现了OF-DFT，并支持了多种可选的KEDF种类。此外，ABACUS团队还利用神经网络技术开发了人工智能辅助的动能泛函MPN-KEDF（图4），在Li/Mg/Al合金体系中获得了接近KS-DFT精度的结果。
图4：ABACUS中实现的人工智能辅助的动能泛函MPN-KEDF的示意图 [2]
特色功能（数值原子轨道基组）
杂化泛函
KS-DFT中交换关联项的具体形式未知，决定了计算的精度水平。交换关联项最常用的近似方法为局域密度近似LDA和广义梯度近似GGA。这些近似获得了极大的成功，但仍存在低估带隙等系统性问题，这与所谓的self-interaction errors密切相关。杂化泛函通过混合一定比例的精确交换能，可以获得精度更高的结果。
一般而言，杂化泛函的计算消耗主要是双电子积分，理论复杂度随着体系电子数 N 以 O(N4) 增长，极大限制了杂化泛函的应用尺寸。ABACUS团队在数值原子轨道基组中基于轨道的局域性、结合local resolution of identity (LRI)技术，实现了线性标度地计算交换矩阵，可用于杂化泛函的大体系计算。以图5为例，研究人员利用ABACUS计算了超过3000个碳原子的转角石墨烯的杂化泛函能带。
图5：使用ABACUS计算的PBE和杂化泛函HSE06的转角石墨烯的能带，体系原胞一共包含3268个碳原子 [2]
DFT+U
DFT+U方法通过在计算中施加哈伯德模型修正项的方式，以不明显增加计算量的前提下，可以有效修正体系忽略的强关联效应，获得更接近实验的计算结果。ABACUS在NAO基组中实现了DFT+U计算，图6测试证明计算结果和其他知名DFT软件具有较好的一致性。
图6：ABACUS使用DFT+U计算MnO (a), FeO (b), CoO (c), and NiO (d)的带隙，以及与VASP/QE/WIEN2k软件结果的对比 [2]
DeePKS
ABACUS在NAO基组中实现了AI辅助的交换关联泛函修正方法DeePKS。DeePKS通过学习高精度泛函（如杂化泛函）与低精度泛函（如LDA/GGA）计算结果的差值，训练以所谓局域密度矩阵本征值作为描述子的神经网络模型。如图7所示，研究人员使用ABACUS训练了针对钙钛矿的DeePKS模型，基于训练好的模型，ABACUS可以LDA/GGA的计算效率获得杂化泛函的计算精度。
图7：ABACUS的PBE计算加上DeePKS的模型修正，和杂化泛函HSE06结果的对比 [2]
Real-Time TD-DFT
ABACUS实现了Real-Time TD-DFT，可用于计算光吸收谱、分析光催化等激发过程。如图8所示，ABACUS计算得到的光吸收谱和实验值、国际同类知名软件SIESTA的结果高度吻合。
图8：ABACUS使用RT-TDDFT计算Ozone分子的光吸收谱，和实验值和SIESTA结果的对比 [2]
AI4S时代的基础设施建设
助力大原子模型OpenLAM建设
建设更加通用的大原子模型成为了目前机器学习势函数的一大趋势。近年来，DeePMD团队宣布以开源形式共建大原子模型OpenLAM，作为未来分子模拟重要的基础设施。这一目标离不开海量的第一性原理数据，ABACUS致力于深度参与OpenLAM的建设之中，为大模型提供大量、稳定、准确、低成本的第一性原理数据。
为了做到这一点，ABACUS团队对于程序进行了一系列的性能优化，如GPU/DCU适配优化，使得计算成本大幅降低（图9），性价比达到了国际同类软件的先进水平。
图9：ABACUS v3.7.1 在机时成本相当的CPU和国产DCU（曙光平台）上的机时比值 [2]
此外，大规模的第一性原理数据生产对于赝势的处理也提出了高要求。ABACUS团队开启的赝势轨道库项目APNS [4]系统地测试了ABACUS可选赝势轨道的收敛参数和效率（图10），为大批量计算提供指导。
图10：ABACUS团队对于SG15赝势库测试得到的各元素赝势的收敛ecutwfc取值 [2]
这些努力使得ABACUS已经高效为OpenLAM高效提供了数百万的第一性原理数据，涵盖合金、半导体、超导体、铁电材料等一系列应用场景。
与其他软件包的接口
ABACUS兼容各种软件包，打造了电子结构计算的开源融合平台。目前ABACUS支持的接口有：
DeePKS-kit：与ABACUS深度融合，通过SCF、参数更新交叠进行的方式训练DeePKS模型
DeePMD-kit：通过读取ABACUS的STRU、能量、原子力、晶格应力等信息以训练DP模型，同时ABACUS也可以直接读取DP模型用于分子动力学模拟
DP-Gen：以ABACUS作为“FP”数据生产工具，通过主动学习自动采样训练得到DP模型
DeepH：可通过读取ABACUS的NAO基组下的哈密顿量，训练得到DeepH模型，需要设置out_mat_hs2=1
DeePTB：通过读取ABACUS的本征值和哈密顿量，训练得到DeePTB模型，可用于进行大尺度紧束缚模型计算
Hefei-NAMD：读取ABACUS的本征值、本征态和NAO的交叠矩阵
PEXSI：可低标度地进行ABACUS的NAO基组计算，适用于大尺度模拟
ASE、Phonopy、TB2J、Wannier90等
未来发展
近期ABACUS团队将会发布v3系列的最后一个大版本v3.10。此版本经过大量测试，对于已知的Bug进行了集中的处理，将作为稳定版本版本发布，推荐用户长期使用。
如何上手ABACUS
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
ABACUS线上中文文档：https://mcresearch.github.io/abacus-user-guide/
ABACUS用户QQ群：759914681
ABACUS上手教程（基于Bohrium Notebook）：https://nb.bohrium.dp.tech/detail/5515465115 
参考资料
[1] 《ABACUS ：携手DeepModeling，做源自中国、开源开放的DFT软件》https://mp.weixin.qq.com/s/Fx5jx99g9PVjgnLAsOyQ9Q
[2] Zhou W, Zheng D, Liu Q, et al. ABACUS: An Electronic Structure Analysis Package for the AI Era. arXiv preprint arXiv:2501.08697, 2025.
[3] https://abacus.ustc.edu.cn/ 
[4] https://kirk0830.github.io/ABACUS-Pseudopot-Nao-Square/about.html

---

*Source: https://mp.weixin.qq.com/s/V2WVr_O2_LJ-VJ09MaHaqQ*
