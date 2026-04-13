# ABACUS+DeepH+KPROJ还能干这个？MoSe2/WSe2 摩尔晶格的电子结构研究

> **日期**: 2025/01/15
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/HCbXe3AkSa6nEY-MY6-cRg
> **提取日期**: 2026-04-13

---

近日，湖南师范大学物理与电子科学学院陈明星课题组运用深度学习势能模型和哈密顿量模型研究了过渡金属硫族化合物MoSe2/WSe2摩尔晶格中的平带演化。在该研究中，他们使用了基于数值原子轨道基组(LCAO)的国产第一性原理软件(ABACUS)准备机器学习数据集。随后使用基于E3等变图神经网络的DeepH训练用于预测摩尔晶格哈密顿量的机器学习模型，对角化机器学习哈密顿量即可得到摩尔系统的电子结构。之后，他们使用自主发展的能带反折叠程序KPROJ将摩尔超胞的波函数投影到原胞k点并得到反折叠的能带结构，用于研究扭转角对过渡金属硫族化合物能带结构的影响。该工作发现，来自价带边缘的平带可来源于Γ和K谷。当H堆叠的MoSe2/WSe2摩尔晶格在转角为3.89˚且不考虑自旋轨道耦合效应(SOC)时，在K点的价带边缘下方出现了一个带宽约为5 meV 的平带。然后，随着扭转角的减小，该平带迅速上移并且变得比K点价带高出约20 meV。当转角继续减小到1.7˚时，出现多条平带。其研究发现，自旋轨道耦合导致巨大的自旋劈裂，与未扭转系统中的自旋劈裂相当（约 0.45 eV），并且几乎与扭转和堆叠无关。因此，在包含自旋轨道耦合的情况下，K谷平带仍然是价带顶。能带反折叠结果表明，  谷和K谷形成的平带对转角的响应有截然不同的响应。  谷平带对层间耦合很敏感，因此，随着转角的减小而快速上移。相反，K 谷平带对层间耦合的依赖性较弱，主要受结构重构影响。因此，需要一个相对较小的角度（2.13˚）产生 K 谷平带。随着扭转角的减小，该平带将从蜂窝晶格转变为三角晶格。相关研究以“Evolution of flat bands in MoSe2/WSe2 moiré lattices: A study combining machine learning and band unfolding methods”为题发表在 Physical Review B【Phys. Rev. B 110, 235410 (2024)】，博士生杨胜国和陈家鑫分别为第一、第二作者，陈明星为通信作者。
研究背景
摩尔晶格因其中的电子平带可诱导许多新奇的物理现象和效应并且受转角调制从而成为人们探索新物理的理想量子模拟平台。然而，这种系统的尺寸很大，其电子结构的计算对对现有的第一性原理方法是一个巨大挑战，给人们理解电子平带的演化和相关的电子性质带来了困难。尽管人们已经对扭转角小至1.54˚的过渡金属硫族化合物双层转角体系（tbTMD）开展了第一性原理计算研究 [1]，但由于这种类型的晶格通常具有巨大的原子数（8322个原子），因此第一性原理计算非常耗时。最近，基于深度学习方法，如深度势能分子动力学 (DeePMD) [2,3,4]和深度学习DFT哈密顿量 (DeepH) [5,6]已证明机器学习方法能够高效、准确地模拟大尺寸系统的结构和能带。将这些方法应用于转角体系将有助于理解扭转对二维材料电子特性的影响。然而，由于这类计算中使用了较大的超胞而导致能带结构中存在能带折叠，这将掩盖平带的一些本质特征。特别是对于tbTMD，  和K谷平带可能会在超晶胞计算的能带结构中混合一起，从而给人们理解其中的平带的起源和演化带来困难。
此外，近期的扫描隧道显微镜实验表明，H堆垛的MoSe2/WSe2摩尔系统在价带中表现出超过300 meV的深摩尔势[7]，并且摩尔势随摩尔条纹周期的变化表现出单调行为。随着其尺寸从 6 nm（~3.15˚）增加到 17 nm（~1.08 ˚），新的平带信号出现在 HMX 位点。然而其能谷起源仍有待探索。
研究方法
该工作使用针对MoSe2/WSe2训练的高品质DP模型对刚性的摩尔晶格进行结构驰豫。随后使用ABACUS产生DeepH所需的高精度数据集并进行图神经网络训练。使用得到的高品质DeepH模型进行能带结构计算。最后，使用KPROJ程序得到反折叠能带结构。计算流程图如图1所示。 图 1 计算方案流程图
研究结果
该工作研究了从21.79˚到1.7˚的扭转双层MoSe2/WSe2。结果发现，摩尔条纹的结构重构随着扭转角减小而增大。在此过程中，摩尔晶格中的局域高对称构型的层间距也在相应变化。具体来说（对于H堆叠），HMX和HMM的层间距随扭转角变小而呈减小变化趋势，而HXX的层间距变化则相反。
图 2 MoSe2 /WSe2摩尔晶格中的结构重构和局域层间距
在tbTMD中，Γ谷主要是由具有面外取向的pz和dz2轨道构成，K谷则主要由具有面内取向的px/py和dxy/dx2-y2轨道构成。这一特性使得Γ谷具有显著的层间杂化而K谷则受层间杂化较小。由于层间耦合随扭转角的减小而增强，因此在扭转角减小的过程中，  谷平带迅速向上移动，并在大约3.15˚超过K谷价带顶（K谷能带几乎不受影响）。随着扭转角减小至2.13˚，K谷平带形成。继续减小扭转角至1.7˚时，多条   谷平带和K谷能带形成，并且两类平带变得难以分辨。 图 3 随扭转角变化的能带结构
能带反折叠技术可以帮助人们找到这些平带到底起源那一个能谷。以下能带反折叠的结果清晰地揭示了  谷和 K 谷平带的形成与演化。可以看出，  谷在4.41˚的摩尔晶格中低于K谷，随着扭转角减小到3.15˚，  谷平带逐渐高于K谷。随着转角的减小，多条  谷平带产生并且高于K点的价带顶，而K谷平带则在转角达到2.13˚后才形成平带。 图 4  反折叠能带结构
波函数分析揭示了  谷和K谷平带受摩尔周期势的调制作用。在3.89˚时  平带已经形成，其波函数主要局域在HMX位点（能带2）。而K谷能带的波函数主要局域在HMX和HXX位点处的WSe2（能带1），此时波函数分布呈现为一个蜂窝格子。随着扭转角减小到1.7˚，  谷平带的波函数变得愈发局域并保持其图案不变（此时变成了3.15°时的能带1）。而随着K谷平带的形成，其对应的波函数分布从一个蜂窝格子向一个三角格子转变并变得局域（绿色箭头所示）。
图 5 K点处六个最高价带波函数的分布，序号代表能级（见图3）
小结‍‍
本文结合机器学习方法和能带反折叠技术研究了MoSe2/WSe2摩尔晶格的电子结构，这使得人们能够跟踪平带随转角的演化。结果发现，当扭曲角减小到 2.13˚时，会出现多个平带。由于  谷平带同时受层间耦合和结构重构的影响，而 K 谷平带主要由结构重构调制，因此，出现  谷平带所需要的转角远大于 产生K 谷平带的扭转角，并且    谷平带向更高能级的移动速度比 K 谷平带快得多。通过分析价带在 K 处的波函数特性，该研究发现 K 谷平带经历了六角到三角晶格的转变。研究者进一步讨论了 自旋轨道耦合（SOC）对MoSe2/WSe2摩尔晶格平带的影响。结果发现，与未扭转的 TMD 双层一样，SOC 对    谷平带的影响很小，但会导致 K谷的显著劈裂。在考虑SOC后，K谷平带的能级将高于    谷平带，即K 谷平带成为MoSe2/WSe2摩尔晶格的价带顶。
参考文献[1] M. H. Naik, S. Kundu, I. Maity, and M. Jain, Origin and evolution of ultraflat bands in twisted bilayer transition metal dichalcogenides: Realization of triangular quantum dots, Phys. Rev. B 102, 075413 (2020).[2] L. Zhang, J. Han, H. Wang, R. Car, and W. E, Deep potential molecular dynamics: A scalable model with the accuracy of quantum mechanics, Phys. Rev. Lett. 120, 143001 (2018).[3] H. Wang, L. Zhang, J. Han, and W. E, DeePMD-kit: A deep learning package for many-body potential energy representation and molecular dynamics, Comput. Phys. Commun. 228, 178 (2018).[4] J. Zeng, D. Zhang, D. Lu, P. Mo, Z. Li, Y. Chen, M. Rynik, L. Huang, Z. Li, S. Shi, Y. Wang, H. Ye, P. Tuo, J. Yang, Y. Ding,  Y. Li, D. Tisi, Q. Zeng, H. Bao, Y. Xia et al., DeePMD-kit v2: A software package for deep potential models, J. Chem. Phys. 159, 054801 (2023).[5] H. Li, Z. Wang, N. Zou, M. Ye, R. Xu, X. Gong, W. Duan, and Y. Xu, Deep-learning density functional theory Hamiltonian for efficient ab initio electronic-structure calculation, Nat. Comput. Sci. 2, 367 (2022).[6] X. Gong, H. Li, N. Zou, R. Xu, W. Duan, and Y. Xu, General framework for E(3)-equivariant neural network representation of density functional theory Hamiltonian, Nat. Commun. 14, 2848 (2023).[7] S. Shabani, D. Halbertal, W. Wu, M. Chen, S. Liu, J. Hone, W. Yao, D. N. Basov, X. Zhu, and A. N. Pasupathy, Deep moiré potentials in twisted transition metal dichalcogenide bilayers, Nat. Phys. 17, 720 (2021).上下滑动查看更多

---

*Source: https://mp.weixin.qq.com/s/HCbXe3AkSa6nEY-MY6-cRg*
