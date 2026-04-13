# ABACUS 还能干这个？探索准一维材料碳纳米管中的无序超均匀性

> **日期**: 2022/09/20
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/VTf67VFAW0pVBMMnAKjBUg
> **提取日期**: 2026-04-13

---

近日，来自加州大学圣芭芭拉分校陈杜宇博士，北京大学物理学院的博士生刘裕，和美国亚利桑那州立大学Yang Jiao教授和Houlong Zhuang教授课题组合作，采用国产开源密度泛函理论软件原子算筹（ABACUS） [1,2]探索了准一维材料碳纳米管中的无序超均匀性 [3]，相关研究成果以“Disordered hyperuniform quasi-one-dimensional materials”为题发表在Physical Review B上 [4]。
研究背景无序超均匀态（disordered hyperuniformity, DHU）是一种介于完美晶体与液体之间的新物态。DHU系统类似于液体或玻璃，在统计上是各向同性的、没有布拉格峰且完全抑制了大尺度密度波动。因此，DHU材料具有类似于晶体的隐藏长程有序性。在无限波长（或零波数）极限条件下，DHU系统的静态结构因子会趋于零。 
在之前的工作中，研究人员通过随机引入Stone-Wales（SW）局域拓扑缺陷的方式，促使二氧化硅晶体转变为DHU态，这是人们首次在二维材料中发现DHU态 [5]。采用同样的方式，研究人员也在二维材料石墨烯上发现了DHU态，并确定了SW缺陷的随机引入对产生DHU态的重要性 [6]。研究人员还在二维五边材料PtP2中发现了DHU态的存在 [7]。这些材料的DHU态通常比其他无序态更加稳定。此外，由于其机制不同于晶体，DHU态会导致材料具有独特的电子和热传输性质。 
碳纳米管（carbon nanotube, CNT）是一类准一维（one-dimensional, 1D）材料，具有优良的物理、化学和机械性质，是各种应用的热门候选材料。然而，CNT的工业生产（例如，通过催化化学分解）仍未完善，在CNT生长过程中可能会形成各种缺陷。因此，了解缺陷如何影响CNT的物理性质和性能至关重要。如图1所示，由于纳米管可以通过轧制相应的二维材料片来构建，为了探究这些含有SW拓扑缺陷的准1D材料是否也是超均匀的，研究人员将超均匀性的概念推广到准一维材料。
图 1 (a) 含有缺陷的（3,0）锯齿型CNT；(b) 含有缺陷的（3,3）扶手椅型CNT，通过沿着不同的滚动方向滚动具有随机分布的Stone Wales缺陷的二维石墨烯片而形成。
研究结果首先，研究人员将DHU的概念拓展到准一维材料中：由于超均匀性是一种大尺度的结构特征，仅考虑沿传播方向的密度波动，因此研究人员观察CNT沿传播方向的1D投影。在研究高维结构的低维投影的密度波动时，高维结构中的多个点会映射到低维投影中的同一点，如此即可在一维空间内定义DHU。
如图2所示，为了锯齿型和扶手椅型单壁纳米管（single-walled nanotube, SWNT）的密度波动，研究人员计算了4种不同SWNT的局部数方差σ 和结构因子S(k)。结果发现，随着SW缺陷的随机引入，SWNT的结构逐渐转变为非晶体：在缺陷浓度较低时，σ 表现出周期性，表明系统仍然保有一定的有序性；在缺陷浓度较高时，σ 表现出阻尼性，表明系统完全转变为非晶态。这些SWNT的σ 在某个特定常数附近波动，可以将这些SWNT归为具有第一类超均匀性质。同理，由不同SWNT组成的多壁纳米管（multi-walled nanotube, MWNT）也表现出超均匀性。
图 2 不同SW缺陷浓度下锯齿形和扶手椅型SWNT的局部数方差σ （顶部）和结构因子  （底部）。第1列：（3,0）锯齿型；第2列：（5,0）锯齿型；第3列：（3,3）扶手椅型；（d） 第4列：（5,5）扶手椅型。结果均为10种构型的平均值。
研究人员以（10，0）锯齿型SWNT为例，演示了不同浓度的SW缺陷对非晶SWNT稳定性和电子结构性质的影响。ABACUS [1,2]采用了空间上可以严格截断的数值原子轨道，利用其局域性来构造体系的哈密顿矩阵再加上并行化处理，使得ABACUS有能力进行几千原子的大体系高效模拟。研究人员利用ABACUS进行了DFT计算，使用SG15模守恒赝势和PBE泛函，并且采用了ABACUS兼具效率和精度的Double Zeta plus Polarization (DZP) 级别的数值原子轨道基组：C的轨道截断半径是8玻尔，平面波截断能为60 Ry；计算采用了共轭梯度算法做原子结构弛豫，力的收敛标准是0.04 eV/Angstrom。计算还采用了Gamma only算法（数值原子基组下针对Gamma点采样的加速算法）。
如图3(a)所示，随着p的增大，三种缺陷模型的  随之近似线性增长。此外，DHU系统拥有最低的  ，并且在三个缺陷模型中具有最小的斜率。这一结果表明，与具有周期性分布SW缺陷的两个缺陷模型相比，DHU状态在能量上更稳定。
图 3 (10, 0)锯齿型SWNT以及另外两种缺陷模型 (a) 在不同缺陷浓度p下相对于SWNT晶体的单原子能量差  ；(b) 在缺陷浓度p = 0.0333时  随系统大小的变化。
研究人员进一步研究了DHU纳米管的电子结构，以揭示增加SW缺陷浓度对材料性质的影响。图4显示了在不同缺陷浓度p下计算的（10，0）锯齿型SWNT的态密度。（10, 0）SWNT晶体是具有一定带隙的半导体，然而随着缺陷浓度的增大，（10, 0）SWNT的带隙会逐渐闭合。具体地，带隙在p＝0.0167处闭合，表明在该缺陷浓度附近存在半导体到金属的相变。此外，随着p的增加，态密度变得越来越扩展，进而表现出金属性。尽管与实际值相比，PBE泛函会低估带隙的准确值，但DHU纳米管中态密度的定性行为表明，半导体到金属的相变是存在的。
图 4 (10, 0)锯齿型SWNT在不同缺陷浓度下的态密度：(a) 0.00，(b) 0.01，(c) 0.0167，(d) 0.02，(e) 0.03，(f) 0.04，(g) 0.05，(h) 0.06。
在这项工作中，研究人员推广了超均匀性的概念，从而可以在结构上表征准一维材料。研究人员证明无论纳米管的直径、轧制轴、轧制板的数量和缺陷浓度如何，所有含SW缺陷的非晶纳米管都是超均匀的。通过使用ABACUS进行DFT计算模拟表明，与具有周期性分布的SW缺陷的CNT相比，具有随机分布的SW缺陷的非晶CNT在能量上更稳定。当SW缺陷被随机引入CNT时，半导体的带隙会逐渐闭合。通过该项工作，研究人员预测了由无序超均匀特性所引起的非晶纳米管的结构和物理性质，加深了人们对准一维材料的了解。
参考文献[1]M. Chen, G.-C. Guo, and L. He, Systematically Improvable Optimized Atomic Basis Sets for Ab Initio Calculations, J. Phys. Condens. Matter 22, 445501 (2010).[2]P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, and L. He, Large-Scale Ab Initio Simulations Based on Systematically Improvable Atomic Basis, Comput. Mater. Sci. 112, 503 (2016).[3]S. Torquato and F. H. Stillinger, Local Density Fluctuations, Hyperuniformity, and Order Metrics, Phys. Rev. E - Stat. Physics, Plasmas, Fluids, Relat. Interdiscip. Top. 68, 1 (2003).[4]D. Chen, Y. Liu, Y. Zheng, H. Zhuang, M. Chen, and Y. Jiao, Disordered Hyperuniform Quasi-One-Dimensional Materials, Phys. Rev. B 106, 235427 (2022).[5]Y. Zheng, L. Liu, H. Nan, Z.-X. Shen, G. Zhang, D. Chen, L. He, W. Xu, M. Chen, Y. Jiao, and H. Zhuang, Disordered Hyperuniformity in Two-Dimensional Amorphous Silica, Sci. Adv. 6, eaba0826 (2020).[6]D. Chen, Y. Zheng, L. Liu, G. Zhang, M. Chen, Y. Jiao, and H. Zhuang, Stone–Wales Defects Preserve Hyperuniformity in Amorphous Two-Dimensional Networks, Proc. Natl. Acad. Sci. U. S. A. 118, 1 (2021).[7]Y. Zheng, D. Chen, L. Liu, Y. Liu, M. Chen, H. Zhuang, and Y. Jiao, Topological Transformations in Hyperuniform Pentagonal Two-Dimensional Materials Induced by Stone-Wales Defects, Phys. Rev. B 103, 1 (2021).上下滑动查看更多
推荐阅读

---

*Source: https://mp.weixin.qq.com/s/VTf67VFAW0pVBMMnAKjBUg*
