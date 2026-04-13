# Band unfolding 介绍及在PYATB 中的使用

> **日期**: 2025/05/09
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/llKi5KG81Txa5BebnmzLng
> **提取日期**: 2026-04-13

---

引言
PYATB 是一款基于第一性原理生成的紧束缚哈密顿量的高效计算软件，支持从电子能带、拓扑性质到非线性光学响应等多种物理量的计算与分析。它是 ABACUS 软件生态的重要组成部分，可视为 ABACUS 自洽计算的后处理工具。在典型的计算流程中，ABACUS 负责完成第一性原理的自洽计算，并输出构建紧束缚模型所需的关键矩阵（如哈密顿量、重叠矩阵等）；PYATB 则基于这些结果，构建紧束缚模型，进而开展各类物性计算与分析。
本文作为 PYATB系列教程的延续，首先简要介绍能带反折叠(band unfolding) 方法的背景与基本原理，继而阐述本文中算法实现的优势与特点。随后，将简要展示该方法在典型物理问题中的应用，最后结合PYATB框架，给出具体的算法实操流程与示例。如果使用PYATB或者能带反折叠(band unfolding) 功能，请引用相应的参考文献：
- PYATB参考文献(https://www.sciencedirect.com/science/article/abs/pii/S0010465523001893)- Band unfolding参考文献(https://www.sciencedirect.com/science/article/abs/pii/S0927025622003901)背景介绍超胞方法是研究缺陷、掺杂及合金体系中常用的第一性原理计算手段。通过构建包含杂质或结构畸变的超胞，可以有效模拟实际材料中的非理想因素。然而，由于超胞本质上是原胞的重复扩展，其倒空间中的布里渊区相应缩小，导致能带在小布里渊区中折叠，使得能带结构显得异常复杂，难以与实验中基于原胞对称性的角分辨光电子能谱（Angle-Resolved Photoemission Spectroscopy, ARPES）结果进行直接对比。此外，掺杂和合金系统通常破坏了原胞的平移对称性，造成不同波矢（点）间的能带耦合，进一步加剧了解释难度。在许多情况下，这类缺陷对晶体结构仅构成微扰，并不会根本改变材料的能带拓扑结构。为克服能带折叠带来的困扰，可以将超胞计算得到的波函数投影到原胞的高对称性点上，从而恢复与实验更直接相关的能带图。这一过程被称为能带反折叠(band unfolding) 。通过反折叠获得的谱函数不仅揭示了原胞能带在缺陷或掺杂影响下的演化，还能与ARPES实验结果进行有效比对，因此在研究掺杂、合金化以及表面态等复杂体系中具有重要的理论和应用价值。超胞与原胞在实空间对应关系可以由扩充矩阵描述：。其中分别为超胞与原胞的晶格矢量，为的扩充矩阵。图1直观展示了超胞与原胞的实空间与倒空间对应关系。图1：(a)  实空间超胞（LC）和投影原胞（PC）之间关系。(b) 超胞和投影原胞对应的布里渊区以及点的对应关系，其中原胞中的点折叠到了超胞中的点。目前实现能带反折叠的算法有几种。基于平面波基组的能带反折叠方法，实现简单，但是对于较大的超胞计算复杂度高；基于Wannier函数的能带反折叠算法，基组数目较少，但是对于大体系，Wannier函数构建难度大，并且需要建立超胞与原胞Wannier函数之间的的一一对应关系，较为繁琐。 在本工作中，我们发展了基于数值原子基组的能带反折叠算法。与之前的算法不同，本方法原胞投影子空间使用的是平面波基组，而非原子基组。因此，不需要假设原胞的结构和原子类型，适用性更强，物理图像更清晰。应用案例在磁性拓扑材料的研究中，顺磁相的准确建模一直是理论计算中的难点。 作为一种典型的磁性拓扑绝缘体，因其独特的 A 型反铁磁拓扑特性而受到广泛关注。然而，当温度升高超过其奈尔温度（约 25 K）时，材料转变为顺磁态。在实际的第一性原理计算中，顺磁态常被简化为“无磁态”（即强制局域磁矩为零）进行模拟。为更合理地模拟顺磁态，我们采用了构建无序磁构型的方法。在该方法中，我们构建了一个  的超胞，并对 Mn 离子上的 Ising 型自旋进行随机初始化，从而模拟空间中无序的磁性分布。所得到的能带结构进一步通过能带反折叠方法，投影至无磁性的原胞布里渊区，以便于与实验进行对比。图 2(a)、(b) 展示了在顺磁态和 A 型反铁磁态下 Γ 点附近的反折叠能带结构对比图。从图中可以看出，尽管两种磁态在某些细节上存在差异，但最显著的区别在于能带的自旋分裂行为：原本在顺磁态中简并的最高价带和最低导带，在 AFM 态下发生明显分裂，分别形成上下自旋支带。这种导带底（CBM）与价带顶（VBM）的自旋分裂特征与实验中 ARPES 测量结果一致，验证了该方法对顺磁态电子结构建模的有效性和可信度。更多细节内容详见：（https://doi.org/10.1103/PhysRevB.108.085112）
图2：(a) MnBi2Te4在顺磁（PM）相下的反折叠能带谱。(b) MnBi2Te4在顺磁相和 A 型反铁磁（AFM）相下 Γ 点附近反折叠能带谱的对比。图中颜色表示谱强度，谱线宽度设定为 4 meV。BCB 和 BVB 分别表示体态导带（bulk conduction bands）和体态价带（bulk valence bands）。在 AFM 相中，BCB 和 BVB 的能带分裂分别用 和 表示。算法教学实例我们以 NV 色心为例，介绍如何使用 ABACUS 进行能带反折叠的计算。能带反折叠(band unfolding)在PYATB中计算流程如下：准备ABACUS的输入文件，通过 ABACUS 进行自洽计算，生成构建紧束缚模型所需的关键矩阵，包括哈密顿量矩阵（HR）、重叠矩阵（SR）以及位置算符的偶极矩阵（rR）。配置 PYATB 的 Input 文件，并提供 ABACUS 输出的 HR、SR、rR 、ABACUS 的结构文件（STRU）以及原子轨道基组文件（如 .orb 文件）。运行 PYATB 程序，完成对应功能的计算。在输出文件夹中可以查看各功能函数生成的数据文件及可视化图像结果。第一步：ABACUS自洽计算并生成 PYATB 所需的三类关键矩阵：哈密顿量矩阵（HR）重叠矩阵（SR）位置算符的偶极矩阵（rR）完整示例可参考GitHub 仓库：（https://github.com/pyatb/pyatb/tree/main/examples/NV ）在示例的 abacus/ 文件夹中，已准备好运行所需的 ABACUS 输入文件，包括：控制文件：INPUT结构文件：STRU赝势文件：*.upf原子轨道基组文件：*.orbK 点采样文件：KPT其中，INPUT 文件的核心参数如下，已对关键设置作出注释，其他细节可参考 ABACUS 官方文档：(https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html)INPUT_PARAMETERS

# System variables
suffix                ABACUS
ntype                 2
calculation           scf    # 指定计算类型为自洽计算
symmetry              1
init_chg              atomic
nelec                 254   # 需要计算的电子总数

# Plane wave related variables
ecutwfc               120 #平面波截断能(Ry)

# Electronic structure
basis_type            lcao   # 使用原子轨道作为基组
ks_solver             genelpa
nbands                220
nspin                 1
smearing_method       gauss
smearing_sigma        5e-4
gamma_only            0
scf_nmax              300
scf_thr               1e-7 # 电荷密度收敛精度

# Variables related to output information
out_chg               1      # 输出自洽后的电荷密度
out_mat_hs2           1      # 输出HR、SR矩阵
out_mat_r             1      # 输出rR矩阵执行 ABACUS 自洽计算后，若设置了 out_mat_hs2 = 1 和 out_mat_r = 1，将在 OUT.* 目录中生成所需矩阵文件：data-HR-sparse_SPIN0.csr：实空间哈密顿量data-SR-sparse_SPIN0.csr：重叠矩阵data-rR-sparse.csr：位置偶极矩阵第二步：准备PYATB输入文件控制文件InputPYATB 的主控输入文件固定命名为Input，用于设置紧束缚哈密顿量路径、晶格参数以及各计算功能的具体参数。该文件主要由三个区域构成，以下以 NV 色心为例，并在注释中说明了关键参数含义。更多详细说明可参考官方手册：PYATB 用户手册（https://github.com/pyatb/pyatb/blob/main/doc/pyatb.pdf）INPUT_PARAMETERS  # 控制参数区域
{
    nspin                   1        # 与 ABACUS 的 nspin 保持一致
    package                 ABACUS   # 指定数据来源为 ABACUS
    fermi_energy            15.46412271260700
    fermi_energy_unit       eV
    HR_route                data-HR-sparse_SPIN0.csr  # 哈密顿量矩阵路径
    SR_route                data-SR-sparse_SPIN0.csr  # 重叠矩阵路径
    rR_route                data-rR-sparse.csr        # 偶极矩阵路径（可选）
    HR_unit                 Ry                        # HR 单位为 Rydberg
    rR_unit                 Bohr                      # rR 单位为 Bohr
}

LATTICE  # 超胞晶格参数区域 
{
    lattice_constant                1.8897162
    lattice_constant_unit           Bohr
    lattice_vector
    7.13366 0 0 #latvec1
    0 7.13366 0 #latvec2
    0 0 7.13366 #latvec3
}

BANDUNFOLDING
{
    stru_file                       STRU
    ecut                            10 
    # 投影平面波截断能（Ry），数值远低于自洽计算截断能，建议取值范围为 10~50 Ry
    band_range                      10 250 # 对指标范围内的能带进行反折叠处理
    m_matrix                        -2 2 2 2 -2 2 2 2 -2 
    # 扩充矩阵的9个分量(M11 M12 M13 M21 M22 M23 M31 M32 M33)。
    # A = M*a，A、a为超胞、原胞晶格矢量矩阵，M为两者关联的扩充矩阵。
    kpoint_mode                     line
    kpoint_num                      5
    high_symmetry_kpoint  # 设置高对称点坐标及插值数
    0.500000  0.000000  0.500000 300  # X
    0.500000  0.250000  0.750000 300  # W
    0.500000  0.500000  0.500000 300  # L
    0.000000  0.000000  0.000000 300  # Gamma
    0.500000  0.000000  0.500000 1    # X
} 
第三步：运行PYATB并查看结果运行PYATB进入pyatb/，执行：mpirun -np 8 pyatb所有输出将保存至 Out/ 目录，每个功能对应一个子文件夹。输出目录：Out/Bandunfolding/核心文件：kpt.dat：投影原胞的k点数据spectral_weight.dat：能带反折叠谱函数权重数据plot_unfold.py：绘图脚本。 对该文件进行修改可以调整能带反折叠谱函数图。例如进行如下修改，来改变能带窗口范围、能量网格密度，色散大小：y_min = -15 # eV
y_max =  20 # eV
e_mesh = 4000 # 调整网格密度
sigma = 0.1  # 高斯展宽大小
（a）完美金刚石结构能带，详情见pyatb能带模块介绍。 （b）NV色心能带反折叠谱函数图。
联系我们
扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/llKi5KG81Txa5BebnmzLng*
