# ABACUS 还能干这个？千原子上高熵二维材料MXene的多重超均匀性研究

> **日期**: 2025/01/10
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/e9TUDwrUVOAp-tL2MY8llw
> **提取日期**: 2026-04-13

---

近日，来自北京科学智能研究院（AI for Science Institute, Beijing）和北京大学的博士生刘裕和陈默涵研究员采用国产开源密度泛函理论软件ABACUS（原子算筹） [1,2]深入研究了多重超均匀性长程有序对高熵二维材料MXene电子性质的影响，其中采用密度泛函理论做结构优化的二维材料包含1500个以上的原子，说明ABACUS适合处理大的材料体系，相关研究成果以“Multihyperuniformity in high-entropy MXenes”为题发表在Appl. Phys. Lett. 126, 013101 (2025)，并被编辑选为Editor’s pick(https://doi.org/10.1063/5.0246719).
研究背景
MXene是一类新型的二维过渡金属碳（或氮）化物 [3]。由于独特的二维结构，MXene表现出优异的电导率，高电容，优良的机械性能和亲水性。得益于其出色的性能，MXene在电池，电磁干扰屏蔽，电催化，超级电容器等许多应用领域得到了广泛研究。2021年，高熵策略被扩展到MXene的设计中，进一步增强了MXene结构的可调性 [4]。高熵MXene由于其巨大的构型空间，在储能等领域都具有巨大潜力。
由于制备困难，目前仅有少数高熵MXene成功合成。考虑到将高熵概念与MXene结合的策略相对较新，高熵MXene的多种过渡金属原子排布方式仍然未知。目前，高熵MXene的理论计算主要采用的是随机混合方法和特殊准随机结构（special quasirandom structure，简称 SQS）模型。这些模型本质上假设MXene结构中的不同类型原子在晶格位点上随机分布。然而，最近的实验研究显示，MXene 中同种过渡金属原子原子的聚集被抑制。原子倾向于特定的邻近环境，而随机混合方法和SQS模型无法准确捕捉这些特征。
超均匀性 [5]是一种特殊的长程有序性，其特征为在无限波长（或零波数）极限下的静态结构因子消失，即：
其中k是波数。多重超均匀性存在于多组分系统，其中每个组分都是超均匀的，因此整个系统总体上也是超均匀的。迄今为止，已经报道了两个多重超均匀系统的例子，包括鸟类视网膜中光感受器锥体的分布和高熵合金。此类系统中多重超均匀性的出现通常与同种粒子之间的某些有效的相互排斥效应有关。由于高熵合金和高熵MXene的相似性，自然会问：这种情况下的高熵MXene也可以是多重超均匀的吗？为了回答这个问题，研究人员对高熵MXene的多重超均匀性进行了全面研究。
研究结果
研究人员首先采用Jiao等人提出的图像处理方法 [6]对TiVCrMoC3高熵MXene实验样品的SEM图像 [7]进行分析以检测系统的多重超均匀性。如图1(a)所示，我们识别出不同类型的过渡金属原子，并提取它们的中心位置，转换为点构型。图1(b)显示了所有不同类型过渡金属原子的静态结构因子  ，表明在  → 0时表现出弱幂律行为  α，其中不同过渡金属原子种类的超均匀指数  ∈(0, 0.08)，这表明高熵MXene至少是等效超均匀的。研究人员注意到SEM图像可能包含样品的弯曲部分，降低了基于图像分析得到的超均匀性的程度，原始样品可能具有更高程度的超均匀性。
图1 根据TiVMoCrC3高熵MXene实验样品的SEM图像 [7]分析得到的（a）每种过渡金属原子的分布和（b）静态结构因子S(k)。波数k的单位为0.1 nm-1。
如图2(a)所示，研究人员构建了一个没有末端基团的三层高熵MXene结构(TiVZrMo)2C的多重超均匀模型和随机结构作为模拟系统研究高熵MXene的多重超均匀性。如图2(b)所示，多重超均匀模型明显表现出比原始实验样品更高程度的超均匀性。SEM 图像的有限分辨率，原始实验样品的曲率以及缺陷可能会导致这种差异的出现。相比之下，随机结构显示出几乎恒定的静态结构因子，这与原始实验图像分析得到的静态结构因子显著不同。因此，原始实验样品与多重超均匀模型的静态结构因子特征更加接近，这表明原始实验样品具有多重超均匀性是个合理的推断结果。
图2 （a）(TiVZrMo)2C高熵MXene的多重超均匀模型（左）和随机混合结构（右）的俯视图（上图）和侧视图（下图），总共包含 1536 个原子。（b）多重超均匀模型和随机混合结构的静态结构因子S(k)。波数k的单位为0.1 nm-1。
为了进一步分析多重超均匀高熵MXene的能量稳定性，研究人员采用ABACUS计算了多重超均匀结构和随机混合结构体系的总能量。如图3所示，多重超均匀结构的每原子能量  比随机混合结构低8.1 meV，表明多重超均匀结构相较于随机混合结构具有较高的能量稳定性。此外，计算结果表明多重超均匀结构相比随机结构表现出较小的Vegard定律偏差。研究人员发现多重超均匀结构的畸变参数Δℎ（0.613 Å）远小于随机结构（1.286 Å）。多重超均匀结构表现出明显较小的晶格畸变，因此相比随机混合结构具有更稳定的能量状态，而这可归因于密度波动得到了抑制。
图3 采用ABACUS经过结构优化得到的(TiVZrMo)2C高熵MXene的多重超均匀和随机结构的每原子能量  、宽度  和畸变参数Δℎ。宽度  表示两层过渡金属层中心之间的距离。畸变参数Δℎ定义为过渡金属层的平均宽度。
研究人员还研究了多重超均匀长程有序对(TiVZrMo)2C高熵MXene电子结构的影响。先前的研究表明，机械应变会影响石墨烯的电子性质，导致带隙的开启和关闭，这与在高熵MXene中的发现相似。根据图4中的PDOS所示，费米能级附近的DOS主要来自过渡金属原子的  轨道，这表明电导率主要来自外层的d电子的贡献。此外，过渡金属原子的  轨道和碳原子的p轨道在费米能级下方-6到-3 eV之间重叠，表明它们之间存在强烈的杂化。
图4 (TiVZrMo)2C高熵MXene的多重超均匀和随机结构的态密度（顶部）和投影态密度（底部）。费米能级被移至0 eV。
最后，研究人员使用Bader电荷分析法研究了(TiVZrMo)2C高熵MXene的多重超均匀和随机结构中多种原子种类的电荷转移。如图5所示，碳原子获得价电子，而过渡金属原子主要失去d电子，这些电子与C原子的p电子键合，从而导致它们之间的强杂化，与在态密度的分析结果一致。
图5 (TiVZrMo)2C高熵MXene的多重超均匀和随机结构的Bader电荷分析。Δ  表示价电子数变化的平均值，σ表示相同元素的不同原子的价电子数的标准偏差。
研究人员发现多重超均匀长程有序对(TiVZrMo)2C高熵MXene的电荷转移有显著影响。以Zr为例，多重超均匀结构中的Δ  (1.145)大于随机结构中的Δ  (1.100)。随机结构中Zr的局部聚集导致了由Zr和C原子组成的局部原子环境。然而，在多重超均匀结构中，多重超均匀长程有序抑制了同种原子的局部聚集，导致Zr的相邻位置存在其他过渡金属原子。因此，具有最低电负性的Zr原子倾向于失去额外的价电子，这些电子随后转移给其他类型的相邻过渡金属原子。类似地，其他过渡金属的电荷转移也可以以同样的方式理解。此外，研究人员用相同元素的不同原子的价电子数的标准偏差σ度量价态波动。值得注意的是，随机结构中的σ大于多重超均匀结构中的σ。多重超均匀结构中抑制的价态波动可以再次归因于多重超均匀长程有序，因为同种原子的局部聚集被抑制导致了更稳定的局部原子环境。
结论
本工作提出了高熵MXene的多重超均匀模型，并以(TiVZrMo)2C高熵MXene为例进行了深入的第一性原理大体系计算研究。由于隐藏的长程有序性，多重超均匀模型相比于现有的随机模型，具有更低的能量和更小的Vegard定律偏差。实验样品的SEM图像分析显示过渡金属原子趋向于超均匀分布，这与理论建模结果一致。此外，多重超均匀结构表现出明显较小的晶格畸变，这对高熵MXene的电子性质（如态密度和电荷分布）有重要影响。以上工作得到了自然科学基金委多个项目的支助。
References[1]M. Chen, G.-C. Guo, and L. He, Systematically improvable optimized atomic basis sets for ab initio calculations, J. Phys.: Condens. Matter 22, 445501 (2010).[2]P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, and L. He, Large-scale ab initio simulations based on systematically improvable atomic basis, Computational Materials Science 112, 503 (2016).[3]M. Naguib, M. Kurtoglu, V. Presser, J. Lu, J. Niu, M. Heon, L. Hultman, Y. Gogotsi, and M. W. Barsoum, Two-Dimensional Nanocrystals Produced by Exfoliation of Ti3AlC2, Advanced Materials 23, 4248 (2011).[4]S. K. Nemani, B. Zhang, B. C. Wyatt, Z. D. Hood, S. Manna, R. Khaledialidusti, W. Hong, M. G. Sternberg, S. K. R. S. Sankaranarayanan, and B. Anasori, High-Entropy 2D Carbide MXenes: TiVNbMoC3 and TiVCrMoC3, ACS Nano 15, 12815 (2021).[5]S. Torquato and F. H. Stillinger, Local density fluctuations, hyperuniformity, and order metrics, Phys. Rev. E 68, 041113 (2003).[6]Y. Jiao, H. Berman, T.-R. Kiehl, and S. Torquato, Spatial Organization and Correlations of Cell Nuclei in Brain Tumors, PLOS ONE 6, e27323 (2011).[7]X. He, Y. Qian, C. Wu, J. Feng, X. Sun, Q. Zheng, X. Li, and J. Shen, Entropy-Mediated High-Entropy MXenes Nanotherapeutics: NIR-II-Enhanced Intrinsic Oxidase Mimic Activity to Combat Methicillin-Resistant Staphylococcus Aureus Infection, Advanced Materials 35, 2211432 (2023).

---

*Source: https://mp.weixin.qq.com/s/e9TUDwrUVOAp-tL2MY8llw*
