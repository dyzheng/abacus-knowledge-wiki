# ABACUS 磁性交换作用的计算以及与微磁学的结合

> **日期**: 2025/09/15
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/8ZO682BIJy7w0ge-qJB_9g
> **提取日期**: 2026-04-13

---

本文涉及软件ABACUSTB2JMUMAX3使用ABACUS计算磁性交换作用，以及将交换作用的参数与微磁学相结合非常适合来计算我们实验中一些复杂结构，相比于vasp，算的快 、准狠，还不用思考版权问题！（敲重点）写这个的目的有两个方面：一方面是实验的晶体结构越来越复杂，常规的DFT手段计算交换作用有大的限制；另一方面是随着深度学习的发展，数据的获取逐渐走向流程化。 这里我们计算的结构来自于文章：PHYSICAL REVIEW B102,094425(2020)。第一步 确定结构我们选择的材料是来自于这篇杨老师的PRB，选择CrSeTe作为结构。第二步 制作输入文件首先请进入到各类材料的数据库，我这里选取的是MP数据库Materials Project。通过搜索CrTe，我们可以获得晶体的cif结构文件。接下来我们需要构建我们的计算结构文件，这里最直接有效的方式是通过ABACUS接口的ASE来进行结构的构建，也可以通过atomkit来构建。这里出于教程方便的目的，我们采用atomkit，首先的第一件事就是下载ATOMKIT download | SourceForge.net。然后解压进入目录，运行setup.sh，最后在source .bashrc就好了。将构造好的cif放在我们的目录里面，然后运行atomkit,输入101回车，再输入 113 CrTe2.cif，我们就得到了一个CrTe2.STRU的结构文件。然后我们根据文章中的结构，将一个Te原子转换为Se原子，保证每个原子都设置了对应的磁矩。完成了材料构建之后，我们进入计算的文件的构建，对于计算，我们要秉持着不确定的东西我们可以不写，因为软件的开发者会帮我们设定到一个相对合适的默认值，由于是二维材料，我们首先要进行的是将STRU文件加入真空层。交换作用计算ABACUS、TB2J计算J是不需要复杂的扩胞，只需要原胞就好，首先准备ABACUS计算文件：STRU文件：ATOMIC_SPECIES
Cr   51.996  Cr.upf
Te  127.603  Te.upf
Se  78.96    Se.upf
NUMERICAL_ORBITAL
Cr.orb
Te.orb
Se.orb

LATTICE_CONSTANT
1.889726

LATTICE_VECTORS
3.863259174394  0.000000000000  0.000000000000
-1.93162958719  3.345680586428  0.000000000000
0.000000000000  0.000000000000  26.19955254305

ATOMIC_POSITIONS
Direct

Cr
0.000
1
0.000000000000  0.000000000000  0.500000000000  1  1  1  mag  0.0 0.0 3.0

Te
0.000
1
0.333333330000  0.666666670000  0.441345677646  1  1  1  mag  0.0 0.0 0.0

Se
0.000
1
0.666666670000  0.333333330000  0.558654322354  1  1  1  mag  0.0 0.0 0.0

KPT文件：K_POINTS
0
Gamma
15 15 1 0 0 0

INPUT文件：INPUT_PARAMETERS
#Parameters (1.General)
suffix                         CST
stru_file                      STRU
kpoint_file                    KPT
pseudo_dir                     ./
orbital_dir                    ./
calculation                    scf #cell-relax
ntype                          3
nspin                          4
symmetry                       1
noncolin                       1
lspinorb                       1
soc_lambda                     1 # [0,1] soc streaen

#Parameters (2.PW)
ecutwfc                        100
scf_thr                        1.0e-5
init_chg                       atomic
out_mul                        1
out_chg                        0
out_dos                        0
out_band                       0
out_mat_hs2                    1 #output H(R) and S(R) matrix

#Parameters (4.Relaxation)
ks_solver                      genelpa #LCAO:genelpa,scalapack_gvx
scf_nmax                       500
out_bandgap                    0

#Parameters (5.LCAO)
basis_type                     lcao
gamma_only                     0

#Parameters (6.Smearing)
smearing_method                gauss
smearing_sigma                 0.015

#Parameters (7.Charge Mixing)
mixing_type                    broyden
mixing_beta                    0.02
#mixing_gg0                     0.1

提交ABACUS计算，确保自洽收敛，进行TB2J计算，在命令行运行下面的命令。ABACUS2J.py --path . --suffix CST --elements Cr  --kmesh 7 7 1 --rcut 15 --np 64这里面的path是告诉ABACUS在当前目录，suffix在CST文件夹下面，element磁性元素是Cr原子 ，计算采用的K网格是7 7 1 ，交换作用的范围只计算15 Å之内的原子， 利用64个核心并行。TB2J计算完成后会有一个TB2J_results的文件夹，然后进入之后会有一个名字叫做exchange.out的文件，这个文件就是我们计算交换作用的结果。我们打开之后如下：==========================================================================================
Exchange:
    i      j          R        J_iso(meV)          vector          distance(A)
----------------------------------------------------------------------------------------
   Cr1   Cr1   ( -1,   0,   0)  3.1046   (-3.863,  0.000,  0.000)  3.863
J_iso:  3.1046
[Testing!] DMI: (-0.0000 -1.0050  0.0545)
[Testing!]J_ani:
[[-0.432 -0.    -0.   ]
 [-0.    -0.219 -0.704]
 [-0.    -0.704 -4.584]]
----------------------------------------------------------------------------------------
   Cr1   Cr1   (  1,   0,   0)  3.1046   ( 3.863,  0.000,  0.000)  3.863
J_iso:  3.1046
[Testing!] DMI: ( 0.0000  1.0050 -0.0545)
[Testing!]J_ani:
[[-0.432 -0.    -0.   ]
 [-0.    -0.219 -0.704]
 [-0.    -0.704 -4.584]]
从Exchange:开始是交换作用计算的结果，从DMI:开始DMI计算的结果，这样你就知道了如何通过TB2J计算整个体系的交换作用了。恭喜你~，简单的好用的ABACUS+TB2J。如何将DFT的参数作为我们微磁学参数的输入从DFT的结果中至少需要计算三个参数才能执行后续的微磁模拟:(a)饱和磁化强度；(b)各向异性系数；(c)交换系数。备选参数。首先，从TB2J的exchange.out直接获得原子磁矩的大小。其次，饱和磁化强度可由以下公式算出：是原胞的磁矩大小，V是原胞的体积。交换系数的计算我们遵循下面的公式：在这里是我们计算的交换作用, a是晶格常数，z是近邻原子数，V是体积。所以根据我们CrSeTe六角晶格，是刚才计算的，a是晶格常数，z是近邻数，也就是6，V是体积，也就是。所以最后的结果是。对于DMI的计算我们遵循下面的公式：在这里 d是我们计算的DMI交换作用 a是晶格常数，z是近邻原子数，V是体积。所以根据我们CrSeTe六角晶格，d是刚才计算的，a是晶格常数，也就是两个磁性原子的距离，z是近邻数，也就是6，V是体积，也就是。所以最后的结果是。对于MAE的计算我们遵循下面的公式：在这里是我们计算的两个方向的能量差，V是体积。所以根据我们CrSeTe六角晶格，最后的结果是。将结果作用于微磁学在这里我们推荐MUMAX3作为微磁学软件。得到了输入参数就可以进行微磁学模拟了，下面给出一个简单的模板：SetGridsize(128, 128, 1)
SetCellsize(2e-9, 2e-9, 2e-9)

Msat  = 2.5e5 磁化率
Aex   = 1.3e-12 交换作用
anisU   = vector(0, 0, 1) MAE各向异性轴的指向
Ku1 = 8e4 MAE大小
Dind = 0.25e-3 DMI大小，这里的ind代表界面DMI也就是产生Neel斯格明子

m = RandomMag() 随机初始磁矩，
B_ext = vector(0, 0, 0) 外磁场
relax() 开始进行动力学弛豫
saveas(m, "CST") 储存结果
  // relaxed state

B_ext = vector(0, 0, 0.05) 加入磁场
relax()                    动力学弛豫
saveas(m, "CST+H-500Oe")   储存结果

B_ext = vector(0, 0, 0.1)
relax()
saveas(m, "CST+H-100Oe")

B_ext = vector(0, 0, 0.15)
relax()
saveas(m, "CST+H-150Oe")

B_ext = vector(0, 0, 0.2)
relax()
saveas(m, "CST+H-2000Oe")

运行MUMAX3获得结果。对于结果的可视化我推荐muview。到目前为止，你已经从ABACUS到TB2J到微磁学，恭喜你！希望ABACUS能帮助解决在你的科研上的问题。在此特别感谢宁波东方理工大学郝博文同学对ABACUS的认可和文章投稿，感谢开发者和用户对ABACUS的贡献！欢迎用户升级至最新版本并反馈使用体验。参考资料PRB:https://journals.aps.org/prb/abstract/10.1103/PhysRevB.102.094425Materials Project:https://next-gen.materialsproject.org/matermaterialsATOMKITdownload|SourceForge.net:https://sourceforge.net/projects/atomkit/muview:https://github.com/grahamrow/Muview2联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/8ZO682BIJy7w0ge-qJB_9g*
