# DP+ABACUS 还能干这个？机器学习辅助的电化学反应中氢核量子效应探究和计算方法开发

> **日期**: 2025/05/23
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/Pc7WijJQpnzsYMWQKRFTsQ
> **提取日期**: 2026-04-13

---

近日，北京大学材料科学与工程学院许审镇课题组与北京科学智能研究院（AISI）、深势科技（DP Technology）合作，采用深度势能方法[1]研究电化学反应中质子耦合电子转移的核量子效应和计算方法发展，值得提及的是，本研究中所有的第一性原理计算均采用了国产第一性原理软件原子算筹（ABACUS）[2]。相关研究成果以“Probing Nuclear Quantum Effects in Electrocatalysis via a Machine-Learning Enhanced Grand Canonical Constant Potential Approach”为题发表在Nature Communications 上[3]，博士生孙梦琳、金彬、杨晓龙为共同第一作者，许审镇研究员担任通讯作者。
研究背景
电催化系统能够高效清洁地将电能转化成化学能，是新能源技术中被广泛关注的领域之一，涵盖电解水、CO2还原、氮还原等诸多场景。其中能量转化的关键步骤——电极或催化剂材料表面的质子耦合电子转移（proton-coupled electron transfer, PCET）基元步的热力学和动力学性质是影响电催化体系产物生成速率、能量转化效率、选择性等性能指标的关键因素，也是实验和理论电化学研究的重点基础科学问题。
电催化体系的微观模拟是研究PCET机理的重要工具，但电极表面与溶液共同形成的电化学开放系统给计算模拟带来了极大的挑战。如何在模拟中同时严格且高效地考虑恒定电势条件、复杂的电极-溶液界面结构采样以及质子的核量子效应（nuclear quantum effects, NQEs）等，已成为电化学理论计算领域亟待解决的关键问题。对于典型的电极表面PCET基元步，如A* + H+sol + e- ➜ *AH（其中“*”代表表面吸附位点），传统模拟方法是对反应始末态做结构优化，再使用过渡态搜索方法计算反应能垒。该套方法存在的缺陷有：（1）只考虑特定的始末态结构且路径单一，缺少统计平均；（2）在反应路径模拟中表面体系电子数恒定，与电势恒定的实验条件不符，一些后处理的恒电势修正方法也无法严格处理这一问题；（3）无法考虑氢核量子效应，而NQEs已在多个其他应用场景中（同样为室温条件）被证实对质子转移动力学起到重要影响。
基于以上问题，研究团队在严格的巨正则恒电势条件下实现了精确处理 NQEs的统一计算框架，并结合深度势能（deep potential，DP）机器学习力场实现了对电化学开放系统的充分采样。DP力场在保持与密度泛函理论（DFT）相当的精度的同时，大幅提高了计算效率，使得在可承受的计算成本下对反应路径中电极-溶液界面复杂构型进行充分统计采样成为可能。
研究结果
该工作基于严格的统计物理模型，采用了巨正则杂化蒙特卡洛（grand canonical hybrid Monte Carlo，GC-HMC）算法和路径积分蒙特卡洛（path integral Monte Carlo, PIMC）方法，结合DP机器学习力场，实现了在精确恒定电位条件下对质子的核量子效应进行模拟。该GC-(PI)HMC的工作流见图1a。此外，在传统DP机器学习势函数以原子位置作为输入的基础上，研究团队引入了一个新的输入参数自由度：界面模型系统的总电子数Ne。图1b是该研究采用的DP-Ne机器学习力场的构建框架和训练工作流程。为了能够在扩展空间[R,Ne]中计算瞬时采样构型的功函数W，还引入了一个额外的输出项 。对于有效的巨正则系综采样，需要满足：，这里μe表示与系统平衡的外部电化学势，是一个热力学宏观量。更新后的DP-Ne力场有助于对电子数可变的巨正则系统进行采样。 图1. a GC-(PI)HMC 方法的工作流程。不同类型自由度的试探步是根据预设比例，使用随机变量ξ在PIMC()、质心原子坐标 (R)、电子数Ne中选择的。b 本研究采用的DP-Ne力场的构建框架和训练工作流程。添加的新自由度 – 界面体系总电子数Ne作为拟合网络的输入参数。
研究团队将新方法应用在了Pt电极表面的析氢反应（hydrogen evolution reaction，HER） – 这一经典电催化科学问题场景中，着重关注核量子效应对反应热力学和动力学的影响。电催化HER涉及两个基本的PCET过程：Volmer (H+sol + e- + * ➜ H*)，Heyrovsky (H+sol + e- + H* ➜ H2)，和一个非电化学的Tafel步 (H* + H* ➜ H2)。在 Volmer 和 Heyrovsky 两个PCET 步的自由能计算中考虑了NQEs后，得到的活化自由能结果降低了0.1 - 0.15 eV(见图2d)，意味着不考虑NQEs的传统电催化计算模型可能将室温下PCET反应速率低估了数十倍。研究结果还提供了质子在克服PCET路径中能垒时发生隧穿的清晰物理图像，其特点是量子化的质子的位置存在明显不确定性，反映了质子转移时的内在量子性质(见图2e, 2f)。 图2. Volmer反应的a 功函数和b 电子数随MC步数的波动。c 经典条件下 Volmer和Heyrovsky 反应路径中的界面体系总电子数变化过程。d 经典和量子条件下Volmer和Heyrovsky步的自由能图。e Volmer和Heyrovsky反应的路径积分模拟中ring-polymer beads的反应坐标（reaction coordinate, RC）分布。f 进行转移的质子或氢原子在考虑NQEs时beads展开的结构示意图。
总结
在本工作中，研究者开发了一套GC-(PI)HMC计算框架，它可以在精确的恒定势条件下明确处理NQEs，并在适用于电化学条件的机器学习力场辅助下，实现对电化学PCET机理的精确描述。工作还揭示了NQEs对室温下Pt表面的HER有着不可忽略的影响，转移质子的量子特性有利于粒子在PCET路径中隧穿经典势垒，从而使活化自由能与经典模拟相比显著降低。这一发现为理解质子转移时如何克服动力学障碍提供了新的物理见解。
本研究不仅为电催化HER的理论研究提供了新的工具和方法，也为更广泛的能量转换过程中的PCET反应提供了新的研究手段。研究团队开发的计算框架有望成为未来电化学模拟的重要工具，为绿色能源技术的发展提供理论支持。
参考文献
[1] Zhang, L., Han, J., Wang, H., Car, R. & E, W. Deep Potential Molecular Dynamics: A Scalable Model with the Accuracy of Quantum Mechanics. Phys. Rev. Lett. 120, 143001 (2018).
[2] Chen, M., Guo, G.-C. & He, L. Systematically Improvable Optimized Atomic Basis Sets for Ab Initio Calculations. J. Phys.: Condens. Matter 22, 445501 (2010).
[3] Sun, M., Jin, B., Yang, X. & Xu, S. Probing Nuclear Quantum Effects in Electrocatalysis via a Machine-Learning Enhanced Grand Canonical Constant Potential Approach. Nature Communications 16, 3600 (2025)

---

*Source: https://mp.weixin.qq.com/s/Pc7WijJQpnzsYMWQKRFTsQ*
