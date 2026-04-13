# ABACUS v3.9.0.7 更新介绍

> **日期**: 2025/06/11
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/Pp6sIoattj_cL5odbRWN0Q
> **提取日期**: 2026-04-13

---

摘要
国产开源密度泛函理论软件原子算筹（ABACUS）开发分支迎来了新的功能迭代版更新，于2025年6月9日发布v3.9.0.7版本。本次更新在5月13日发布的v3.9.0.6基础上，汇集了来自8位开发者的17个commits（PR的标签从#6240到#6275），包含新特性、Bug修复以及测试改进三大类更新。注：功能迭代版与LTS（Long-Time Support，长期支持版）的区别见LTS版本介绍文章。ABACUS v3.9.0.7版本带来的重要更新重构了输出文件命名，并更新了相关文档；由于之前开发者较为分散，所生成的文件格式名并不统一，因此ABACUS最近几个小版本开始统一所有输出文件的命名，目前工作还未完全完成，之后会继续把剩下的做完，之后若文件名与本文档有出入，请参考最新的文档。所有新的输出文件名都可在线上文档查阅（并提供了相应3.10-LTS的输出文件名）：（https://abacus.deepmodeling.com/en/latest/advanced/input_files/input-main.html）具体规则如下：规则1：所有ABACUS输出的文件都会被存在OUT.xxx/文件夹下。规则2：主要输出文件后缀名分为几大类：.txt是文本文件，.dat是二进制文件，.csr是稀疏矩阵格式，.cube文件是存储三维空间数据格式。规则3：对于一些特殊的输出量，例如电子波函数，会加_pw或者_nao来区分是平面波（plane wave）基组或者是数值原子轨道基组（numerical atomic orbitals）。规则4：输出文件名都为小写，物理量会写在文件名的开头，例如chg代表电荷密度，pot代表势场，eig代表能级，wf代表波函数，dm代表密度矩阵，h代表哈密顿矩阵H，s代表重叠矩阵S，t代表电子动能算符，r代表位置算符或布拉维格矢R，k代表布里渊区k空间，xyz代表三个方向，ini代表电子迭代前的初始态。规则5：紧接着物理量的一些字符为，s代表自旋，后接数字代表不同的自旋，1代表自旋1，2代表自旋方向2，12代表非共线自旋计算；k代表布里渊区k点；g代表不同的离子步（结构优化或者分子动力学）；所有关键字后接的数字都从1开始计数。对于LCAO算法，区分Gamma only的算法和多个k点的算法，对于Gamma only算法的输出量，不带k指标。对于Overlap矩阵，不区分自旋，所以对于不同自旋s只会输出一个矩阵。
   关键字     功能     旧文件名 新文件名示例out_chg输出电荷密度SPIN1_CHG.cube, SPIN2_CHG.cubechgs1.cube, chgs2.cubeout_pot输出势场SPIN1_POT.cube,SPIN1_POT_INI.cube
pots1.cube，pots1_ini.cube
out_band输出能级BANDS_1.dat,BANDS_2.dat
eigs1.txt,eigs2.txt
out_wfc_pw输出pw基组下的波函数WAVEFUNC1.txtWAVEFUNC1.dat
wfs1k1_pw.txt,wfs1k1_pw.dat
out_wfc_lcao输出NAO基组下的波函数WFC_NAO_GAMMA1_ION1.txtwfs1k1_nao.txt,wfs1k1_nao.dat
out_dmk（原名out_dm)输出每个k点的密度矩阵SPIN1_DM，SPIN2_DM
dms1_nao.csr，dms1k1_nao.csr
out_dmr（原名out_dm1)输出实空间密度矩阵data-DMR-sparse_SPIN0.csr，data-DMR-sparse_SPIN1.csr

dmrs1_nao.csrout_mat_hs输出每个k点的H和S矩阵data-0-H,data-0-S
hks1_nao.txt,sks1_nao.txt
out_mat_hs2输出实空间的H和S矩阵data-HR-sparse_SPIN0.csr, data-SR-sparse_SPIN0.csrhrs1_nao.csr, hrs2_nao.csr, sr_nao.csrout_mat_tk输出每个k点的动能矩阵data-i-Ttks1k1_nao.txtout_mat_t输出实空间的动能矩阵data-TR-sparse_SPIN0.csrtrs1.csrout_mat_r输出实空间的位置算符矩阵data-rR-sparse.csrrr.csrout_mat_dh输出实空间的dH矩阵每个方向data-dHRx-sparse_SPIN0.csrdhrxs1.csrout_mat_ds	输出实空间的dS矩阵每个方向data-dSRx-sparse_SPIN0.csrdsrxs1.csrout_mat_xc输出交换关联势	k-$k-Vxcvxcs1k1_nao.txt2.修复了在数值原子轨道基组下out_mat_hs2功能中，由于R坐标不一致导致的MPI通信错误，提升了计算稳定性；3.PW基组下，支持K点并行功能（kpar > 1）时的部分电荷和波函数（calculation=get_pchg/get_wf）输出；4.平面波基组精确交换能支持自旋极化计算。本次更新完整修改列表：（https://github.com/deepmodeling/abacus-develop/releases/tag/v3.9.0.7）01 新特性添加更多类型的 DeepKS 能带间隙标签。（PR #6226，代码贡献者@Chentao168）支持在 PW 基组下当kpar> 1 时输出部分电荷和波函数。（PR #6242，代码贡献者@AsTonyshment）为平面波 EXX 添加自旋极化计算支持。（PR #6260，代码贡献者@Flying-dragon-boxing）实现k 点连续性初始化策略及内核。（PR #6171，代码贡献者@jieli-matrix）更新平面波 EXX 相关文档。（PR #6259，代码贡献者@Flying-dragon-boxing）02 Bug修复修复因稀疏矩阵生成中 R 坐标不一致导致的 MPI 通信错误。（PR #6233，代码贡献者@AsTonyshment）修复EXX 模块中的代码格式问题并添加检查。（PR #6255，代码贡献者@linpeize）。03 测试改进重命名 OFDFT 的集成测试。（PR #6246，代码贡献者@sunliang98）04 重构更新out_dm和out_dm1数及相关文档。（PR #6237，代码贡献者@mohanchen）更新由out_pot参数控制的输出文件名。（PR #6240，代码贡献者@mohanchen）简化 DeepKS 能带间隙实现逻辑并添加输入值检查。（PR #6241，代码贡献者@ErjieWu）标准化 OFDFT 屏幕输出格式以匹配 KSDFT。（PR #6249，代码贡献者@sunliang98）更改输出电荷密度和动能密度的文件名。（PR #6254，代码贡献者@mohanchen）更改EXX库伦势参数更新函数。（PR #6256，代码贡献者@linpeize）将istate.info重命名为eig.txt，增加对out_band参数的解释（打开eigs1.txt和eigs2.txt文件），在 SDFT 的after_all_runners子程序中使用 ESolver_KS 中的对应程序。（PR #6257，代码贡献者@mohanchen）更新 H(k)、S(k)、T(k)、Vxc 的输出文件名，并修改 H(R)、S(R)、T(R)、Vxc 的文件名。（PR #6262，代码贡献者@mohanchen）
感谢开发者和用户对ABACUS的贡献和建议！欢迎用户升级至最新版本并反馈使用体验。联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/Pp6sIoattj_cL5odbRWN0Q*
