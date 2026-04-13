# ABACUS-pyatb Berry Curvature Dipole 计算

> **日期**: 2025/06/12
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/_56PIb94LVDXOxKvqSW-lg
> **提取日期**: 2026-04-13

---

引言
在非线性霍尔效应的研究中，薄膜技术的应用为探索材料的深层特性提供了新的视角。通过薄膜技术的应用，研究人员能够更精确地调控材料的电子结构，从而揭示非线性霍尔效应背后的物理机制。这一进展不仅推动了基础科学研究，也为未来新型电子器件的设计提供了理论支持。点击《ABACUS应用案例分享：薄膜技术显著增强TaAs中的非线性霍尔效应》可深入了解ABACUS在薄膜技术中的具体应用案例.01 介绍PYATB(Python ab initio tight binding simuation package),基于从头算紧束缚哈密顿量计算电子结构和相关性质的python包。
- github库地址：https://github.com/pyatb/pyatb；
- 安装及参数教程：https://pyatb.github.io/pyatb/；
本文主要使用BCD模块，主要内容包括：abacus自洽计算，pyatb BCD计算。（1）Berry Curvature Dipole简介：作为一个重要的物理效应，传统的霍尔效应自被发现以来就与时间反演破缺联系在一起。而近年来，在具有时间反演对称，但是空间反转对称破缺的体系中，也会存在一种非线性的霍尔效应。这种物理效应与能带几何、特别是Berry Curvature Dipole (BCD)紧密相关[1]。其中上式的最后一项代表Berry Curvature的一阶矩，故称之为Berry Curvature Dipole，BCD代表Berry Curvature在k空间中的“非平衡”分布，并不会因时间反演对称而相互抵消。BCD带来的非线性霍尔效应，不仅为我们带来了在具有时间反演对称性的体系中考察能带几何性质的新途径[2], 也为设计在千兆或太赫兹波段工作的新电子器件提供新思路[3]。（2）输入文件介绍：本文案例可以在（https://github.com/pyatb/pyatb/tree/main/examples/Te）
中文件主要有两个部分abacus文件夹代表自洽计算操作，pyatb文件夹代表紧束缚模型的BCD计算。02 自洽计算#进入abacus文件夹
cd your_pyatb_path/examples/Te/abacus/
cat INPUT
cat KPT
cat STRU
mpirun -n 16 abacus03 BCD计算首先，有几个操作需要手动完成：1.从自洽计算的输出文件中读取费米能级，赋值给pyatb文件夹中的Input文件中的参数fermi_energy；2.将自洽计算中得到的包含紧束缚哈密顿量信息的三个文件data-HR-sparse_SPIN0.csr, data-SR-sparse_ SPIN0.csr, data-rR-sparse.csr复制到pyatb文件夹中；3.设置适合你的能量区间omega，能量区间内的精度 domega，以及积分网格grid。一般来说，计算的omega区间都在费米能附近，domega的意思是能量能量区间被分为了omega/domega份，一般不用设的很低。积分网格往往需要设的比较密。                                                                     #进入abacus文件夹
cd your_pyatb_path/examples/Te/pyatb/
cat Input进入BCD输出文件夹，会给出从xx到zz的9个BCD分量。其中较大的是ZZ分量。完成！使用ABACUS进行自洽计算需引用文献[4][5]，使用PYATB进行后处理则需引用文献[6]。参考文献[1] I. Sodemann and L. Fu, Quantum nonlinear hall effect induced by berry curvature dipole in time-reversal invariant materials, Phys. Rev. Lett. 115, 216806[2] Y. Zhang, Y. Sun, B. Yan, Berry curvature dipole in weyl semimetal materials: an ab initio study, Phys. Rev. B 97 (4) (2018) 041101.[3] Y. Zhang, L. Fu, Terahertz detection based on nonlinear hall effect without magnetic field, PNAS 118 (21) (2021) e2100736118[4] M. Chen, G.-C. Guo, and L. He, Systematically improvable optimized atomic basis sets for ab initio calculations, J. Phys. Condens. Matter 22, 445501 (2010).[5] P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, and L. He, Large-scale ab initio simulations based on systematically improvable atomic basis, Comput. Mater. Sci. 112, 503 (2016).[6] G. Jin, H. Pang, Y. Ji, Z. Dai, and L. He, Pyatb: An efficient python package for electronic structure calculations using ab initio tight-binding model, Comput. Phys. Commun. 291, 108844 (2023).联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/_56PIb94LVDXOxKvqSW-lg*
