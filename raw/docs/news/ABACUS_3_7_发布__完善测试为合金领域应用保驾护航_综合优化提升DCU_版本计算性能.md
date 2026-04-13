# ABACUS 3.7 发布——完善测试为合金领域应用保驾护航，综合优化提升DCU 版本计算性能

> **日期**: 2024/07/01
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/oAFKJzhjV1eghaYTqiWUbQ
> **提取日期**: 2026-04-13

---

原子算筹（ABACUS）是国内自主研发的开源第一性原理材料计算软件，支持多种基于密度泛函理论（Density Functional Theory，简称DFT）的算法以及平面波与数值原子轨道两种基组。ABACUS在开发上以核心算法的可靠性、新算法开发的灵活性、多硬件平台的兼容性与大规模计算的高效性为宗旨，基于不断完善的开源合作模式，过去三年在功能、性能与可靠性上均取得了显著提升，开发者与用户群体均稳步增长。继与多种机器学习电子结构算法结合，ABACUS将在更大规模上支持最新的OpenLAM大原子模型计划，期待为提升电子/原子尺度模拟的效率与精度，乃至更广泛的材料科学研究与工业应用提供基础平台软件。
本次版本发布概述
2024年7月1日原子算筹（ABACUS）v3.7大版本发布。继2024年4月1日发布的v3.6大版本之后，开发团队紧接着发布了一系列小版本（v3.6.1，v3.6.2，v3.6.3，v3.6.4，v3.6.5）。本次大版本持续支持OpenLAM数据生产需求，并深耕特定的应用场景。为了更好地打通合金领域的应用，ABACUS开发者对合金体系常用的53种元素组成的上百个算例进行了测试，测试（链接见下文）涵盖计算准确性、赝势收敛性、赝势准确性等多个维度。为用户使用ABACUS进行科学研究和数据生产提供了详尽可靠的参考。

自ABACUS于v3.6大版本发布了基于国产加速硬件DCU（Deep Computing Unit）效率精度测试报告后（见ABACUS 3.6发布），更多用户开始使用性价比更高的国产DCU硬件进行第一性原理计算。针对GPU/DCU的内存资源的局限性，开发者对GPU/DCU上的内存消耗进行了深度优化，使得可处理的原子数增大近一倍，扩展了DCU/GPU的可覆盖体系范围。
伴随着3.7的大版本发布，团队也同步推广《ABACUS计算模拟实例》的一系列Notebook教程，该教程可结合教材《计算材料学——从算法原理到代码实现》一起学习，为ABACUS的使用者提供不同真实科研场景下开箱即用的教程，帮助大家快速上手真实体系的密度泛函理论计算。此外，本次发布还支持了ABACUS外接比利时列日大学主导开发的磁性后处理软件包TB2J[1]的接口支持，可以自动化计算磁性相互作用（教程链接见下文）。
ABACUS 3.7版本发布内容
合金领域测试报告发布
ABACUS的3.7版本为合金领域的研究者提供了详尽可靠的支持。例如，合金性质的计算结果对于赝势选择比较敏感，我们基于目前正在重点建设的ABACUS赝势轨道库APNS[2]工作流，对合金计算常用的元素可选的所有赝势进行了能量截断（ecutwfc）的收敛性测试。图一以钠（Na）元素为例，我们提供了不同赝势的能量截断值收敛性测试如下：
图一：Na元素不同模守恒赝势（每个子图右上角）的三种性质（能量、压强、能带结构）收敛曲线及价电子数（每个子图右下角）. 横坐标：平面波动能截断（ecutwfc）；纵坐标：相对于最大ecutwfc的能量/压强/能带结构相似性. 红色圈：三指标均收敛到变化小于1.0 meV/atom, 0.1 kbar和10 meV时对应ecutwfc值.
基于收敛的参数，团队批量计算了所有赝势单质体系（面心立方、体心立方和金刚石晶体结构）的状态方程曲线（Equation of States，简称EOS），同时和全电子的EOS结果进行了对比。图二以Na为例，EOS测试展示如下：
图二：Na元素不同模守恒赝势的状态方程（EOS）拟合曲线与delta值测试. 横坐标：体积每原子. 纵坐标：相对能量. 蓝色线：全电子计算结果（Wien2K和FLEUR均值）；红色线：Birch-Murnaghan方程拟合结果；红色圈：使用赝势计算结果.
所有元素的收敛性测试和EOS测试结果均可在ABACUS赝势轨道库APNS中找到。
基于上述测试结果，我们挑选了EOS与全电子结果最为接近的赝势，结合Pseudo DOJO和PD04赝势计算了53种常用合金元素单质的弹性模量，并与实验值进行了对比。同时，为了确保ABACUS-DCU计算的准确性，我们选取了多种多元合金体系进行PW基组的单点计算，并与相同参数设置下的Quantum ESPRESSO（QE）的计算结果（CPU）进行了比较，发现ABACUS-DCU计算的结果稳定可靠。以Na为例，不同赝势弹性常数和实验值的对比形如图三所示：
图三：实验和使用不同赝势计算得到的体心立方（bcc）Na晶体的弹性常数（c11/c12/c13/c33/c44）以及体积模量（BV，单位GPa）和剪切模量（GV，单位GPa）。其中黑线为实验值（Expt），其余为使用不同赝势的计算值（标签命名为"<元素名>#<赝势>#<ecutwfc，单位：Ry>#<kspacing，单位：1/Bohr>"）
更多元素（共53种）的弹性常数测试结果以及多元合金的计算准确性测试均可见下方链接。
开发团队基于平面波基组的DFT计算提供了赝势的收敛性、EOS、弹性模量、单点计算等多维度信息，该测试为合金领域的ABACUS使用者进行赝势选择提供了详实的数据，也证明了ABACUS在合金领域的稳定和可靠。
ABACUS赝势轨道库APNS见：https://kirk0830.github.io/ABACUS-Pseudopot-Nao-Square/
弹性模量测试和DCU精度测试见（基于Github展示）：https://deepmodeling-activity.github.io/abacus-test.github.io/index.html?pname=dpa/Alloy
GPU和DCU上内存优化和效率优化
国产加速卡DCU已经在科学计算领域崭露头角，为大模型时代的AI for Science开发提供了极具竞争力的海量计算资源。大原子模型OpenLAM引入的预训练-微调范式对DFT训练数据的质量与数量提出了更高的要求。

为了响应用户需求，ABACUS开发团队针对合金体系等复杂计算场景进行了DCU计算功能的深度优化。3.7版本优化了内存使用效率，在波函数初始化、原子受力计算以及晶格应力计算环节均实现内存峰值的大幅下降，相同数量的DCU能够处理的体系大小扩大了一倍以上。此外，开发团队通过性能分析工具对核心计算函数进行细粒度的分析与优化，进一步将计算速度提高10%以上。
基于高性价比的DCU硬件，OpenLAM研发团队在训练合金材料大模型时已全部使用ABACUS平面波基组提供的高质量数据标签，实现了相比于商用DFT软件相同精度下更具性价比的国产全替代。
注1：在曙光DCU上使用ABACUS进行计算的教程见https://mcresearch.github.io/abacus-user-guide/abacus-dcu.html
注2：在深势科技bohrium平台上可直接使用DCU机型进行计算的ABACUS v3.7镜像为：registry.dp.tech/dptech/abacus:3.7.0
《计算材料学》系列精品Notebooks教程
自从ABACUS加入DeepModeling开源社区以来，开发者和使用者合力贡献了大量围绕ABACUS的使用教程，例如ABACUS使用教程合集[3]、英文线上文档[4]、中文线上文档[5]等。为了进一步完善ABACUS针对不同真实科研场景的计算教程，我们结合教材《计算材料学——从算法原理到代码实现》制作了一系列进阶的的Notebooks实例教程（链接在下方）。不同于只展示功能使用方法的基础教程，本系列将带领大家使用ABACUS计算各类真实的材料体系，内容涵盖了分子振动、晶体弛豫、合金弹性模量计算、缺陷形成、表面催化等广泛的应用场景，帮助ABACUS使用者快速上手复杂应用场景的DFT计算。本教程综合性地运用了ABACUS，以及APEX[6]、ASE-ABACUS[7]、ATST-Tools[8]等多种与ABACUS有接口的软件包，共分为12讲：
1. 原子及小分子气体能量计算2. C2H5OH的振动模式与频率计算3. 材料平衡晶格常数计算4. 堆垛层错能的计算5. Al的弹性性能指标计算6. 空位形成能与间隙能计算7. 能带结构计算8. 基于HSE06的态密度与能带计算9. 表面能的计算10.Pt表面简单物种的吸附能计算11. Pt(111)表面羟基解离的过渡态搜索12. Pt表面的ORR催化路径
教程合集入口：ABACUS计算模拟实例 | 概述
ABACUS+TB2J接口支持自动化磁相互作用计算
磁相互作用是磁学研究的核心，通过研究磁相互作用，可以揭示材料磁性的本源，帮助理解和预测材料磁行为。基于LCAO原子轨道基组，ABACUS和TB2J团队实现了自动化计算磁性相互作用，包括磁性交换相互作用（J），DMI等。通过ABACUS输出哈密顿量矩阵和交叠矩阵，TB2J基于格林函数方法快速计算磁相互作用，输出结果可直接用于自旋动力学仿真以及自旋波谱计算等。这种方法只需要对单个原胞进行DFT计算，即可得到任意距离的磁相互作用常数。同时它可以对各个原子轨道对总相互作用的贡献作分解，展现磁相互作用与电子结构之间的联系。后续功能展望：ABACUS-TB2J接口基于格林函数方法自动化计算磁各向异性能。 
基于ABACUS使用TB2J教程：http://abacus.deepmodeling.com/en/latest/advanced/interface/TB2J.html
TB2J 文档 ：https://tb2j.readthedocs.io/
结语
ABACUS v3.7.0持续支持大原子模型建设，深耕合金领域，给出了全面可靠详尽的测试报告。同时，开发者集中力量从内存、时间消耗等多方面提升ABACUS在国产DCU硬件上的表现，进一步优化了成本和效率。此外，ABACUS还在用户教程上做了大量努力，推出了《ABACUS计算模拟实例》系列精品Notebooks教程。核心开发团队的开发者近期会以直播聊天会的形式和用户交流新版本的内容。在开发者和用户双方的密切合作之下，ABACUS将继续秉持可靠、高效、稳定、易用的开发原则继续进步。
快速访问地址
ABACUS在DeepModeling社区中的GitHub仓库地址为：https://github.com/deepmodeling/abacus-develop
ABACUS的Gitee镜像仓库地址为：https://gitee.com/deepmodeling/abacus-develop
ABACUS网站访问：http://abacus.ustc.edu.cn/
ABACUS 3.7版本的发行说明：https://github.com/deepmodeling/abacus-develop/releases/tag/v3.7.0
ABACUS线上文档（包括安装方法、输入输出参数介绍、功能介绍、算例介绍、开发者须知等）：https://abacus.deepmodeling.com/en/latest/
ABACUS线上中文文档：https://mcresearch.github.io/abacus-user-guide/
用户与开发者的提问和讨论：https://github.com/deepmodeling/abacus-develop/issueshttps://github.com/deepmodeling/abacus-develop/discussions
FAQ：https://abacus.deepmodeling.com/en/latest/community/faq.html
ABACUS上手教程（基于Bohrium Notebook）：Notebook链接https://bohrium.dp.tech/notebooks/93842852314ABACUS 3.7版本的公共镜像（基于Bohrium平台）：registry.dp.tech/dptech/abacus:3.7.0
3.6.0版本后功能更新
3.6.1添加一个新的Davidson迭代方法，称为pw基的子空间davidson @haozhihan再次启用“calculation = test_memory”功能 @mohanchen为非共线计算(含SOC)添加力和应力输出 @hongriTianqi添加U-Ramping方法，以提高DFTU收敛性 @WHUweiqingzhou以CSR格式读写Hexx (R) @maki49
3.6.2支持在delta spin的计算中输出内循环的时间 in #3982支持在delta spin的计算中输出磁性力  in #4037在dav对角化方法中添加可控制参数pw_diag_ndim in #3998
3.6.3等变 DeepKS 的描述子 #3982h(r) 与 dm(r) 在npz格式下的读写 #4066输出 local-xc 与 exx 项对轨道能量的贡献以及交换关联矩阵 #4013为device.cpp内的函数增加对硬件的检查 #4106改进 H 与 S 矩阵的输出：当 SCF 达到最大步数时，即使电荷密度未收敛，依然输出这些矩阵 #4147
3.6.4支持等变deepks模型 @wenfei-li添加PEXSI对Gamma点LCAO计算的支持 @Flying-dragon-boxing通过GPU计算module_gint @dzzz2001支持upf100格式的uspp @YuLiu98优化Psi构造函数：降低内存使用率峰值 @denghuilu将OpenMP线程数量设置为恰当的默认值 @caic99
3.6.5将deepks_equiv设置为输入变量 @wenfei-li支持在tddft计算中输入和输出矢量势 @ESROAMER改善屏幕上SCF迭代信息的显示效果 @kirk0830支持打印初始电荷密度 @wenfei-li
New Contributors@xdzhu made their first contribution in #4350@DoctorDra made their first contribution in #4405@goodchong made their first contribution in #4453@Flying-dragon-boxing made their first contribution in #3561@Religious-J made their first contribution in #4129@Luc1anoo made their first contribution in #4134@LiuXiaohui123321 made their first contribution in #4147@QztOc07 made their first contribution in #3996
相关链接[1]https://www.sciencedirect.com/science/article/abs/pii/S0010465521000679?via%3Dihub[2]https://kirk0830.github.io/ABACUS-Pseudopot-Nao-Square/[3]https://bohrium.dp.tech/notebooks/5515465115[4]https://abacus.deepmodeling.com/en/latest/[5]https://gitee.com/mcresearch/abacus-user-guide[6]https://github.com/deepmodeling/APEX[7]https://gitlab.com/1041176461/ase-abacus[8]https://github.com/QuantumMisaka/ATST-Tools

---

*Source: https://mp.weixin.qq.com/s/oAFKJzhjV1eghaYTqiWUbQ*
