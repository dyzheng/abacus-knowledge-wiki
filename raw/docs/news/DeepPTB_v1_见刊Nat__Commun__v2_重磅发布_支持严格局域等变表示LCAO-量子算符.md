# DeepPTB v1 见刊Nat. Commun.，v2 重磅发布！支持严格局域等变表示LCAO-量子算符

> **日期**: 2024/08/15
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/D8HiolP1pyJUQxj7dw5_OQ
> **提取日期**: 2026-04-13

---

2023年，北京科学智能研究院(AI for Science Institute，Beijing)团队提出的DeePTB方法的v1版本上线arxiv并加入DeepModeling社区。在经过近一年的严格同行评审后，于近日（2024年8月8日）以"Deep learning tight-binding approach for large-scale electronic simulations at finite temperatures with ab initio accuracy"为题正式发表在国际学术期刊《自然·通讯》(Nature Communications)上[1]，DOI: 10.1038/s41467-024-51006-4 。

DeePTB v1版本专注于发展基于深度学习的紧束缚(tight-binding， TB)模型哈密顿量的构造方法，基于Slater-Koster TB参数化形式，以少量的基组（usually minimal-basis）构建第一性原理的电子等效模型。通过对TB参数中引入原子/键的局域化学环境，DeePTB在一系列关键材料体系上实现了接近DFT精度的TB哈密顿量预测。通过结合DeePMD-kit、TBPLaS等软件，实现百万原子量级的大体系的有限温系综的电子结构性质、光电响应性质的计算模拟。这一突破性进展引起了学界的广泛关注，并最终在Nat.  Commun. 期刊的发表。关于DeePTB版本的更多技术细节，感兴趣的读者可以参考DeePTB文章Nat Commun 15，6772 (2024)以及早期的公众号文章《DeePTB@DeepModeling:共建电子紧束缚哈密顿量高效建模软件》。
DeePTB v2：面向LCAO量子算符的全面升级
在v1版本论文审稿和发表的过程中，DeePTB项目组并未止步不前。团队在今年7月上线了DeePTB v2版本[2]，相对v1版本进行梳理与重构，将深度学习表示TB哈密顿量与E3等变表示包括KS哈密顿量、密度矩阵等量子算符矩阵在统一的软件框架实现。Slater-Koster TB 与 LCAO Kohn-Sham (KS) 哈密顿量都是在线性组合原子轨道(Linear Combination of Atomic Orbitals， LCAO) 下的哈密顿算符表示。区别在于 Slater-Koster TB 哈密顿量具有更高的约束即双中心近似且往往基组个数少。v1 版本中采用的Slater-Koster TB的构造可以统一采用Wigner-D matrix的旋转，实现高效并行的构造TB哈密顿矩阵，使得v2版本效率相对v1版本大幅提升。
同时，针对LCAO基组下量子算符的等变表示的高计算量，并行困难等问题，DeePTB团队采用了SO2加速张量积操作的方案，并且针对MPNN网络感知野（receptive field）随网络迭代增大的问题，设计了一种严格局域等变消息传递模型表示LCAO基组下单粒子算符矩阵的建模方法，叫做SLEM (Strictly Localized Equivariant Message-passing)。当然，DeePTB v2 版本同时也灵活地支持关闭严格局域的约束，此时模型叫做LEM(Localized Equivariant Message-passing)。DeePTB v2版本的发布，标志着DeePTB从一个专用的TB模型方案发展为一个更普适的第一性原理计算加速框架。下面将进行详细介绍DeePTB v2版本的核心创新之一SLEM模型。详情请参考文章：https://arxiv.org/abs/2407.06053
SLEM方案的背景及原理
预测密度泛函理论(DFT)框架下的量子算符矩阵(如哈密顿量、重叠矩阵和密度矩阵)对理解材料性质至关重要，但对大体系进行高效和可扩展的预测仍然是一个挑战。现有的基于消息传递神经网络(Message Passing Neural Networks， MPNNs)的方法虽然在报告的数据集上精度很高，但由于其迭代更新机制会扩大感受野(即节点聚合信息的范围)，限制了模型的并行化，泛化性能和可扩展性。由于量子算符的预测任务需要处理高维变量，这一挑战更加显著。因此，需要一种新的严格局域的消息传递机制，在保持高精度的同时提高模型的并行性和可扩展性，以处理大型复杂系统。
在传统的消息传递神经网络(MPNNs)，每轮节点/边的特征更新依赖于上一层节点/边更新后的特征，这种更新机制会导致感受野随着层数的增加增大。如图1(a)所示，经过两层更新后，节点的感受野从最初的  扩张到了  。这种扩张使得每个节点/边的输出特征依赖于巨大的输入原子/化学键环境，对并行化和可扩展性造成挑战。相比之下，SLEM采用了严格局域的特征更新方式。所谓"严格局域性"，是指在更新节点或边特征时，只依赖于固定范围内的原子环境信息，而不随网络深度的增加而扩展。如图1(b)所示，以节点更新为例，当更新第L层节点时，只依赖于L-1层同一节点和L=0层邻居节点的特征。通过巧妙的消息传递机制设计，SLEM模型始终将感受野限制在预定义的局域范围(  )内，并且兼顾了优秀的表达能力。
图1：SLEM的设计与传统MPNN在一维图上的比较说明。(a) MPNN消息传递。(b) SLEM消息传递。球和棍分别表示节点和边;箭头表示传递方向。rcut:预定义的截断半径; reff:两个隐藏层更新后的有效截断半径。L是层的索引。
SLEM模型架构
SLEM模型使用等变神经网络参数化哈密顿量、密度矩阵等量子算符，至于交叠积分矩阵，利用轨道交叠积分的严格双中心特征，采用Slater-Koster参数化，实现对交叠积分矩阵的不变表示。得益于v2版本中TB与E3等变表示的统一框架，SLEM大大降低了拟合交叠积分矩阵的开销。
图2. SLEM模型的设计。(a)模型的层次结构。从结构信息开始，例如原子序数、位移矢量的径向和角度部分生成初始化的隐藏特征、边特征和节点特征。初始化的双体隐藏特征将直接用于预测类Slater-Koster重叠积分参数，并经过转换构建重叠积分算符的(非)对角块。然后，其他特征将使用该设计的严格局域更新方案进行迭代更新。(b)-(d)展示了隐藏层更新 (b)、边更新 (c) 和节点更新 (d) 的详细信息。在更新之后，节点特征和边特征将使用Wigner-Eckart定理构建密度矩阵和哈密顿量等量子算符的(非)对角块。
这里着重介绍SLEM模型的严格局域等变表示方案。如图2所示，SLEM模型主要由以下几个部分组成:
1）输入编码:将原子种类、配位数、距离等物理化学信息编码为隐状态标量特征；2）特征初始化:初始编码标量，球谐函数等初始化边、隐状态特征以及节点特征；3）特征更新模块:通过一系列严格局域的节点/边信息更新操作，迭代更新隐状态特征、节点特征、和边特征。4）量子算符矩阵重构:利用更新后的节点特征和边特征重构哈密顿量、密度矩阵等表示量子算符。
SLEM的特征更新规则可以用以下公式概括:

综上，SLEM模型通过严格局域的消息传递方案，在更新节点和边特征时仅考虑固定范围内的原子环境，从而避免了感受野的无限扩张。这一设计不仅显著提升了数据利用效率，降低了计算开销，也为模型的并行化扫清了技术障碍，使得在超大体系上的高效模拟成为可能。此外，基于灵活性的考虑，DeePTB在软件中也同时实现了传统MPNN类似的方案，取消对严格局域性的约束，换之使用可学习随距离衰减的加权，实现等效的局域性质，即LEM(Localized Equivariant Message-passing)模型。无论是SLEM还是LEM，DeePTB v2中实现的所有等变模型都引入了高效的SO(2)卷积方案，将张量积的计算复杂度从O(l^6)降至O(l^3)，为处理重元素体系（DFT计算时需要引入高角动量基组(如f、g轨道)）提供了有力保障。
在算例验证中，DeePTB v2展现出了优异的性能表现。哈密顿量预测的精度达到了sub-meV量级，电子密度和重叠矩阵的预测误差更是在(~1e-5)，接近了单精度浮点数的机器精度。值得一提的是，得益于DeePTB v2同时预测哈密顿量与重叠矩阵的能力，模型在推断时完全独立于DFT软件。这大大简化了DeePTB的使用流程，降低了用户的门槛。同时，巧妙的Slater-Koster参数化方案使得引入重叠矩阵的训练几乎不增加模型参数量和训练时间。另外，SLEM模型的严格局域设计也为后续的多卡并行推断和大尺度模拟应用提供了便利。
DeePTB数据预处理工具：dftio
在开发和应用DeePTB的过程中，团队意识到将DFT输出的数据转换为机器学习模型输入并非易事，尤其是在面对不同的DFT软件和训练目标时。使用者通常需要克服一定门槛，理解DFT数据格式和模型输入的要求，然后编写特定的处理脚本进行数据预处理。为了方便用户和开发者社区对DFT软件的电子结构数据的高效读写，和格式转换需求，DeePTB团队发起了dftio项目。dftio旨在支持将各种DFT软件的输出直接转换为电子结构模型训练所需的标准数据格式，并提供读取标准格式的数据集支持，从而大幅降低DeePTB等电子结构模型的使用门槛，促进数据和方法的传播。同时基于统一的格式便利，借助dftio用户只需一行命令即可完成数据转换，无需涉足复杂的数据处理细节，做到"所见即所得"。此外dftio采用模块化设计提供灵活的接口，使用户或开发者可以轻松添加对新DFT软件的支持。目前，dftio支持以下DFT软件的输出转换(✔️表示已支持，更多功能持续开发中）
DFT软件原子结构本征值哈密顿量交叠积分密度矩阵ABACUS✔️✔️✔️✔️✔️SIESTA✔️
✔️✔️✔️RESCU✔️
✔️✔️
Gaussian✔️
✔️✔️✔️
DeePTB的未来:携手共创
最后，目前DeePTB取得了良好的进展和成绩，但是在实现第一性原理计算的全面革新的道路上，仍有许多挑战需要克服。为了进一步提升DeePTB的性能和适用范围，DeePTB团队正在与合作伙伴探索更多潜在的应用场景。作为一个开源项目，DeePTB团队真诚地邀请所有感兴趣的同仁的加入。无论您是提供宝贵的数据资源，还是参与模型或软件的开发，亦或是给出改进的建议，每一份贡献都将推动DeePTB向更高的目标迈进。欢迎各种形式的合作，包括但不限于实习、访问、博士后等合作研究，也鼓励大家通过GitHub Issues、邮件或其他方式与DeePTB团队交流讨论。
项目地址
目前DeePTB已经在DeepModeling社区开源。欢迎使用或加入。
DeePTB项目地址：https://github.com/deepmodeling/DeePTB
dftio项目近期正申请上线DeepModeling社区，更多细节敬请关注。
如何加入
如果你对DeePTB有兴趣，或者是有新的想法，都欢迎通过GitHub或者发邮件或者微信等方式与DeePTB团队联系。您也可以关注「深度势能」和「北京科学智能研究院AISI」公众号并加入DeePTB用户交流群，交流问题和心得。（如果二维码无法加入，请添加深度势能小编微信：deeppotential，小编会手动拉你入群）
教学案例
为了方便大家上手，实现DeePTB的基本使用，DeePTB团队开发者们在Bohrium平台上提供了一个使用DeePTB训练的Notebook实例教程。可通过如下链接访问该实例:
Notebook链接https://dwz.cn/JAiQ6IDt
Notebook链接https://dwz.cn/SdoMNN7G
参考文献[1] Q. Gu, Z. Zhouyin, S. K. Pandey, P. Zhang, L. Zhang, and W. E, Deep Learning Tight-Binding Approach for Large-Scale Electronic Simulations at Finite Temperatures with Ab Initio Accuracy, Nat Commun 15, 6772 (2024).[2] Z. Zhouyin, Z. Gan, S. K. Pandey, L. Zhang, and Q. Gu, Learning Local Equivariant Representations for Quantum Operators, arXiv:2407.06053.

---

*Source: https://mp.weixin.qq.com/s/D8HiolP1pyJUQxj7dw5_OQ*
