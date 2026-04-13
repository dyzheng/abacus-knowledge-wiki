# ABACUS 还能干这个？借助AI 来描述半导体中的电子动能

> **日期**: 2024/11/18
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/ttVbDRfNUXLW1fhg7uvxJg
> **提取日期**: 2026-04-13

---

近日，来自北京大学应用物理与技术研究中心的在读博士生孙亮和陈默涵研究员，在国产开源密度泛函理论软件ABACUS（原子算筹）中实现了一种机器学习动能泛函（multi-channel ML-based Physically-constrained Non-local KEDF, CPN KEDF），此泛函采用了多通道架构，将对此前针对简单金属体系构建的MPN KEDF（ML-based Physical-constrained Non-local KEDF）[1]拓展到了半导体体系，在计算基态能量、基态电荷密度等测试中均获得了较好的结果，为发展适用范围更广的机器学习动能泛函打下了基础。文章题为“Multi-channel machine learning based nonlocal kinetic energy density functional for semiconductors”，已在Electronic Structure期刊上发表（DOI:10.1088/2516-1075/ad8b8c）[2]。
研究背景‍‍
无轨道密度泛函理论及动能泛函
无轨道密度泛函理论（Orbital free density functional theory, OFDFT）是一种高效的密度泛函理论算法，得益于其  或  的计算复杂度（  是体系的原子数），可以处理包含数百万原子的体系。相比之下，常用的Kohn-Sham DFT（KSDFT）的计算复杂度一般为  ，最大可处理包含上千原子的体系。OFDFT算法已实现在ABACUS中，介绍及教程见ABACUS线上中文文档：https://mcresearch.github.io/abacus-user-guide。
之所以拥有较低的计算复杂度，是因为OFDFT将非相互作用动能近似为只依赖于电荷密度的动能泛函（kinetic energy density functional, KEDF），因此可以省略KSDFT中最为耗时的对角化哈密顿矩阵、求解单电子轨道的步骤。另一方面，由于在凝聚态及分子体系中，动能与总能量的大小处于同一量级，因此动能泛函的近似精度很大程度上决定了OFDFT计算的精度。
在过去的几十年中，研究者们提出了许多不同的动能泛函形式，如适用于简单金属的Wang-Teter (WT)[3], Wang-Govind-Carte (WGC)[4] KEDF，适用于半导体的Huang-Carter (HC)[5]等，但仍然缺少一种可以同时描述简单金属与半导体的动能泛函。
基于机器学习的动能泛函
近年来，人们开始尝试借助机器学习来构建动能泛函，即用机器学习方法拟合电荷密度或原子构型到动能的映射。到目前为止，机器学习泛函的构建方法还没有形成统一的范式，但我们为机器学习泛函提出了三条基本要求：
1. 包含非局域信息：由于非相互作用动能是一个高度非局域的量，机器学习泛函应该引入非局域的电荷密度信息；
2. 满足物理限制：尽管非相互作用动能的严格形式未知，但我们已知其一系列物理性质，比如标度率，Pauli势、Pauli能密度的非负性，自由电子气（free electron gas, FEG）极限等，测试表明，在机器学习模型中引入这些物理形式可以提升其精度和可移植性；
3. 实际计算稳定：算法的稳定性是其能用于实际计算的基础。
基于这三点要求，我们构建了MPN泛函，它用形如  的非局域描述子引入了非局域信息，其中  为核函数，  为电荷密度的函数。此外，MPN泛函通过网络架构和输入输出的设计引入了上面提到的三条物理限制，并通过在损失函数中加入势能项等方式保证了实际计算的稳定性。测试表明，MPN泛函在简单金属及其合金中达到了非局域泛函的精度。
然而，我们发现MPN泛函在半导体体系中的拟合能力有限，原因是半导体与简单金属的电荷密度有着不同的性质：简单金属的电荷密度接近于均匀电子气，而半导体中既有局域在共价键中的电子，也有剩余的离域电子。因此我们引入了“多通道”架构来更好地描述半导体中的电子。
神经网络设计‍‍
  多通道架构
如图所示，我们将MPN泛函的核函数缩放为  ，用它替换MPN泛函描述子中的核函数，则可以将输入的电荷密度转化为一组新描述子，因此我们称缩放后的核函数定义了一个“通道”。当  时，核函数被压缩，我们期望它去捕捉局域电子的信息，反之，当  时，核函数被拉伸，我们期望其捕捉离域电子的信息。最终，我们将来自不同通道的描述子组合成一个新的向量，将其输入到与MPN泛函相同架构的神经网络中，得到最终的动能泛函。

我们将新的泛函命名为  泛函，其中下标n表示通道数，为了研究不同通道数对泛函精度的影响，我们构建了 ，， 三种不同的泛函，其具体的描述子和参数见下表。

损失函数与训练集
CPN泛函采用与MPN泛函相同的损失函数，  其中  是实空间格点数，  、   分别代表 和 的平均值。
其中，第一项由增强因子定义，包含了能量的信息，第二项由势能定义，保证了机器学习模型的计算稳定性，第三项保证自由电子气的修正不会过大，以保证计算的稳定性。
在下面的测试中，CPN泛函的训练集包含十个半导体体系，包括立方金刚石构型的硅（Si），以及闪锌矿构型的AlP，AlAs，AlSb，GaP，GaAs，GaSb，InP，InAs和InSb。每个体系包含  个实空间格点，因此训练集共包含196830个格点。
结果

上图展示了立方金刚石构型Si的能量-体积曲线。只包含一个通道的   KEDF无法给出光滑的曲线，而随着通道数的增加，   KEDF的精度已经超过了WGC KEDF，而  KEDF达到了与KSDFT和HC KEDF相近的精度。

这里展示了不同方法得到的来自训练集的立方金刚石Si、闪锌矿构型GaAs，以及来自测试集的六角金刚石Si以及纤锌矿构型GaAs的基态电荷密度。首先，三种CPN泛函都能得到光滑的电荷密度。其次，随着包含通道数的增加，CPN泛函的精度逐渐提升，表明多通道架构可以有效提升机器学习泛函对半导体的描述能力。最后，对于共价键结构的描述是动能泛函领域的一大难题，如图所示，即使是专为半导体设计的HC泛函，也明显低估了共价键处的电荷密度。而无论是在训练集还是测试集中，包含五个通道的   KEDF都可以精确地复现共价键结构，这表明其描述子以及多通道架构有效地捕捉到了半导体电荷密度的特征。
参考文献[1] Sun L, Chen M. Machine learning based nonlocal kinetic energy density functional for simple metals and alloys[J]. Physical Review B, 2024, 109(11): 115135.[2] Sun L, Chen M. Multi-channel machine learning based nonlocal kinetic energy density functional for semiconductors[J]. Electronic Structure, 2024.[3] Wang L W, Teter M P. Kinetic-energy functional of the electron density[J]. Physical Review B, 1992, 45(23): 13196.[4] Wang Y A, Govind N, Carter E A. Orbital-free kinetic-energy density functionals with a density-dependent kernel[J]. Physical Review B, 1999, 60(24): 16350.[5] Huang C, Carter E A. Nonlocal orbital-free kinetic energy density functional for semiconductors[J]. Physical Review B, 2010, 81(4): 045206.上下滑动查看更多

点击下方即可跳转 Bohrium® 小程序查看论文详细信息：

---

*Source: https://mp.weixin.qq.com/s/ttVbDRfNUXLW1fhg7uvxJg*
