# ABACUS 还能干这个？预测极端高温环境下多种材料的状态方程

> **日期**: 2025/08/01
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/dOSDZRKrK_PrfULoQqDR9w
> **提取日期**: 2026-04-13

---

近日，来自北京大学的陈涛博士等人，采用随机密度泛函理论（Stochastic Density Functional Theory，简称 SDFT）和混合随机 - 确定性密度泛函理论（Mixed Stochastic–deterministic DFT，简称 MDFT）方法，基于国产开源密度泛函理论软件原子算筹（Atomic-orbital Based Ab-initio Computation at USTC，简称 ABACUS），对极端温度和压力范围下的硼（B）、硅（Si）、铝（Al）体系进行了冲击雨贡纽曲线的第一性原理研究。研究人员系统探讨了高温下赝势截断半径对状态方程等计算结果的影响，定量的指出高温下需要更小的赝势截断半径；并通过与其他第一性原理方法（如扩展的第一性原理分子动力学和路径积分蒙特卡罗方法）的比较，验证了 SDFT、MDFT计算结果的精度。相关研究成果以"First-Principles Prediction of Shock Hugoniot Curves of Boron, Aluminum, and Silicon from Stochastic Density Functional Theory"为题，发表在Matter and Radiation at Extremes 10, 5（2025）上(https://doi.org/10.1063/5.0266082)理解温稠密物质的状态方程是行星天体物理、聚变以及高强度、高能激光脉冲实验等各领域的核心课题。然而，温稠密物质的极高温度和极高压强，使实验测量或计算模拟预测其性质均面临重大挑战。实验手段上，传统实验难以覆盖高温高压的超宽条件区间，即使采用冲击压缩实验手段，可测范围依然有限；计算模拟上，传统第一性原理计算方法因无需经验参数而具先天优势，但在超高温度下也出现种种问题。举例来说，Kohn-Sham 密度泛函理论（Kohn-Sham Density Functional Theory，简称KSDFT）计算时间预计按照比例增加（T为温度），高温下计算成本过高；无轨道密度泛函理论（Orbital-Free Density Functional Theory，简称OFDFT）方法虽然高效，但由于动能密度泛函准确性不足，对多壳层电离导致的压缩峰描述精度不足；路径积分蒙特卡洛（Path-Integral Monte Carlo，简称PIMC）只在高温表现效果较好，却难以在广泛的温度范围内提供一致的计算结果。在此背景下，随机密度泛函理论（SDFT）及混合随机 - 确定性泛函理论（MDFT）通过随机轨道与切比雪夫展开，将计算复杂度降至，为宽温区极端条件物性研究提供了新的计算方法，并且已经实现在ABACUS软件中。本项研究采用了ABACUS软件包中实现的平面波基组的 SDFT 方法来计算硼、硅和铝的雨贡纽曲线。在高温和高压下，内层电子被激发，须视为价电子，这就需要包含更多价电子的赝势，并减少截断半径。因此，研究人员研究了赝势截断半径对预测的状态方程（Equation of State, 简称 EOS）的影响。此外，研究人员不仅评估了 SDFT 结果的一致性，还通过将 SDFT 推导的 EOS 和雨贡纽关系与通过扩展的第一性原理分子动力学（Extended First-Principles Molecular Dynamics，简称 Ext-FPMD）、Kohn-Sham 分子动力学（Kohn-Sham Density Functional Theory Molecular Dynamics, 简称KSMD）结合路径积分蒙特卡洛（PIMC+KSMD） 计算的结果进行比较，验证了 SDFT 在预测冲击雨贡纽曲线方面的准确性和可靠性。下面我们以硼为例子展示计算结果，更多结果可以参考原文。
图1 通过不同方法计算得到的 B 的雨贡纽曲线，包括 SESAME、KSMD+PIMC、ext-FPMD和 SDFT。在 SDFT 计算中选择了三种不同的赝势截断半径，分别为 0.6、0.7和 0.8（单位为 Bohr）。压缩比表示为 η = ρ/ρ_0，其中 ρ是离子密度，ρ_0= 2.46 g/cm3 是初始结构的离子密度。在 KSMD+PIMC 数据中，一条水平虚线区分了两组结果：PIMC 结果绘制在该线上方，而 KSMD 结果展示在该线下方。图1显示了使用不同截断半径赝势的 SDFT 计算得到的硼（B）的雨贡纽曲线，这些曲线与 SESAME、KSMD+PIMC 方法和 ext-FPMD 方法得到的结果进行了比较。首先，SESAME预测的雨贡纽与第一性原理计算得出的结果存在显著差异。详细地说，当压缩比小于 4 时，从 SESAME 获得的压力始终较低，最大压缩比大约小 5%。这是因为SESAME 模型不包括电子的壳层效应。其次，与使用 0.6 和 0.8 Bohr 的赝势截断半径得到的计算结果相比，我们观察到0.7 Bohr 结果已经较为收敛。通过 SDFT 生成的雨贡纽曲线与 ext-FPMD 模拟得到的结果表现出较好的一致性。此外，SDFT 和 ext-FPMD 方法得到的最大压缩比略低于（∼1%）KSMD+PIMC 方法的结果。本项研究工作表明，通过适当选择赝势，ABACUS里面基于平面波基组实现的SDFT和MDFT方法可以有效地模拟和预测极端高温高压环境下的材料性质，该研究帮助科研人员进一步深化了对高温高压材料性质的理解。该研究得到中国国家重点研发计划（2025YFB3003603）和国家自然科学基金委项目（12135002 ，12105209）的资助。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/dOSDZRKrK_PrfULoQqDR9w*
