# ABACUS 新进展：能带反折叠（band unfolding）方法及相关应用

> **日期**: 2022/04/08
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/cPf6nxXihtprnISUXBmbYw
> **提取日期**: 2026-04-13

---

作者 | 戴祖建，金敢，何力新单位 | 中国科学技术大学中科院量子信息重点实验室
近日，来自中国科学技术大学的在读博士研究生戴祖建、金敢和导师何力新教授等人发展了基于数值原子轨道基组的能带反折叠[3,4,5] 算法，并实现了与国产开源密度泛函理论软件ABACUS [1,2]的接口。作者应用相关程序开展了拓扑材料表面态能带性质的研究。该项题为 “First-principles calculations of the surface states of doped and alloyed topological materials via band unfolding method”的研究成果发表于近期的Computational Materials Science 213 (2022) 111656。文章链接: https://doi.org/10.1016/j.commatsci.2022.111656
能带反折叠方法介绍
超胞方法是研究缺陷、掺杂及合金体系时常用的方法。但在使用超胞时，能带会被折叠到超胞很小的布里渊区中，使能带结构变得异常复杂，无法与实验上的Angle resolved photoemission spectroscopy (ARPES) 直接对比。掺杂和合金系统破坏了原胞的平移对称性，使得不同k点的能带产生了耦合。但在很多情况下，这些缺陷只是对晶体结构的一种微扰，并不会完全破坏能带结构。我们可以把超胞计算的波函数投影到原胞的相关k点上，得到能带的谱函数。这种方法被称为能带反折叠（band unfolding）方法。利用能带反折叠获得的谱函数可以直接和ARPES结果对比，因此在研究各种掺杂、合金以及表面等相关性质时发挥了重要作用。超胞与原胞的实空间与倒空间对应关系如图1所示。
图1. (a) 实空间超胞（LC）和投影原胞（PC）之间关系。(b) 超胞和投影原胞对应的布里渊区以及k点的对应关系，其中原胞中的k1-k4点折叠到了超胞中的K点。
能带反折叠方法在ABACUS中实现 
目前实现能带反折叠的算法有几种。基于平面波基组的能带反折叠方法，实现简单，但是对于较大的超胞计算复杂度高；基于Wannier函数的能带反折叠算法，基组数目较少，但是对于大体系，Wannier函数构建难度大，并且需要建立超胞与原胞Wannier函数之间的的一一对应关系，较为繁琐。之前基于原子轨道基组实现能带反折叠的方法与Wannier基组类似，需要假设原胞的结构，不适用于超胞结构与原胞差别较大的系统。
在本工作中，我们发展了基于数值原子基组的能带反折叠算法。与之前的算法不同，本方法原胞投影子空间使用的是平面波基组，而非原子基组。因此，不需要假设原胞的结构和原子类型，适用性更强，物理图像更清晰。
本方法主要实现公式如下。原胞中  点的能带权重函数为：
其中，
上式中，ϕμ 是原子轨道的形状因子，只与系统中元素的种类有关，计算量很少；为系统的结构因子，其中  是平面波的波矢，其数量由原胞（而非超胞）的大小和所取截断能量决定; 是超胞Bloch波函数在原子轨道基组下的展开系数。一般计算谱函数所需的平面波基组数可以远远小于自洽计算时的平面波数量。上述算法可以高效地应用于较大超胞的能带反折叠计算。 能带反折叠方法在拓扑材料表面态计算中的应用

图2.（a）完美的  表面态能带。（b）非磁性Ti掺杂  表面态反折叠能带。（c）磁性Fe掺杂  表面态反折叠能带。其中SSB，BCB，BVB分别代表表面态能带，体态导带能带以及体态价带能带。
我们利用ABACUS软件和能带反折叠方法研究了非磁性Ti掺杂以及磁性Fe掺杂的强拓扑绝缘体材料  以及拓扑晶格绝缘体材料Pb1-xSnxTe的表面态能带。之前对于这些掺杂和合金拓扑材料的表面态的能带反折叠计算较为困难，一般只能利用kp方法或虚晶近似来计算。为了计算掺杂的  材料的表面态，构建了2×2×9的超胞并且在z轴方向加了15埃的真空层。我们用 7个Ti(Fe) 原子随机替代了Bi 原子。图2展示了反折叠的表面态能带。对于掺杂体系，能带为8个随机掺杂构型平均的结果。如图2（a）所示，完美的  构型表面态有两条无能隙的表面态。如图2（b）所示，非磁性T1掺杂不破坏拓扑绝缘体的时间反演对称性，表面态没有打开带隙。但是磁性的Fe掺杂会破坏时间反演对称性，导致无能隙的表面态打开一个带隙，结果如图2（c）所示。对于拓扑晶格绝缘体Pb1-xSnxTe，合金Sn以及Pb的比例影响自旋轨道偶合强弱，从而会出现拓扑平庸到拓扑非平庸的转变。与上述方法类似，我们计算了拓扑转变点附近的表面态性质。当𝑥 = 0.2时，没有出现能带反转，材料为平庸的绝缘体，表面态是有能隙的，如图3（a）所示；当𝑥 = 0.4时，体带能带出现能带反转，材料为拓扑晶格绝缘体，出现一个无能隙的表面态，如图3（b）所示。 

图3.Pb1-xSnxTe（a）𝑥 = 0.2时的反折叠能带;（b）𝑥 = 0.4时反折叠能带.（c）SnTe原胞的布里渊区。参考文献[1] M. Chen, G. C. Guo, and L. He, Systematically Improvable Optimized Atomic Basis Sets for Ab Initio Calculations, J. Phys. Condens. Matter 22, 445501 (2010).
[2] P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, and L. He, Large-Scale Ab Initio Simulations Based on Systematically Improvable Atomic Basis, Comput. Mater. Sci. 112, 503 (2016).[3] W. Ku, T. Berlijn, C.-C. Lee, Unfolding first-principles band structures, Phys. Rev. Lett. 104 (2010) .[4] V. Popescu, A. Zunger, Extracting 𝑒 versus 𝑘⃗ effective band structure from supercell calculations on alloys and impurities, Phys. Rev. B 85 (2012).[5] C.-C. Lee, Y. Yamada-Takamura, T. Ozaki, Unfolding method for first-principles LCAO electronic structure calculations, J. Phys.: Condens. Matter 25 (2013).上下滑动查看更多
- End -（如需转载图文请与公众号后台联系）-------------------------------近期热点关注重磅重启，精彩不断！首届科学智能峰会邀您8月相聚一封来自DP核心开发者的邀请函 | 来线下玩转DP！DeepModeling Hackathon 2.0 初赛赛程公布｜名师，讲座，丰厚奖金等你来

---

*Source: https://mp.weixin.qq.com/s/cPf6nxXihtprnISUXBmbYw*
