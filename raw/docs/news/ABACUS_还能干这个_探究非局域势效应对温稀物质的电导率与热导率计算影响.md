# ABACUS 还能干这个？探究非局域势效应对温稀物质的电导率与热导率计算影响

> **日期**: 2024/07/30
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/7prhTi75Vmv1EqYcXeBRcw
> **提取日期**: 2026-04-13

---

在高能量密度物理领域，对温稠密物质（Warm Dense Matter, WDM）的研究一直充满挑战。这类处在极端高温高压的物质状态在天体物理例如巨星内部过程中扮演着关键角色，准确预测电子输运系数对于理解WDM的性质至关重要。近日，来自北京大学的刘千锐博士等人，基于国产开源密度泛函理论软件原子算筹（ABACUS）[1,2]实现了计算电子电导率和热导率的Kubo-Greenwood公式以及模守恒赝势对应的非局域势修正；研究了非局域势效应对温稠密物质的电导率与热导率的影响，相关研究成果以"Effects of the nonlocal potential correction on electronic electric and thermal conductivities"为题发表在Physical Review B 110, 014207上[3]，并被选为编辑推荐文章（Editor's suggestion）。(https://journals.aps.org/prb/abstract/10.1103/PhysRevB.110.014207)
研究背景
温稠密物质因其独特的物理性质，在极端条件下表现出与常规物质不同的行为。电子的输运性质，尤其是电导率和热导率，是WDM研究的核心内容。然而，实验室条件下生成和分析WDM存在重大挑战，这使得计算模拟成为理解这一物质状态不可或缺的工具。由于WDM存在显著的量子效应，通常需要采用基于第一性原理的模拟方法，如Kohn-Sham 密度泛函理论（Kohn-Sham Density Functional Theory, KSDFT），无轨道密度泛函理论（Orbital-Free Density Functional Theory, OFDFT）等方法。为了计算温稠密物质的电导率和热导率的性质，常使用Kubo-Greenwood公式[4,5]。在过去的许多研究中，通常直接使用动量算符代替公式中的速度算符 ，然而在使用模守恒赝势时，会有额外的非局域势修正（𝕣），而该修正对于温稠密物质的电导率和热导率的影响未被充分研究过。

研究结果‍‍
‍‍‍‍研究人员通过ABACUS软件包，对液态铝以及密度为2.35与2.7，温度为0.2至10 eV的温稠密铝进行了详尽模拟。他们首先利用ABACUS的OFDFT第一性原理方法进行分子动力学模拟，然后从模拟生成的构型中选取一定数量进行KSDFT计算，并应用Kubo-Greenwood公式得到含频电导率和热导率的性质，其中频率趋于0的结果就是直流电导率与热导率。
首先，研究人员对温度为1000 K的液态铝进行模拟，结果如图1所示。他们发现，无论是电导率还是热导率，采用非局域势修正的结果会比没有考虑修正的结果偏低。例如图1(a)中，考虑修正的直流电导率结果为 S/m, 未考虑修正的为 S/m。作为对比，Abdellah等人, Rhim等人以及Brandt等人的实验结果分别为 ，与 S/m。这表明，考虑非局域势修正的结果与实验数据符合更好。同样，对于热导率的结果也是如此，进一步表明了非局域势修正的重要性。
图1 1000 K下的液态铝的（a）电导率与（b）热导率。"NC11"代表11个价电子的模守恒赝势计算结果，"corr."代表非局域势修正，"fitting"为拟合的结果。
在这项研究中，除了非局域势修正外，赝势中芯电子冻结近似的使用也可能会显著影响Al的计算电导率和热导率。研究人员分别使用两种不同赝势计算的不同温度温稠密铝的直流电导率和热导率，温度范围从0.086到10 eV。所使用的两种模守恒赝势分别被命名为NC3（3个价电子）和NC11（11个价电子）赝势。此外，研究人员也分别对比了考虑和不考虑非局域赝势修正的结果，如图2所示。
研究发现，当使用NC11赝势时，在约2 eV及更高温度范围内，非局部势修正的影响呈现出明显的减小趋势。这一现象可以通过速度算符在哈密顿量中的对易关系来解释，其中包括了电子的动能和非局部势能项。随着温度升高，电子的动能项增大，使得非局部势的修正效应变得越来越不显著。此外，该研究还比较了通过两种不同赝势（即NC3和NC11）得到的电导率和热导率的相对差异。在低于2 eV的低温下，这两种赝势产生相似的结果，但随着温度超过2 eV，它们之间的差异显著增大。这表明，在高温条件下，NC3赝势的芯电子冻结近似开始失效，而NC11赝势则能够更准确地描述铝的电子动力学行为。
图2 密度为2.35 g/cm，不同温度温稠密铝的（a）直流电导率及其（b）相对从差别，（c）热导率及其（d）相对差别。"NCx"代表x个价电子的模守恒赝势计算结果，"corr."代表非局域势修正。NCx diff.为相对于修正结果的误差，NC3&11为3价电子修正结果相对于11电子修正结果误差。
为了进一步阐述非局域势效应和芯电子冻结近似对电导率的影响，研究人员定义了电导率的能级分解，用于探究不同能级对电导率的贡献，结果如图3所示。
一方面，在低温下的 0.5 eV，电导率能级分解在费米面附近有峰值，表明只有费米面附近的电子对电导率有贡献。此外，使用 NC11 和 NC3 赝势计算的电导率能级分解相同，表明赝势中的 2s 和 2p 电子几乎不影响铝在 0.5 eV 下的电导率。同时，非局域势修正显著降低了电导率，凸显了考虑该修正的重要性。
另一方面，当温度分别升高到 5.0 eV 和 10.0 eV 时，在电导率能级分解峰值附近时，使用 NC3 和 NC11 赝势得到的电导率存在显著差异。尽管由 NC3 和 NC11 计算得到的DOS相似，但使用对应状态计算的速度矩阵值的变化（无论是否带有非局域势修正）导致了这些差异，这表明两个系统计算出的散射态本质上是不同的。因此，即使在5.0 eV下的铝的 2p 电子仍然未发生电离，或者在 10.0 eV 下只有很少电离，总的电导率也会显示出显著的差异。子图（d）进一步证实了 2s 和 2p 电子的贡献相对于散射态来说要小得多。这表明，在准确计算正确的散射态和预测电导率方面，包含 NCPP 中的 2s 和 2p 轨道电子非常关键。此外，随着电子的能级向更高能量的移动，非局部势效应的修正逐渐变得不那么重要，因为动能占据了主导地位。
图3 密度为2.35 g/cm，不同温度温稠密铝电导率能级分解。这里μ为化学势。"NCx"代表x个价电子的模守恒赝势计算结果，"corr."代表非局域势修正，"corr."代表非局域势修正。NCx diff.为相对于修正结果的误差
结论
这项研究强调了在使用赝势计算电子的电导率和热导率时，纳入非局域势校正的重要性。此外，选择合适的赝势对于准确确定输运系数同样关键，而且冻结核心近似在相关核心电子电离前的温度下计算电导率变得不适用。这项工作不仅推动了对WDM的理解，也为未来在更极端条件下的电子输运性质研究奠定了基础。随着计算方法的不断进步，预计ABACUS将在温稠密物质的研究中发挥更大的作用。
参考文献[1]M. Chen, G.-C. Guo, and L. He, Systematically Improvable Optimized Atomic Basis Sets for Ab Initio Calculations, J. Phys. Condens. Matter 22, 445501 (2010).[2]P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, and L. He, Large-Scale Ab Initio Simulations Based on Systematically Improvable Atomic Basis, Comput. Mater. Sci. 112, 503 (2016).[3]Q. Liu, M. Chen, Effects of the nonlocal potential correction on electronic electric and thermal conductivities, Phys. Rev. B 110, 014207发表中[4]R. Kubo, Statistical-mechanical theory of irreversible processes. I. General theory and simple applications to magnetic and conduction problems, J. Phys. Soc. Jpn. 12, 570–586 (1957).[5]D. A. Greenwood, The Boltzmann equation in the theory of electrical conduc-tion in metals, Proc. Phys. Soc. 71, 585–596 (1958).上下滑动查看更多

---

*Source: https://mp.weixin.qq.com/s/7prhTi75Vmv1EqYcXeBRcw*
