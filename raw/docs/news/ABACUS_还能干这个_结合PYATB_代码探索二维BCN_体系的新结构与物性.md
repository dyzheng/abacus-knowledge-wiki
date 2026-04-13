# ABACUS 还能干这个？结合PYATB 代码探索二维BCN 体系的新结构与物性

> **日期**: 2025/04/03
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/YaEZXZE6T94m4U7Sdf04pA
> **提取日期**: 2026-04-13

---

近日，来自杭州师范大学的丁一教授和浙江理工大学的王艳利副教授合作，指导杭州师范大学硕士生刘津源采用国产开源密度泛函理论软件ABACUS（原子算筹）[1]以及基于第一性原理紧束缚模型的材料计算软件PYATB[2]，系统开展二维新型BCN体系的结构与物性研究。相关研究成果以“Promising mechanical, electronic and piezoelectric properties of grapheneplus-like BCN monolayer: insights from first-principles”为题发表在Phys. Chem. Chem. Phys., 2025, 27, 2758 （DOI: 10.1039/d4cp04299a）。
研究背景‍‍
二维碳同素异形体及其二元、三元化合物因其独特的几何结构和物理特性受到广泛关注。除了常规的碳六边形结构，碳五边形也是构建新型二维碳材料的重要结构单元。通过仿照 "开罗五边形瓷砖" 的装饰图案排布，理论上提出了五边形石墨烯（penta-graphene），该体系会展现出与六边形石墨烯截然不同的力学、电学、光学、压电、热电及催化特性 [3]。而进一步通过碳五边形单元的旋转与组合，科研人员更是提出了多种新颖的二维碳衍生结构，如四六碳结构（Tetrahex Carbon）、四 - 五边形石墨烯（Four-penta-graphene）等。最近，基于第一性原理计算，理论上又设计出了一类新型五边形碳衍生物 —— 超级石墨烯（grapheneplus）体系。该体系融合了六边形石墨烯的狄拉克电子特性与五边形石墨烯的负泊松比特性，是一种极具潜力的新型碳材料 [4]。受此启发，研究团队针对与 grapheneplus 同构的三元 BCN 体系，采用 ABACUS+PYATB 组合以及 VASP 软件协同开展计算研究工作。
研究结果‍‍
研究人员首先对 grapheneplus 同构的三元 BCN（gp-BCN）体系进行结构解析与稳定性研究。相较于纯碳 grapheneplus 体系，gp-BCN 中由于存在不同键长的硼碳（B-C）、碳碳（C-C）、碳氮（C-N）键，八边形孔洞区域发生明显形变，体系对称性从 grapheneplus 的 129-P4/nmm 空间群降低为无中心反演对称的 35-Cmm2 空间群。能量计算表明，gp-BCN 的形成能显著低于五边形石墨烯同构的 penta-BCN、四六碳同构的 tetrahex-BCN 体系，预示其更易通过实验合成。通过声子计算和第一性原理分子动力学模拟，验证了 gp-BCN 具有良好的动力学稳定性和热力学稳定性，是一种潜在可独立存在的二维材料。
图一：二维 grapheneplus 与 grapheneplus-like BCN 体系的原子结构示意图。
然后，研究人员重点对于gp-BCN体系的力学性质开展研究工作。由于结构上的各向异性，gp-BCN体系的杨氏模量、泊松比也展现出显著的各向异性。尤其是泊松比，不仅出现数值的变化，更是会存在符号的变化。如图所示，在x和y轴方向上，gp-BCN体系的泊松比为负，这说明gp-BCN存在反常的拉胀行为，即当施加轴向压缩时材料会在横向方向上收缩 ，而在当施加轴向拉伸时材料则会在横向方向上膨胀。计算表明，gp-BCN的泊松比数值上达到-0.301，是已知的二维五边形材料中最低的负泊松比数值。
图二：grapheneplus-like BCN 体系的各向异性泊松比及其负泊松比特征。
最后，研究人员对于gp-BCN体系的电子性质与压电性质开展研究。基于 HSE 杂化泛函计算发现，gp-BCN 为直接带隙半导体，带隙值显著高于此前报道的各类五边形 BCN 结构。结合形变势理论估算，体系的载流子迁移率呈现显著的电子 - 空穴不对称性，电子迁移率可达空穴的 20-70 倍。此外，gp-BCN 体系存在自发面外极化，进而产生显著的压电效应，其 e31、e32 及 d31、d32 压电系数与 Janus 结构的 MoSSe、WSSe 相当，在压电定向应力传感领域具有潜在应用价值。
图三：grapheneplus-like BCN 体系的电子性质与压电特性。
结论‍‍
本研究基于第一性原理计算，系统探索了一类新型二维 BCN 结构。研究发现，与 grapheneplus 同构的 BCN 体系因其独特的几何结构及 B、C、N 原子的有序排列，兼具负泊松比、宽带隙半导体、高电子迁移率及各向异性压电效应等优异特性，是一类极具潜力的多功能二维材料。
ABACUS 软件具有清晰的文档体系和友好的参数设定，便于研究生快速上手完成计算任务。特别是其原子基组方法与 PYATB 软件的协同应用，在杂化泛函 HSE 计算中展现出远超平面波代码的计算效率，使学生能够在单台工作站上完成项目的全部计算，显著节省了机时成本。 
参考文献1. P. Li, X. Liu, M. Chen, P. Lin, X. Ren, L. Lin, C. Yang, L. He, Large-scale ab initio simulations based on systematically improvable atomic basis, Comput. Mater. Sci., 112, 503–517 (2016)2. G. Jin, H. Pang, Y. Ji, Z. Dai, L. He, PYATB: An efficient Python package for electronic structure calculations using ab initio tight-binding model, Comp. Phys. Commun, 291, 108844 (2023)3. M.A. Nazir, A. Hassan, Y. Shen, Q. Wang, Research progress on penta-graphene and its related materials: Properties and applications, Nano Today 44, 101501  (2022) 4. L. Yu, Z. Qin, H. Wang, X. Zheng and G. Qin, Half-negative Poisson’s ratio in graphene+ with intrinsic Dirac nodal loop, Cell Rep. Phys. Sci., 3, 100790 (2022).

---

*Source: https://mp.weixin.qq.com/s/YaEZXZE6T94m4U7Sdf04pA*
