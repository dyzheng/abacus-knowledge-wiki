# ABACUS 进阶教程：计算材料学中的实战应用

> **日期**: 2024/07/02
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/p2R3_uTRacfQSsd4VoVmTA
> **提取日期**: 2026-04-13

---

密度泛函理论在基于量子力学的材料计算中扮演着极其重要的作用，可以定量计算模拟材料各种物理化学性质。ABACUS [1]是一款同时支持平面波基组和原子轨道基组的国产开源密度泛函理论计算软件包，经过 DeepModeling 开源社区开发者的持续贡献，ABACUS 目前功能完善，高效、稳定、易用，已经在大量应用场景中落地。

自从 ABACUS 加入 DeepModeling 开源社区以来，开发者和使用者合力贡献了大量围绕 ABACUS 的使用教程，例如 ABACUS使用教程合集、英文线上文档 [2]、中文线上文档 [3]等。为了进一步完善 ABACUS 针对不同真实科研场景的计算教程，我们结合教材《计算材料学——从算法原理到代码实现》制作了一系列进阶的的 Notebooks 实例教程，将为 ABACUS 的使用者提供不同真实科研场景下开箱即用的精品教程。

Notebook介绍
不同于只展示功能使用方法的基础教程，本系列将带领大家使用 ABACUS 计算各类真实的材料体系，内容涵盖了分子振动、晶体弛豫、合金弹性模量计算、缺陷形成、表面催化等广泛的应用场景，帮助 ABACUS 使用者快速上手复杂应用场景的DFT计算。本教程综合性地运用了 ABACUS，以及 APEX [4]、ASE-ABACUS [5]、ATST-Tools [6]等多种与ABACUS有接口的软件包。教程共分为 12 讲：
0. 目录1. 原子及小分子气体能量计算2. C2H5OH的振动模式与频率计算3. 材料平衡晶格常数计算4. 堆垛层错能的计算5. Al的弹性性能指标计算6. 空位形成能与间隙能计算7. 能带结构计算8. 基于HSE06的态密度与能带计算9. 表面能的计算10.Pt表面简单物种的吸附能计算11. Pt(111)表面羟基解离的过渡态搜索12. Pt表面的ORR催化路径
教程合集入口：Notebook合集链接https://dwz.cn/PXu6CWDi
致谢
王璟航  厦门大学物理学系研究生周巍青  北京科学智能研究院研究员黄一珂  北京科学智能研究院研究员刘照清  北京大学化学系博士生郑大也  北京科学智能研究院研究员彭星亮  北京科学智能研究院研究员
参考文献[1] https://github.com/deepmodeling/abacus-develop[2] https://abacus.deepmodeling.com/en/latest/[3] https://gitee.com/mcresearch/abacus-user-guide[4] https://github.com/deepmodeling/APEX[5] https://gitlab.com/1041176461/ase-abacus[6] https://github.com/QuantumMisaka/ATST-Tools

---

*Source: https://mp.weixin.qq.com/s/p2R3_uTRacfQSsd4VoVmTA*
