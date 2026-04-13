# ABACUS+DeepPKS 保障级实战教程｜以钙钛矿体系为例

> **日期**: 2024/09/29
> **作者**: NBHub
> **来源**: https://mp.weixin.qq.com/s/hdRI7ka0eQNnUxTVHhVllQ
> **提取日期**: 2026-04-13

---

基于Kohn−Sham密度泛函理论（Kohn-Sham Density Functional Theory, KS-DFT）的第一性原理计算是近几十年来原子分子尺度应用最为广泛的量子力学计算方法之一。KS-DFT计算的精度由总能中的未知项，即交换-关联泛函的精度所决定。在诸如LDA、GGA、meta-GGA、杂化泛函[1-2]等多阶交换关联泛函近似中，精度和效率总是难以兼得。目前最常用的泛函如GGA近似下的PBE泛函虽然在计算效率方面表现优异，但在描述一些特定体系时，精度常常不足；而杂化泛函如HSE06则提供了较高的精度，但计算效率较低，这使得在处理大型体系时变得不切实际。
人工智能的飞速发展给了我们表示和逼近高维复杂函数的新的可能性，通过引入深度学习模型，优化低精度与高精度泛函之间的差距，有希望在高效性与精度之间取得良好的平衡。DeePKS方法即是基于这样的图景诞生的一种深度学习泛函修正方法[3-5]。DeePKS并不试图重新构造exchange-correlation泛函，而是通过机器学习方法优化低精度泛函。具体而言，DeePKS利用神经网络的修正项来学习基准泛函（如PBE）与目标泛函（如HSE06）之间的能量、力、应力以及能带等标签的差异。这种方法有效地将低精度和高精度的计算结合在一起，利用机器学习技术对低精度泛函的输出进行修正，从而在计算效率与精度之间取得良好的平衡。值得一提的是，修正项的计算成本与低精度泛函相当，且远低于高精度泛函的计算成本，使得DeePKS在实际应用中展现出较大的优势。在DeePKS的模型训练中，模型参数的更新与第一性原理的自洽计算交替进行，这就需要DeePKS与密度泛函软件有非常好的适配。目前国产开源密度泛函软件包ABACUS[6]已经良好支持了DeePKS计算，其计算流程如下图所示：
ABACUS中DeePKS的计算流程 [7]Notebook介绍本期Notebook将从DeePKS的应用视角出发，以钙钛矿体系为案例[2]，系统呈现DeePKS模型训练和部署的完整流程，包括算例标签数据准备、模型训练和结果分析。同时，按照由易到难的顺序，这一系列教程从单一元素体系（所有算例包含相同的元素）的能量标签训练出发，逐步扩展到单一元素体系的能量、力、应力和能带等多标签训练，最后过渡到真实的研究体系（包含复杂的元素组成）的能量、力、应力和能带等多标签训练，循序渐进地为读者提供DeePKS上手指导。
通过本教程，读者将获得关于DeePKS方法的深入理解，并掌握如何将其应用于实际的DeePKS模型训练和部署中，为未来的研究提供有力支持。在高性能计算和机器学习的快速发展背景下，DeePKS为实现低成本和高精度DFT计算提供了新的视角，促进了新材料的理论设计与优化，具有重要的应用潜力和研究价值。
合集链接https://dwz.cn/wsZgQFui致谢严   壮 北京科学智能研究院实习生/国家纳米科学中心博士生周巍青 北京科学智能研究院研究员
作者感谢在Notebooks制作过程中来自欧琪和李文菲两位老师以及北大博士生梁馨元同学的帮助参考文献1.Kohn W, Sham L J. Self-consistent equations including exchange and correlation effects[J]. Physical review, 1965, 140(4A): A1133.2.Perdew J P, Burke K, Ernzerhof M. Generalized gradient approximation made simple[J]. Physical review letters, 1996, 77(18): 3865.3.https://github.com/deepmodeling/deepks-kit/tree/develop4.Chen Y, Zhang L, Wang H, et al. DeePKS: A comprehensive data-driven approach toward chemically accurate density functional theory[J]. Journal of Chemical Theory and Computation, 2020, 17(1): 170-181.5.Ou Q, Tuo P, Li W, et al. DeePKS Model for Halide Perovskites with the Accuracy of a Hybrid Functional[J]. The Journal of Physical Chemistry C, 2023, 127(37): 18755-18764.6.https://github.com/deepmodeling/abacus-develop7.Li W, Ou Q, Chen Y, et al. DeePKS+ ABACUS as a Bridge between Expensive Quantum Mechanical Models and Machine Learning Potentials[J]. The Journal of Physical Chemistry A, 2022, 126(49): 9154-9164.
👇 关注公众号，和我们一起开源、共建、共享 Notebook。👇 点击阅读原文查看 Notebooks

---

*Source: https://mp.weixin.qq.com/s/hdRI7ka0eQNnUxTVHhVllQ*
