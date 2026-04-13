# DP 还能干这个？深度势能结合DeepKSA+BACUS 研究溶液中的质子转移

> **日期**: 2023/11/22
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/qIgB2yBWz_ABVNwwTsz4SQ
> **提取日期**: 2026-04-13

---

超前的理论需要同落后的算力之间的矛盾，通常是当下模拟场景的痛点之一。以往复杂的问题寻求简单化，而原本简化太多的问题，现在需要我们再逐步复杂化，于是有了以下这篇工作。
近日，题为“Intramolecular and water mediated tautomerism of solvated glycine”的研究工作 [1] 上线 arXiv。该论文以经典的甘氨酸同构异化过程为例，尝试将 DeePKS+ABACUS[2]，DeePMD [3]，OPES [4]，Voronoi CVs [5]等系列方法结合，拓展至溶液中的质子转移反应。其中借助 DeePKS+ABACUS 和 DeePMD 高效运行了在杂化泛函 M06-2X [6] 精度下的分子动力学模拟，基于 Voronoi CVs 的 OPES 方法则加速采样了质子转移的稀有事件。最终还原了涵盖多种甘氨酸结构及其相互转换的精确自由能面，并发现了由质子转移所主导的同构异化路径。该工作流有望拓展至更多需要在高精度势能面下，才能描述准确的稀有反应。
论文作者为Pengchao Zhang1,2, Axel Tosello Gardini2, Xuefei Xu1,*, and Michele Parrinello2,*.1 Center for Combustion Energy, Department of Energy and Power Engineering, Tsinghua University2 Atomistic Simulations, Italian Institute of Technology
图：TOC[1]
研究背景刚开始关注“水”这个体系时，发现看似简单的体系仍然有很多开放性的问题值得被探讨，质子转移过程就是其中之一。如下图，目前被广泛接受的是 1805 年 Grotthuss 提出的质子传递机理，即以氢氧成断键的方式完成结构性转移，同时水溶剂环境下的水合氢离子(H3O+)和氢氧根(OH-)也完成了扩散。
图：Grotthuss质子传递机理 [7]
描述以上过程在纯水体系下的场景，其实在 20 年多前 Parrinello 课题组已经用 CPMD 探索过 [8,9]。现在我们加了一个最简单的氨基酸到水里，即使这也是一个被大家探索过的经典体系，但目前鲜有尝试把势能面精度推到杂化泛函去做增强采样，其中的潜在质子转移通道还待探索。用杂化泛函算小分子有机体系，在量化软件中几乎是入门级别的精度，但面临的难点是要去跑分子动力学，计算量会难以负担，我们将借助 DeePKS 方法来加速势能面的构建。
研究方法DeePKS 会嵌入到以往类似 DP-GEN 的工作逻辑中，工作流总共分为 6 步：
用 OPES-explore 方法跑增强采样，收集训练集构象坐标；取第 1 步中上百帧的构象进行 M06-2X 单点计算，构建 DeePKS 训练集；基于第 2 步训练集，外加 PBE 单点计算，依据如下 loss，协同 ABACUS 迭代训练 DeePKS 模型 (其精度要接近 M06-2X，速度略大于 PBE，以此取代标准 M06-2X)；
取第 1 步中上万帧的构象进行 PBE-based DeePKS 单点计算（下式的总哈密顿量被修正），构建 DP 训练集;
基于第 4 步训练集，依据如下 loss，训练 DP 模型 (其精度要接近 M06-2X，速度略大于经典力场)；
以第 5 步的 DP 模型为势能面跑 DPMD，同时用基于 Voronoi CVs (核心在下式，要判定 O 原子的邻近 H 原子数)的 OPES 方法跑增强采样。

区别于 Metadynamics，OPES (one-the-fly probability enhanced sampling) 的核心在 biasing 和 reweighting 之间的相互转换，即可以通过 on-the-fly 的方式拿到 unbiased probability。

从而依据下式，并根据第 6 步的输出数据，画出收敛的自由能面。

图：工作流程 [1]
关于收集到的构象空间分布，我们设计了 Voronoi CVs 来区分这些构象，即将质子转移坐标从高维空间降维，以便可视化。下图中的等值线是取自最后的自由能面，每一个点对应一个构象。这些点基本覆盖了自由能面区域，如果 DPMD 总是跑崩，可能是训练集数据点不够覆盖所研究的构象空间。如果不做增强采样会怎么样？发生反应的时间尺度可能会很长，大概率构象会集中在最稳定的 [Z] 位置附近 （[N]， [Z] ，[A]，[C]分别对应Neutral，Zwitterionic，Anionic，Cationic glycine states）。
图：训练集的构象分布 [1]
关于模型精度，DP 模型是按照 DeePKS 模型标定的数据训练，因此 DP 模型的精度会比 DeePKS 模型略低，但对比 DFT 其实精度已经够用。

研究结果下图绘制了收敛后的自由能面与两个 CV 值 SP 和 Sd 的关系，这两个 CV 值分别反映了甘氨酸的质子化状态和分子内外电荷-电荷距离。在一维自由能面中，可将它们的自由能差清楚区分开来，结果与实验结果十分吻合。
图：自由能面 [1]
按照自由能面和采样轨迹，我们确定了 3 条 [N] 到 [Z] 的质子转移路径。即 Intra-PT：分子内的质子转移；H3O+ - PT：分子间的质子转移，即借助H3O+ 的扩散；OH- -PT：分子间的质子转移，即借助 OH- 的扩散，这条路径未在以往文献中报道过。由于 H3O+ 和 OH- 对应溶剂结构的不同，所展现出来的电荷距离也有所不同。
图：质子转移路径及其特征 [1]
以上篇幅有限，点击下方小程序打开 Notebook，详细了解 DeePKS 及上手案例。
Notebook链接https://nb.bohrium.dp.tech/detail/8742877753
Notebook链接https://nb.bohrium.dp.tech/detail/7144731675Notebook链接https://nb.bohrium.dp.tech/detail/9874998164参考文献[1] Intramolecular and water mediated tautomerism of solvated glycine. arXiv preprint arXiv:2311.05917 (2023).[2] DeePKS+ ABACUS as a Bridge between Expensive Quantum Mechanical Models and Machine Learning Potentials. The Journal of Physical Chemistry A 126.49 (2022): 9154-9164.[3] DeePMD-kit v2: A software package for deep potential models. The Journal of Chemical Physics 159.5 (2023).[4] Rethinking metadynamics: From bias potentials to probability distributions. The journal of physical chemistry letters 11.7 (2020): 2731-2736.[5] Microscopic description of acid–base equilibrium. Proceedings of the National Academy of Sciences 116.10 (2019): 4054-4057.[6] The M06 suite of density functionals for main group thermochemistry, thermochemical kinetics, noncovalent interactions, excited states, and transition elements: two new functionals and systematic testing of four M06-class functionals and 12 other functionals. Theoretical chemistry accounts 120 (2008): 215-241.[7] Double-layer distribution of hydronium and hydroxide ions in the air-water interface. ChemRxiv (2023).[8] The nature of the hydrated excess proton in water. Nature 1999, 397 (6720), 601-604.[9] Autoionization in liquid water. Science 2001, 291, 2121–2124.上下滑动查看更多

---

*Source: https://mp.weixin.qq.com/s/qIgB2yBWz_ABVNwwTsz4SQ*
