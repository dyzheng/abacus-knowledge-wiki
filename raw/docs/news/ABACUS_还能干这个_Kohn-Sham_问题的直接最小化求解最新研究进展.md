# ABACUS 还能干这个？Kohn-Sham 问题的直接最小化求解最新研究进展

> **日期**: 2025/04/08
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/x_kVetHrxIzEwq18ujh61w
> **提取日期**: 2026-04-13

---

近日，南京理工大学物理学院罗凯副教授与中国科学院物理研究所任新国特聘研究员合作，基于复Stiefel流形的直接最小化方法，在ABACUS中实现了Kohn-Sham问题求解。相关研究成果以“Direct minimization on the complex Stiefel manifold in Kohn-Sham density functional theory for finite and extended systems”为题，发表在《Computer Physics Communications》期刊上（https://doi.org/10.1016/j.cpc.2025.109596)。 
研究背景
密度泛函理论（DFT）是模拟物理系统（包括原子、分子、团簇、固体等）的常用方法，因其在精度和计算效率之间的良好平衡而受到广泛关注。Kohn-Sham（KS）理论通过求解单体薛定谔方程来处理非相互作用动能，并引入有效的势能来包含交换关联效应。对于一些具有强电子相关性的系统，Kohn-Sham密度泛函理论（KS-DFT）可能无法提供准确的描述。为了克服这些困难，约化密度矩阵泛函理论（reduced density matrix functional theory, RDMFT）被提出作为一种超越KS-DFT的理论框架[1]。在RDMFT中，电子结构总能量表达为一阶约化密度矩阵 γ 的泛函 E[γ] , 由 γ 的谱表示可将的泛函依赖转化为对自然轨道 φi 和自然占据数 ηi
 的依赖。对于诸如RDMFT这类Aufbau原则不再适用的理论，用于DFT或Hartree-Fock方法中对角化的求解方案，往往遇到挑战。因此，采用直接最小化的求解方案就显得非常必要。由于自然轨道的正交性要求，这类问题称为约束优化问题。近年来，黎曼流形优化方法在电子结构理论中取得了显著进展，它将非凸优化问题转化为具有几何约束的凸优化问题[2,3]。作为实现RDMFT计算的第一步，我们在KS问题上进行了先期探索，取得了预期的结果。
研究结果
本研究提出了一种在复Stiefel流形上进行直接最小化的方法，通过利用流形乘积的方式来处理周期性体系中的多k点情况。该方法适用不同基组，可以考虑分数占据处理简并，统一处理有限体系和扩展体系，并且是完全代数化的。针对目标泛函 f(X) ，我们通过线搜索的方式来演化流形上的点 X 直至达到收敛条件（这里 X 对应于Kohn-Sham轨道的展开系数）。由于Stiefel流形描述了正交几何约束，欧式空间的梯度需要相应修正为黎曼梯度。利用ABACUS模块化的设计，在开发组的鼎力支持下，我们在原子数值轨道基组下快速实现了该方案。本实现中包含了共轭梯度法(Conjugate gradient，CG)和拟牛顿BFGS法两种实现，其中CG的实现方案的流程图如图1所示。
图1. 黎曼流形上的CG方案的流程图。
首先，我们对上述方法的有效性进行了测试。我们以两个典型的正交性约束优化问题为例， 求解 
The orthogonal Procrustes problem  ，
The eigenvalue problem  。
它们的梯度可以解析获得。我们对于最简单的多k点情况（两个k点）进行了验证，通过数值实验发现，流形优化的方式得到了预期的解。
接着，我们对分子体系和固体体系进行计算。我们利用G2分子测试集，直接最小化方法的能量同对角化方法(SCF)取得一致。本研究中，我们把重点放在了CG法上。我们采用了包括Fletcher-Reeves, Polak-Ribière and Polyak, Dai-Yuan, Hestenes-Stiefel四种不同的计算CG法中 β 参数的方案，在分子集测试上我们发现Dai-Yuan方案较有优势。在实现中，实际上我们还包括了steepest descent方法，但其计算效率较低，并未提及。通过对比迭代次数和计算时间，我们发现BFGS方法相比于CG法具有明显优势，在基于梯度的算法中表现突出。
最后，我们对一些周期性体系（Cu, LiF, Mg, MgO, NaCl, and SiC)进行了测试。对于这些小体系，我们发现它们的计算时间随着k点数的增长非常迅速，传统的SCF方法在k点数量方面明显更加高效。
总结
本研究在复Stiefel流形上实现了Kohn-Sham密度泛函理论的直接最小化方法，为处理有限和扩展系统提供了一种统一的框架。通过引入CG和BFGS方法，展示了直接最小化方法在处理KS问题中的潜力，尤其是在处理有限系统时。然而，对于扩展系统，直接最小化方法的效率仍需进一步提高。该研究为处理具有正交性约束的其他电子结构问题（如约化密度矩阵泛函理论）奠定了坚实基础。
展望
未来的研究将集中在以下几个方面：
改进预处理技术：通过开发更有效的预处理方法，有望显著提高直接最小化方法在扩展系统中的效率(可见最近的德国小组在该方面的研究[4]）。
优化算法的进一步开发：除了CG和BFGS方法外，其他Riemannian优化方法（如信赖域方法）的实现可能会为KS问题提供更高效的解决方案。
非紧致基集的实现：对于非紧致基集（如平面波基组），直接最小化方法的效率和可扩展性仍需进一步研究，特别是在处理大规模系统时。
附录：主要参考文献
S. Sharma, J. K. Dewhurst, N. N. Lathiotakis, E. K. U. Gross, Reduced density matrix functional for many-electron systems, Phys. Rev. B 78 (2008) 201103.
A. Edelman, T. A. Arias, S. T. Smith, The geometry of algorithms with orthogonality constraints, SIAM Journal on Matrix Analysis and Applications 20 (2) (1998) 303–353.
X. Dai, S. de Gironcoli, B. Yang, A. Zhou, Mathematical analysis and numerical approximations of density functional theory models for metallic systems, Multiscale Modeling & Simulation 21 (3) (2023) 777–803.
D. Peterseim, J. Püschel, T. Stykel，Energy-adaptive Riemannian conjugate gradient method for density functional theory, arXiv:2503.16225 [math.NA]

---

*Source: https://mp.weixin.qq.com/s/x_kVetHrxIzEwq18ujh61w*
