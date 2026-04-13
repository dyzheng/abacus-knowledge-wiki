# 高斯基组vs ABACUS 数值原子轨道：EOS 与热导率的密度泛函计算对比

> **日期**: 2024/09/29
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/0sou-pn_09P0qJ0bjdb44Q
> **提取日期**: 2026-04-13

---

密度泛函理论（Density Functional Theory, DFT）在以第一性原理进行材料的各种物理和化学性质计算和模拟中扮演着极其重要的角色。KS-DFT（Kohn-Sham DFT）计算的关键一步是选择合适的基组对KS轨道展开，将其转换为以基组数量为规模的线性代数问题，因此基组选择将极大影响计算的精度和效率。在常见的基组中，平面波（Planewave, PW）基组具有完备性高、无基组重叠误差（Basis Set Superposition Error, BSSE）、先天具有正交性和平移对称性等优点，且计算精度随平面波数量系统性增加，但是巨大的基组数量也限制了可计算体系的尺寸大小（一般小于1000个原子），且展开低维体系波函数的效率较低。和原子位置直接相关的原子基组对低维体系拥有更高的效率，且基组数量较少时可以获得一定精度保证，因此可以大幅提升计算的效率，显著增加可计算体系的大小。
在原子基组中，高斯基组（Gaussian-Type-Orbitals, GTOs）和数值基组/数值原子轨道（Numerical Atomic Orbitals, NAOs）较为常见，广泛地应用于分子、表面、晶体和缺陷等体系的计算。GTOs具有良好的解析形式，因此得到了多款软件支持，其中由苏黎世大学等机构开发的CP2K [4] 具有一定的代表性。ABACUS [1] 是一款同时支持PW和NAO的国产开源DFT计算软件包，经过DeepModeling开源社区开发者的持续贡献，ABACUS目前功能完善，高效、稳定、易用，已经在大量应用场景中落地。其所使用的数值原子轨道基于实空间截断的球面波叠加而成，其球面波紧缩系数的确定由陈默涵等人对溢出函数（相对于PW波函数）的定义转化为优化问题[2]，通过优化一系列同核二聚体、三聚体分子体系中溢出函数，得到ABACUS v1.0轨道。林霈泽等人在溢出函数中添加梯度项 [3]，构建了v2.0的轨道库。

除基组差异外，DFT软件间也存在是否使用赝势及赝势类型，以及算法实现技术路线上差异。对比测试可以帮助研究者快速提升第一性计算实践的认知，了解基组、赝势、及其他可变参数等自由度对计算效率和精度的影响，帮助研究者快速选择适合自己感兴趣体系的DFT软件。然而，赝势平面波软件之间可以通过设置相同的平面波，选择相同的赝势，获得非常相近的计算结果，但对于原子轨道而言，因为各基组实现及支持的技术路线存在较大差异，使得实现平行对比具有较大困难。
‍‍Notebook介绍
本期Notebook将从ABACUS的使用视角出发，结合CP2K以及全电子（Full-Potential Linearised Augmented Planewave, FP-LAPW）软件包ELK [5]，精心呈现了一个完整且详细的第一性原理计算、后处理及结果对比的工作流程。以Si体系的EOS和热导率计算为例，系统地展示了以NAOs、GTOs基组计算时对关键参数进行的收敛性测试，以及如何在多款不同软件中对齐参数和赝势的选择。为了给使用不同赝势计算的结果一个较为准确的标定，我们使用同样展示了如何用全电子软件包ELK进行结果标定。
这一系列的教程通过使用ABACUS的NAOs v2.0基组、CP2K的GTOs基组以及ELK FP-LAPW的结果进行系统的测试，帮助熟悉GTOs基组的用户快速建立起对ABACUS的NAOs基组计算结果的认知和信心。
Notebook合集链接https://dwz.cn/2dJnKNV1
致谢
严壮 北京科学智能研究院实习生/国家纳米科学中心博士生周巍青 北京科学智能研究院研究员黄一珂 北京科学智能研究院研究员郑大也 北京科学智能研究院研究员彭星亮 北京科学智能研究院研究员金祖鑫 北京科学智能研究院研究员
参考文献
1. https://github.com/deepmodeling/abacus-develop2. M. Chen, G.-C. Guo, and L. He, “Systematically improvable optimized atomic basis sets for ab initio calculations,” Journal of Physics: Condensed Matter 22, 445501 (2010).3. P. Lin, X. Ren, and L. He, “Strategy for constructing compact numerical atomic orbital basis sets by incorporating the gradients of reference wave-functions,” Physical Review B 103, 235131 (2021).4. https://www.cp2k.org/5. https://elk.sourceforge.io/

---

*Source: https://mp.weixin.qq.com/s/0sou-pn_09P0qJ0bjdb44Q*
