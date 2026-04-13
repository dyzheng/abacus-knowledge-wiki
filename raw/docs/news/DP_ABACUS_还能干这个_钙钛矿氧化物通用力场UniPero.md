# DP+ABACUS 还能干这个：钙钛矿氧化物通用力场UniPero

> **日期**: 2023/09/06
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/ua0e4zO2t3kjTjVbNPee2Q
> **提取日期**: 2026-04-13

---

近日，西湖大学理学院刘仕课题组与北京科学智能研究院、深势科技合作，运用具有注意力机制和迁移能力的深度势能模型（DPA-1）[1, 2]，开发适用于钙钛矿氧化物的通用力场UniPero。在该研究中，根据“模块化开发深度势”（ModDP）的基本思路 [3] 和DP-GEN并发数据生成方案 [4, 5]，研究团队构建了一个较为精炼的训练数据集（<20,000个构型），涉及14种金属元素、26种不同类型的钙钛矿氧化物的200多种组分。得益于DPA-1强大的可表示性和可迁移性，UniPero能够近乎完美的拟合训练数据集中由第一性原理计算获得的构型能量与原子力。值得提及的是，本研究中所有的第一性原理计算均采用了国产第一性原理软件原子算筹（ABACUS）[6] 来完成。进一步测试表明，UniPero不仅能实现对由多种元素组成的钙钛矿氧化物及其任意组分固溶体的分子动力学模拟，还能够准确预测多种铁电氧化物在升温过程中的相变顺序，包括复杂的三元驰豫铁电固溶体Pb(In1/2Nb1/2)O3–Pb(Mg1/3Nb2/3)O3–PbTiO3 （PIN–PMN–PT）. 相关研究成果以“A universal interatomic potential for perovskite oxides”为题发布在arXiv:2309.06391，博士生武静、杨季元、刘袁今生为共同第一作者，张铎、张与之、张林峰为力场开发提供了技术支持。为促进UniPero的进一步发展与完善，开发团队目前依托Bohrium Notebook平台，已公开发布训练数据集、力场模型以及相应的力场性能自动测试流程 [7]。
研究背景在计算机辅助药物设计（computer-aided drug design，CADD）领域，经典力场如CHARMM、AMBER和GROMOS能够高效准确地描述许多生物分子内部的原子间相互作用。基于这些力场的分子动力学模拟（molecular dynamics, MD）已经被广泛用于研究药物-受体相互作用、蛋白质构象变化、筛选药物靶点、揭示药物结合机制等，是指导新药物设计和发展新型治疗方法的强大工具。然而，在计算机辅助材料设计（computer-aided materials discovery）领域，分子动力学模拟尚未像在CADD中那样被广泛采用，这主要是由于缺乏适用于固体材料的通用力场。目前，许多适用于固体材料的力场都是为特定材料量身定制的，仅覆盖了有限的化学和组分空间。通用力场的缺失严重制约了分子动力学模拟在探索和研究新材料方面的应用。
研究成果本工作重点关注ABO3型钙钛矿氧化物，这是一类重要的功能氧化物，其钙钛矿结构能够容纳元素周期表中几乎所有的金属元素。为有效地构建涉及大量金属元素的训练数据集，研究团队基于ModDP的基本思路，循序渐进地增加数据的复杂度（元素数目），逐层拓展UniPero的适用范围。如图1a所示，首先基于DP-GEN通过迭代更新获得三元素（含氧元素）钙钛矿如PbTiO3、SrTiO3、BaTiO3等体系的收敛数据集。这些三元素钙钛矿的收敛数据集将作为初始数据集，之后引入四元素钙钛矿及其固溶体，如PbZrxTi1-xO3、PbxSr1-xTiO3等体系的相关数据，并运用DP-GEN进行进一步迭代，获得相应的收敛数据集。最终获得的训练数据集包含约20,000个构型，涉及14种金属元素、26种不同类型的钙钛矿氧化物的200多种组分。UniPero对这些数据具有极高的拟合精度，能量和原子力的平均绝对误差值分别为1.75 meV/Å和0.054 eV/Å（图1b-c）。

图1. （a）钙钛矿氧化物通用力场的开发流程。UniPero与DFT对训练数据集中约20000个构型的（b）相对能量（∆E）和（c）原子力的预测比较。
研究团队选取了10种具有代表性的钙钛矿氧化物，提出通过两类测试来评估UniPero的适用性：Task I - 在不同温度下进行第一性原理分子动力学（AIMD）模拟，并利用UniPero来计算AIMD轨迹构型的能量和原子力（这些AIMD轨迹未用于训练UniPero）；Task II – 使用UniPero在不同温度下进行经典分子动力学模拟，并使用DFT来计算这些轨迹构型的能量和原子力。测试结果表明，UniPero在两组测试中均表现出色，能量和原子力的平均绝对误差值分别为1.45 meV/Å和0.052 eV/Å。进一步，研究团队还利用UniPero，通过MD模拟多种钙钛矿氧化物在升温过程中的相变行为，理论预测结果与实验观测的相变顺序一致（图2），从而进一步证明了UniPero的可靠性。例如，UniPero准确预测了PbTiO3和Pb0.5Sr0.5TiO3的四方–立方相变、PbZr0.5Ti0.5O3的的菱方–四方–立方相变、BaTiO3和K0.5Na0.5NbO3的菱方–正交–四方–立方相变、以及不同组分的PIN–PMN–PT的四方–立方相变等。
图2. 基于UniPero分子动力学模拟获得的晶格常数与温度的依赖关系。
为了验证模型的可靠性和其揭示物理机制的能力，研究团队设计了一个更具挑战性的测试：利用UniPero对含有六种元素的三元弛豫铁电固溶体Pb(In1/2Nb1/2)O3–Pb(Mg1/3Nb2/3)O3–PbTiO3进行了大尺度分子动力学模拟（体系由40,000原子构成）。通过统计200 K低温下阳离子相对于其周围氧笼中心的局域位移分布，研究团队发现Pb、 Ti、Nb、In、Mg离子在z方向上有明显的平均位移，且其偏离程度依此减小，而在x和y方向的平均位移为零，与宏观晶格所展现的四方相特性相符。随着温度升高，z方向平均位移逐渐减少 （图3a-c）。这些局域位移分布也揭示了PIN-PMN-PT这种弛豫铁电体与典型的铁电材料如PbTiO3的显著局域结构差异：在居里温度以下，前者的阳离子位移分布更趋于各向同性，而后者的阳离子位移分布则明显有取向性（沿着极化轴方向）。更深入地，通过分析不同温度下动力学轨迹，研究团队发现相较于B位阳离子，Pb离子的局域位移的幅度对温度的敏感性较不明显（图3d-e）。甚至在高于理论Tc的400 K时，许多Pb离子仍保持其局部位移；然而，在200 K低温时，部分B位阳离子已经呈现非极性状态，随着温度升高，非极性的B位阳离子数量增加。值得强调的是，由于大量Pb离子维持其局域位移，MD模拟掲示的微结构并不支持传统的局域纳米畴（polar nanoregions, PNRs）理论。Pb和B位阳离子之间显著不同的局域对称破缺行为有助于深入理解铅基弛豫铁电材料的巨压电效应。
图3.基于UniPero分子动力学模拟由40,000原子构成的0.29PIN-0.45PMN-0.26PT弛豫铁电体。沿着 (a) x轴、(b) y轴、(c) z轴的离子位移概率密度分布随温度的变化。不同温度下， (d) A位和(e) B位离子局域位移分布。每个白色箭头表示晶胞内的局域位移，其背景颜色代表方向。需要注意的是，如果局域位移的幅度小于0.1 Å，则背景颜色为白色。
小结钙钛矿通用力场UniPero的成功开发，表明DPA-1具有强大的可表示性和可迁移性，也为研究ABO3型钙钛矿氧化物材料提供了重要的计算工具。值得指出的是，本工作的全部训练数据集和测试代码已公开发布。对于没有涵盖在本工作的相关铁电固溶体系，UniPero模型可以通过自动化工作流补充少量数据实现精确描述。研究团队希望借此促进UniPero的进一步发展与完善，拓展其适用范围，从而促进分子动力学在模拟固体材料领域的常规化和高效化使用，助力计算辅助材料设计。
Bohrium Notebook点击下方小程序打开Notebook，快速上手钙钛矿通用力场UniPero：
Notebook链接https://nb.bohrium.dp.tech/detail/6516485150
参考文献[1] L. Zhang, J. Han, H. Wang, R. Car, and W. E, Deep potential molecular dynamics: A scalable model with the accuracy of quantum mechanics, Phys. Rev. Lett. 120, 143001 (2018).
[2] D. Zhang, H. Bi, F.-Z. Dai, W. Jiang, L. Zhang, and H. Wang, DPA-1: Pretraining of attention-based deep potential model for molecular simulation, arXiv:2208.08236 (2022)[3] J. Wu, J. Yang, L. Ma, L. Zhang, and S. Liu, Modular development of deep potential for complex solid solutions, Physical Review B 107, 144102 (2023).[4] L. Zhang, D.-Y. Lin, H. Wang, R. Car, and W. E, Active learning of uniformly accurate interatomic potentials for materials simulation, Phys. Rev. Materials 3, 023804 (2019).[5] Y. Zhang, H. Wang, W. Chen, J. Zeng, L. Zhang, H. Wang, and W. E, DP-GEN: A concurrent learning platform for the generation of reliable deep learning based potential energy models, Comput. Phys. Commun. 253, 107206 (2020)[6] M. Chen, G. Guo, and L. He, Systematically improvable optimized atomic basis sets for ab initio calculations, J. Phys.: Condens. Matter 22, 445501 (2010)[7] https://nb.bohrium.dp.tech/detail/6516485150上下滑动查看更多推荐阅读

---

*Source: https://mp.weixin.qq.com/s/ua0e4zO2t3kjTjVbNPee2Q*
