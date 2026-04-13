# ABACUS 带你领略电子轨道的美妙

> **日期**: 2024/05/31
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/ct1pGUzhl5XzbKp551eUMg
> **提取日期**: 2026-04-13

---

在材料科学和量子化学的领域，第一性原理计算是一个强大的工具，它允许研究者从理论层面预测和分析材料的性质。国产开源软件ABACUS便是这样一款专注于密度泛函理论（DFT）计算的 C++ 软件，它通过精确的算法和高效的计算能力，为科研工作者提供了一个强有力的计算平台。为了进一步提升 ABACUS 的可访问性和易用性，我们开发了一个Python扩展包——pyabacus。这个扩展包基于 pybind11 和 scikit-build 技术构建，它使得 ABACUS 的核心功能模块可以直接在 Python 环境中被调用，极大地扩展了其在科学软件生态中的应用范围。特别地，pyabacus 目前支持直接调用双中心积分模块，这是电子结构计算中的一个关键步骤。pyabacus@Notebook本期 Notebook 中，我们将介绍如何使用 pyabacus和 plotly[1] 来可视化电子轨道，例如 H 原子的 s 轨道、p 轨道和氧原子的 d 轨道。常见轨道一览[2]阅读这篇 Notebook 不需要很强的科学计算的背景知识，只需具备基本的化学和编程知识。如果你对可视化电子轨道充满兴趣，本期 Notebook 绝对不容错过！跟随本期 Notebook，使用免费的 CPU 机型，即刻点击下方小程序查看吧：Notebook链接https://nb.bohrium.dp.tech/detail/19979733825致谢黎    婕：北京科学智能研究院工程部与开源社区高性能研究员金祖鑫：北京科学智能研究院电子结构团队算法研究员郑大也：北京科学智能研究院电子结构团队算法研究员李文菲：北京科学智能研究院电子结构团队算法研究员蔡    淳：北京科学智能研究院工程部与开源社区高性能计算研究员参考文献[1]Plotly Technologies Inc. (2024)_plotly.py_ [Python package]. Plotly Technologies Inc. https://github.com/plotly/plotly.py.[2]Haade. (2017). _Single electron orbitals_ [Image]. Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Single_electron_orbitals.jpg.
👇 关注公众号，和我们一起开源、共建、共享 Notebook。投稿通道：有奖征稿 | 改变正在发生，期待你的参与！抽奖通道：点击就有机会获得算力体验金！

👇点击阅读原文查看 Notebook

---

*Source: https://mp.weixin.qq.com/s/ct1pGUzhl5XzbKp551eUMg*
