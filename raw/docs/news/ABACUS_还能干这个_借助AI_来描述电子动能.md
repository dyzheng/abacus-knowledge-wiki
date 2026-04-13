# ABACUS 还能干这个？借助AI 来描述电子动能

> **日期**: 2024/03/19
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/fm5hS9f4yF_KZB9UBqGkvg
> **提取日期**: 2026-04-13

---

近日，来自北京大学应用物理与技术研究中心的在读博士生孙亮和陈默涵研究员，在国产开源密度泛函理论软件ABACUS（原子算筹）中，使用基于局域赝势和平面波基组的方法实现了一种基于机器学习且满足物理限制的非局域动能泛函（ML-based Physical-constrained Non-local KEDF, MPN KEDF），利用MPN KEDF对包括Li、Mg、Al和59种合金进行了系统测试，获得了较好的结果，为基于机器学习的密度泛函构建提供了新的思路。文章题为“Machine learning based nonlocal kinetic energy density functional for simple metals and alloys”的论文已在PHYSICAL REVIEW B期刊上发表（DOI:10.1103/PhysRevB.109.115135）。
研究背景无轨道密度泛函理论
无轨道密度泛函理论（Orbital free density functional theory, OFDFT）是密度泛函理论的一种，已经实现在ABACUS中。“无轨道”是指在计算过程中不用求解单电子轨道，这也是它区别于Kohn-Sham DFT (KSDFT)的地方。相比KSDFT，OFDFT拥有更高的计算效率，其计算体系最大可达到百万原子的量级，而对于KSDFT来说，最大能计算上千原子大小的体系。
二者效率差别的原因在于，KSDFT中，先用电荷密度构建哈密顿矩阵，求解哈密顿矩阵本征态得到单电子轨道，再由它们组合成电荷密度，这个迭代过程称为自洽场迭代，由于其中包含矩阵对角化的操作，其计算复杂度一般为。在此过程中，单电子轨道不仅用于计算电荷密度，还被用于非相互作用动能、赝势非局域部分的计算，如果采用杂化泛函，则它们还被用于计算精确交换能。在OFDFT中，不再引入单电子轨道的概念，一般直接采用截断牛顿法、共轭梯度法等优化方法直接求解能量泛函的极小值，省去了矩阵对角化的步骤，因此其计算复杂度可以降低为。
但另一方面，由于缺少单电子轨道的信息，OFDFT无法从单电子轨道精确计算非相互作用动能，而是需要构建动能密度泛函（kinetic energy density functional, KEDF），直接由电荷密度计算。对于凝聚态体系或分子体系，的大小与总能量在同一量级，因此OFDFT的精度强烈依赖于动能泛函的近似精度。目前来说，OFDFT的精度一般低于KSDFT，但由于其效率优势，已被应用于合金、液态金属、团簇、温稠密物质等体系。
动能泛函
根据是否包含非局域信息，动能泛函可以分为半局域和局域（semi-local, local）泛函，以及非局域（non-local）泛函两大类，一般而言，非局域泛函精度更高，而半局域和局域泛函计算效率更高。常用的非局域泛函有适用于简单金属的Wang-Teter (WT)[2], Wang-Govind-Carte (WGC)[3] KEDF，适用于半导体的Huang-Carter (HC)[4]等。但如何系统构建一个同时适用于半导体和金属体系的动能泛函仍然是一个问题。也由于缺乏一种高精度、高效率、计算稳定、使用范围广的动能泛函，OFDFT的应用场景较为受限。

近年来，有课题组尝试使用机器学习（machine learning, ML）的方法来拟合动能泛函，但这些尝试要么只引入了半局域的信息，从而达到半局域泛函的精度，要么违反了一些已知的物理限制，比如标度率，Pauli势、Pauli能密度的非负性，自由电子气（free electron gas, FEG）极限等，此外，由于较低的计算稳定性，很多基于机器学习的动能泛函无法完成自洽的OFDFT计算。
本工作中，我们提出了一种基于机器学习、满足物理限制的非局域动能泛函（ML-based Physical-constrained Non-local KEDF, MPN KEDF），并在简单金属及其合金中达到了非局域泛函的精度，为进一步探索同时适用于半导体和金属体系的机器学习动能泛函奠定了基础。
神经网络设计OFDFT中，可以分为两项之和，一项为严格下限[5]，另一项为Pauli能，其中为Thomas-Fermi (TF)泛函[6]的动能密度，对于自由电子气精确成立，称为Pauli能的增强因子（enhancement factor）。相应的，对应的势能项为，对应的势能称为Pauli势，定义为。

图1：使用神经网络来推断电子动能
MPN KEDF实现在ABACUS中，如图1所示，其主体是一个包含三个隐藏层，每层十个节点的深度网络，其输入为四个定义在实空间格点上的无量纲的描述子，均由电荷密度计算得到，输出定义为该格点上的Pauli能增强因子，也是一个无量纲的数。下面我们进一步解释描述子和计算流程的设计，以及如何在此过程中引入非局域信息和物理限制。
非局域信息的引入
MPN KEDF通过描述子的定义引入非局域信息。图1中的四个描述子中，包含了电荷密度的梯度信息，为半局域参数，其中。其余三个参数均包含了非局域信息，分别定义为，，，其中包含了密度的涨落信息，称为核函数，其形式与WT KEDF的核函数类似，在时趋于，在时趋于。
物理限制的引入
MPN KEDF共满足三个物理限制：标度率，Pauli能密度的非负性，以及自由电子气极限，其中标度率通过描述子的定义引入，Pauli能密度非负和自由电子气极限通过后处理引入。动能泛函的标度率为，其中，为一正实数。可以证明，如果描述子满足，则如图1中定义的严格满足标度率。MPN KEDF的四个描述子均满足此关系，因此MPN KEDF严格满足标度率。Pauli能密度非负要求Pauli能增强因子非负，自由电子气极限要求在自由电子气极限下。在自由电子气极限下，四个描述子都等于，将它们输入深度网络，得到的输出标记为，最终Pauli能增强因子定义为，其中是一个常用的激活函数，它满足，且。因此这样定义的同时满足了非负性和自由电子气极限两个物理限制。
损失函数与训练集
神经网络训练过程中，损失函数定义为
其中是实空间格点数，、分别代表和的平均值。损失函数中，第一项由增强因子定义，包含了能量的信息，第二项由势能定义，保证了MPN KEDF的计算稳定性，第三项保证自由电子气的修正不会过大，以保证计算的稳定性。在下面的测试中，MPN KEDF的训练集包含了八个金属体系，包括三种简单金属：体心立方锂（bcc Li），面心立方镁（bcc Mg），面心立方铝（fcc Al），以及五种合金：(mp-976254),(mp-1094889)，(mp-978271)，，(mp-10890)，括号中为Materials Project上的构型ID。每个体系包含个实空间格点，因此训练集共包含157464个格点。
结果为了测试MPN KEDF的精度、稳定性和可移植性，搭建了两个测试集，一个由简单金属Li，Mg，Al组成，每种金属准备了四种构型，因此共包含十二种构型，另一个由59种合金组成，包括20种Li-Mg合金，20种Mg-Al合金，10种Li-Al合金，和9种Li-Mg-Al合金。
简单金属
在简单金属训练集中，用MPN、WT（非局域）、WGC（非局域）、Luo-Karasiev-Trickey（LKT，半局域）[7]、TFλvW（半局域）[8]泛函分别计算了十二种构型的体材料性质，包括弹性模量，平衡体积和平衡能量。将它们与KSDFT的结果比较，计算出平均绝对相对误差（mean absolute relative error, MARE）如图2所示，两种半局域泛函的误差显著大于两种非局域泛函，而MPN KEDF的误差与非局域泛函WT和WGC KEDF接近，远小于半局域泛函。这说明MPN KEDF确实有效地包含了非局域信息。

合金
在合金训练集中，用MPN、WT、LKT、TFλvW泛函分别计算了59种合金的总能量以及形成能，并与KSDFT的结果做了对比，如图3所示。计算总能量时，TFλvW KEDF的结果系统性地偏小，而计算形成能时，LKT KEDF的结果系统性地偏大，表明两种半局域泛函的精度有限。MPN KEDF和WT KEDF的结果都与KSDFT符合得很好，这说明MPN KEDF达到了非局域泛函的精度，也体现出了非局域信息的重要性。值得一提的是，WGC KEDF在处理此测试集中的九种合金时，计算无法收敛，因此WGC KEDF的结果在图中没有展示，相比之下，MPN KEDF都能收敛，展示了MPN KEDF的计算稳定性。此外，这59种合金都未出现在训练集中，因此上述结果也说明MPN KEDF具有较高的可移植性。

总之，MPN KEDF在两个测试集中都表现出了非局域泛函的精度，较高的计算稳定性和可移植性。这也展示了在动能泛函中引入非局域信息和物理限制的重要性。在接下来的工作中，我们将尝试把MPN KEDF从简单金属及其合金推广到半导体乃至小分子体系，从而在提升OFDFT计算精度的同时，拓宽OFDFT的应用场景。
参考文献[1] Sun L, Chen M. Machine-Learning-Based Non-Local Kinetic Energy Density Functional for Simple Metals and Alloys, arXiv:2310.15591.
[2] Wang L W, Teter M P. Kinetic-energy functional of the electron density[J]. Physical Review B, 1992, 45(23): 13196.[3] Wang Y A, Govind N, Carter E A. Orbital-free kinetic-energy density functionals with a density-dependent kernel[J]. Physical Review B, 1999, 60(24): 16350.[4] Huang C, Carter E A. Nonlocal orbital-free kinetic energy density functional for semiconductors[J]. Physical Review B, 2010, 81(4): 045206.[5] Weizsäcker C F. Zur theorie der kernmassen[J]. Zeitschrift für Physik, 1935, 96(7-8): 431-458.[6] Fermi E. Statistical method to determine some properties of atoms[J]. Rend. Accad. Naz. Lincei, 1927, 6(602-607): 5.[7] Luo K, Karasiev V V, Trickey S B. A simple generalized gradient approximation for the noninteracting kinetic energy density functional[J]. Physical Review B, 2018, 98(4): 041111.[8] Berk A. Lower-bound energy functionals and their application to diatomic systems[J]. Physical Review A, 1983, 28(4): 1908.上下滑动查看更多

---

*Source: https://mp.weixin.qq.com/s/fm5hS9f4yF_KZB9UBqGkvg*
