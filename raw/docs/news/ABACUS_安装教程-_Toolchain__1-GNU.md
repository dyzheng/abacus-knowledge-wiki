# ABACUS 安装教程- Toolchain (1-GNU)

> **日期**: 2025/05/23
> **作者**: 深度势能
> **来源**: https://mp.weixin.qq.com/s/WR2BB3JK1zGQQ9T83IBcOA
> **提取日期**: 2026-04-13

---

安装简介教程作者：量子御坂教程贡献参与者：上次更新时间：2025-05-09关键词：ABACUS安装，Toolchain, GCC；
前言
ABACUS业已发布了3.10-LTS稳定版，并仍在持续迭代当中，不少用户都希望能在自己的机器上部署ABACUS软件，体验ABACUS带来的计算效率提升。然而，在不同的服务器和工作站环境下编译ABACUS，并让这个ABACUS达到这些特定环境下的最高计算效率，始终存在着一些困难。 目前，ABACUS提供了如下几种安装方式：1. 基于Conda包管理器的安装2. 基于Docker等容器部署方式的安装3. 下载ABACUS源代码，进行源码编译安装
前两种方法不需要经过细致编译，即可快速得到可用的ABACUS，然而，源码编译方法往往可以安装到更适配于当前机器环境的ABACUS，获取更高的计算效率，并灵活方便的加入所需要的插件支持。同时，源码编译方法是可以进行离线安装的，适用于某些不能连接互联网的机器。 然而，ABACUS编译涉及到众多依赖库，如CMake编译器，MPI并行库、数学库、泛函库和其他功能依赖库（如LCAO基组，杂化泛函计算，abacus-json支持）等，从源码编译需要正确编译这些依赖库，并在编译ABACUS时正确声明各个依赖库，对用户的软件编译能力提出了挑战。尤其对于广大对Linux并不十分熟悉的用户而言，编译软件会变得比使用软件更加困难。官方文档内有一段推荐用户用apt等包管理器快速安装依赖库，但这些依赖库大多是预编译库，且版本较低，难以使ABACUS发挥最佳性能，并且多数用户不具有服务器的root权限，无权决定系统内是否预装这些依赖库。那么，有相对简单高效的办法吗，答案是有的，这就是ABACUS Toolchain。
什么是ABACUS Toolchain
ABACUS Toolchain是一套内置于ABACUS仓库中的bash脚本集，它能帮助用户在线或离线地编译安装ABACUS所需的软件依赖，自动处理各个依赖库的环境变量，并基于这些依赖库快速完成ABACUS源码编译过程。本教程基于2025-02版本的ABACUS Toolchain撰写，目前，ABACUS Toolchain支持如下编译安装功能：GNU Toolchain，即从足够版本的GNU编译套件（gcc, g++, gfortran，统称GCC）出发，从头编译安装ABACUS依赖库及ABACUS本体的Toolchain方法。Intel Toolchain，即基于Intel的编译器、数学库和并行库（通常打包在Intel-OneAPI或Intel-parallel-xe-studio内）编译安装ABACUS依赖库及ABACUS本体的Toolchain方法。AMD Toolchain，即基于AMD的编译器和数学库进行ABACUS编译安装的方法，细分为两种：  · GCC-AOCL Toolchain，即基于系统gcc编译器和AMD的AOCL数学库编译安装ABACUS依赖及其本体。  · AOCC-AOCL Toolchain，即基于AMD的AOCC编译器和AOCL数学库编译安装ABACUS依赖及其本体。同时，ABACUS Toolchain还支持一些高级功能，如：支持几乎所有ABACUS的额外功能插件的编译（如LibRI, DeePKS, DeePMD等）。离线安装ABACUS依赖库和ABACUS本体。使用系统已有的依赖库（可通过环境变量或绝对路径指定两种方法）。将ABACUS的依赖库安装到指定位置。切换不同的ABACUS依赖库版本。总体来说，ABACUS Toolchain希望达到的愿景是：方便用户高效地从源码编译最适合当前服务器环境的ABACUS，并能快速测试不同依赖库类型的Toolchain编译所得ABACUS的计算效率。建立一套ABACUS源码编译的标准流程，ABACUS开发者可以直接在Toolchain中控制ABACUS各个依赖库的版本和编译方式，而不需要自行编译并手动加入各种编译选项。
基于GNU Toolchain编译安装ABACUS
下面我们将以GNU Toolchain为例，展示安装LTS-3.10.0版本ABACUS的过程，并让各位用户快速上手Toolchain使用。GNU Toolchain也是基于Toolchain的ABACUS编译安装方法中通用性最好的。1. 下载ABACUS仓库
可以通过 git clone 下载，这一做法允许用户通过git包管理器快速更新或切换版本。也可以通过wget拉取ABACUS仓库压缩包，这样得到的ABACUS仓库没有git相关的信息，文件体积更小。
（注：代码块可以滑动）# via github
git clone https://github.com/deepmodeling/abacus-develop.git -b LTS
# via wget from github by codeload: can be used under CN Internet
wget https://codeload.github.com/deepmodeling/abacus-develop/tar.gz/LTS -O abacus-LTS.tar.gz
tar -zxvf abacus-LTS.tar.gz2. 进入toolchain目录cd abacus-develop/toolchain
# if you download abacus via wget from codeload
cd abacus-develop-LTS/toolchain
  3. 运行  toolchain_gnu.sh脚本sh ./toolchain_gnu.sh
如此即可开始基于Toolchain的ABACUS依赖库编译安装。注：在使用Toolchain安装之前，务必确保你的服务器相关环境变量是基本干净的！如使用GNU Toolchain时，不能加载Intel OneAPI的环境变量；或是不能有奇特的mpirun存在于conda包内等。 以GNU Toolchain默认设置为例，会做如下操作：检查你的系统GNU编译器版本（2025-02版本Toolchain新功能），并链接GNU编译器。输出类似于：Checking system GCC version for gcc, intel and amd toolchain
Your System gcc/g++/gfortran version should be consistent
Minimum required version: 5
Your gcc version: 11.4.0
Your g++ version: 11.4.0
Your gfortran version: 11.4.0
Your GCC version seems to be enough for ABACUS installation.
Compiling with 128 processes for target native.
==================== Finding GCC from system paths ====================
path to gcc is /usr/bin/gcc
path to g++ is /usr/bin/g++
path to gfortran is /usr/bin/gfortran
Found include directory /usr/include
Step gcc took 0.00 seconds.
Step intel took 0.00 seconds.
Step amd took 0.00 seconds.
（注：编译ABACUS及其相关依赖是有系统C++编译器最低版本要求的，至少要求支持C++11特性，并要求一部分的C++14特性，这要求GCC版本至少不能小于5，即使是使用Intel或AMD相关依赖库和编译器进行编译安装时也是如此。然而，有一部分老旧超算依然维持着CentOS的内核和4.8.5版本的GCC，这些超算上的ABACUS编译需要加载更高版本的GCC，或基于Toolchain编译安装GCC（见后续教程）。用户可以通过 gcc --version 命令检查自己的gcc版本。）下载OpenBLAS，通过OpenBLAS内置的genarch程序识别系统指令集和架构，在不同服务器上的不同输出如下：# Run toolchain on Intel-CPU Machine
==================== Getting proc arch info using OpenBLAS tools ====================
wget  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29 -O OpenBLAS-0.3.29.tar.gz --no-check-certificate
--2025-05-06 16:58:40--  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘OpenBLAS-0.3.29.tar.gz’

OpenBLAS-0.3.29.tar.gz         [                <=>                   ]  23.53M  6.75MB/s    in 3.5s    

2025-05-06 16:58:45 (6.75 MB/s) - ‘OpenBLAS-0.3.29.tar.gz’ saved [24671913]

OpenBLAS-0.3.29.tar.gz: OK
Checksum of OpenBLAS-0.3.29.tar.gz Ok
OpenBLAS detected LIBCORE = skylakex
OpenBLAS detected ARCH    = x86_64

# Run toolchain on AMD-CPU Machine
==================== Getting proc arch info using OpenBLAS tools ====================
wget  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29 -O OpenBLAS-0.3.29.tar.gz --no-check-certificate
--2025-05-06 04:49:02--  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘OpenBLAS-0.3.29.tar.gz’

OpenBLAS-0.3.29.tar.gz         [                            <=>       ]  23.53M  2.77MB/s    in 10s     

2025-05-06 04:49:13 (2.35 MB/s) - ‘OpenBLAS-0.3.29.tar.gz’ saved [24671913]

OpenBLAS-0.3.29.tar.gz: OK
Checksum of OpenBLAS-0.3.29.tar.gz Ok
OpenBLAS detected LIBCORE = zen
OpenBLAS detected ARCH    = x86_64
自动下载并编译安装：编译套件：CMake并行库：OpenMPI数学库：OpenBLAS, ScaLAPACK, FFTW, ELPA泛函库：LibXC其他功能需要的库：CEREAL, RapidJSON （可选项：LibRI, LibComm, LibTorch, Libnpy） 以AMD-7b12机器编译为例，完整输出如下：MPI is detected and defaults to MPICH
Checking system GCC version for gcc, intel and amd toolchain
Your System gcc/g++/gfortran version should be consistent
Minimum required version: 5
Your gcc version: 11.4.0
Your g++ version: 11.4.0
Your gfortran version: 11.4.0
Your GCC version seems to be enough for ABACUS installation.
Compiling with 128 processes for target native.
==================== Finding GCC from system paths ====================
path to gcc is /usr/bin/gcc
path to g++ is /usr/bin/g++
path to gfortran is /usr/bin/gfortran
Found include directory /usr/include
Step gcc took 0.00 seconds.
Step intel took 0.00 seconds.
Step amd took 0.00 seconds.
==================== Getting proc arch info using OpenBLAS tools ====================
wget  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29 -O OpenBLAS-0.3.29.tar.gz --no-check-certificate
--2025-05-06 04:49:02--  https://codeload.github.com/OpenMathLib/OpenBLAS/tar.gz/v0.3.29
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘OpenBLAS-0.3.29.tar.gz’

OpenBLAS-0.3.29.tar.gz         [                            <=>       ]  23.53M  2.77MB/s    in 10s     

2025-05-06 04:49:13 (2.35 MB/s) - ‘OpenBLAS-0.3.29.tar.gz’ saved [24671913]

OpenBLAS-0.3.29.tar.gz: OK
Checksum of OpenBLAS-0.3.29.tar.gz Ok
OpenBLAS detected LIBCORE = zen
OpenBLAS detected ARCH    = x86_64
==================== Installing CMake ====================
wget  https://cmake.org/files/v3.31/cmake-3.31.7-linux-x86_64.sh -O cmake-3.31.7-linux-x86_64.sh --no-check-certificate
--2025-05-06 04:49:17--  https://cmake.org/files/v3.31/cmake-3.31.7-linux-x86_64.sh
Resolving cmake.org (cmake.org)... 66.194.253.25
Connecting to cmake.org (cmake.org)|66.194.253.25|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: 55005854 (52M) [text/x-sh]
Saving to: ‘cmake-3.31.7-linux-x86_64.sh’

cmake-3.31.7-linux-x86_64. 100%[=====================================>]  52.46M  3.23MB/s    in 24s     

2025-05-06 04:49:42 (2.23 MB/s) - ‘cmake-3.31.7-linux-x86_64.sh’ saved [55005854/55005854]

cmake-3.31.7-linux-x86_64.sh: OK
Checksum of cmake-3.31.7-linux-x86_64.sh Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/cmake-3.31.7
Step cmake took 27.00 seconds.
==================== Installing OpenMPI ====================
wget  https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-5.0.7.tar.bz2 -O openmpi-5.0.7.tar.bz2 --no-check-certificate
--2025-05-06 04:49:44--  https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-5.0.7.tar.bz2
Resolving download.open-mpi.org (download.open-mpi.org)... 2600:9000:2200:c000:16:d6ed:ec80:93a1, 2600:9000:2200:ce00:16:d6ed:ec80:93a1, 2600:9000:2200:fe00:16:d6ed:ec80:93a1, ...
Connecting to download.open-mpi.org (download.open-mpi.org)|2600:9000:2200:c000:16:d6ed:ec80:93a1|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: 30506871 (29M) [binary/octet-stream]
Saving to: ‘openmpi-5.0.7.tar.bz2’

openmpi-5.0.7.tar.bz2      100%[=====================================>]  29.09M  33.0MB/s    in 0.9s    

2025-05-06 04:49:46 (33.0 MB/s) - ‘openmpi-5.0.7.tar.bz2’ saved [30506871/30506871]

openmpi-5.0.7.tar.bz2: OK
Checksum of openmpi-5.0.7.tar.bz2 Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7
Found directory /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/bin
Found directory /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/lib
Found directory /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/include
mpiexec is installed as /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/bin/mpiexec
mpicc is installed as /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/bin/mpicc
mpicxx is installed as /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/bin/mpicxx
mpifort is installed as /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/bin/mpifort
Step openmpi took 324.00 seconds.
==================== Installing OpenBLAS ====================
OpenBLAS-0.3.29.tar.gz is found
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openblas-0.3.29
Installing OpenBLAS library for target ZEN
Step openblas took 84.00 seconds.
==================== Installing LIBXC ====================
wget  https://gitlab.com/libxc/libxc/-/archive/7.0.0/libxc-7.0.0.tar.bz2 -O libxc-7.0.0.tar.bz2 --no-check-certificate
--2025-05-06 04:56:32--  https://gitlab.com/libxc/libxc/-/archive/7.0.0/libxc-7.0.0.tar.bz2
Resolving gitlab.com (gitlab.com)... 2606:4700:90:0:f22e:fbec:5bed:a9b9, 172.65.251.78
Connecting to gitlab.com (gitlab.com)|2606:4700:90:0:f22e:fbec:5bed:a9b9|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/octet-stream]
Saving to: ‘libxc-7.0.0.tar.bz2’

libxc-7.0.0.tar.bz2            [       <=>                            ]  49.98M  38.5MB/s    in 1.3s    

2025-05-06 04:56:34 (38.5 MB/s) - ‘libxc-7.0.0.tar.bz2’ saved [52408700]

libxc-7.0.0.tar.bz2: OK
Checksum of libxc-7.0.0.tar.bz2 Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/libxc-7.0.0
Step libxc took 49.00 seconds.
==================== Installing FFTW ====================
wget  http://www.fftw.org/fftw-3.3.10.tar.gz -O fftw-3.3.10.tar.gz --no-check-certificate
--2025-05-06 04:57:21--  http://www.fftw.org/fftw-3.3.10.tar.gz
Resolving www.fftw.org (www.fftw.org)... 216.137.187.110
Connecting to www.fftw.org (www.fftw.org)|216.137.187.110|:80... connected.
HTTP request sent, awaiting response... 200 OK
Length: 4144100 (4.0M) [application/octet-stream]
Saving to: ‘fftw-3.3.10.tar.gz’

fftw-3.3.10.tar.gz         100%[=====================================>]   3.95M   859KB/s    in 4.7s    

2025-05-06 04:57:27 (859 KB/s) - ‘fftw-3.3.10.tar.gz’ saved [4144100/4144100]

fftw-3.3.10.tar.gz: OK
Checksum of fftw-3.3.10.tar.gz Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/fftw-3.3.10
install float version fftw
clean
install double version fftw
Step fftw took 142.00 seconds.
==================== Installing ScaLAPACK ====================
wget  https://codeload.github.com/Reference-ScaLAPACK/scalapack/tar.gz/v2.2.2 -O scalapack-2.2.2.tar.gz --no-check-certificate
--2025-05-06 04:59:43--  https://codeload.github.com/Reference-ScaLAPACK/scalapack/tar.gz/v2.2.2
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘scalapack-2.2.2.tar.gz’

scalapack-2.2.2.tar.gz         [           <=>                        ]   4.55M  1.64MB/s    in 2.8s    

2025-05-06 04:59:47 (1.64 MB/s) - ‘scalapack-2.2.2.tar.gz’ saved [4769347]

scalapack-2.2.2.tar.gz: OK
Checksum of scalapack-2.2.2.tar.gz Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/scalapack-2.2.2
Step scalapack took 12.00 seconds.
==================== Installing ELPA ====================
wget  https://elpa.mpcdf.mpg.de/software/tarball-archive/Releases/2025.01.001/elpa-2025.01.001.tar.gz -O elpa-2025.01.001.tar.gz --no-check-certificate
--2025-05-06 04:59:55--  https://elpa.mpcdf.mpg.de/software/tarball-archive/Releases/2025.01.001/elpa-2025.01.001.tar.gz
Resolving elpa.mpcdf.mpg.de (elpa.mpcdf.mpg.de)... 130.183.17.94
Connecting to elpa.mpcdf.mpg.de (elpa.mpcdf.mpg.de)|130.183.17.94|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: 2169795 (2.1M) [application/gzip]
Saving to: ‘elpa-2025.01.001.tar.gz’

elpa-2025.01.001.tar.gz    100%[=====================================>]   2.07M  1.68MB/s    in 1.2s    

2025-05-06 04:59:58 (1.68 MB/s) - ‘elpa-2025.01.001.tar.gz’ saved [2169795/2169795]

elpa-2025.01.001.tar.gz: OK
Checksum of elpa-2025.01.001.tar.gz Ok
Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/elpa-2025.01.001/cpu
Step elpa took 121.00 seconds.
==================== Installing CEREAL ====================
===> Notice: This version of CEREAL is downloaded in GitHub master repository  <===
wget  https://codeload.github.com/USCiLab/cereal/tar.gz/master -O cereal-master.tar.gz --no-check-certificate
--2025-05-06 05:01:56--  https://codeload.github.com/USCiLab/cereal/tar.gz/master
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘cereal-master.tar.gz’

cereal-master.tar.gz           [    <=>                               ] 377.35K   381KB/s    in 1.0s    

2025-05-06 05:01:59 (381 KB/s) - ‘cereal-master.tar.gz’ saved [386409]

Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/cereal-master
Step cereal took 3.00 seconds.
==================== Installing RAPIDJSON ====================
===> Notice: This version of rapidjson is downloaded in GitHub master repository <===
wget  https://codeload.github.com/Tencent/rapidjson/tar.gz/master -O rapidjson-master.tar.gz --no-check-certificate
--2025-05-06 05:01:59--  https://codeload.github.com/Tencent/rapidjson/tar.gz/master
Resolving codeload.github.com (codeload.github.com)... 20.205.243.165
Connecting to codeload.github.com (codeload.github.com)|20.205.243.165|:443... connected.
HTTP request sent, awaiting response... 200 OK
Length: unspecified [application/x-gzip]
Saving to: ‘rapidjson-master.tar.gz’

rapidjson-master.tar.gz        [    <=>                               ]   1.06M   919KB/s    in 1.2s    

2025-05-06 05:02:01 (919 KB/s) - ‘rapidjson-master.tar.gz’ saved [1116059]

Installing from scratch into /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/rapidjson-master
Step rapidjson took 2.00 seconds.
Step libtorch took 0.00 seconds.
Step libnpy took 0.00 seconds.
Step libri took 0.00 seconds.
Step libcomm took 0.00 seconds.
========================== usage =========================
Done!
To use the installed tools and libraries and ABACUS version
compiled with it you will first need to execute at the prompt:
source /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/setup
To build ABACUS by gnu-toolchain, just use:
    ./build_abacus_gnu.sh
To build ABACUS by intel-toolchain, just use:
    ./build_abacus_intel.sh
To build ABACUS by amd-toolchain in gcc-aocl, just use:
    ./build_abacus_gnu-aocl.sh
or you can modify the builder scripts to suit your needs.
  编译成功后，根据输出提示，运行build_abacus_gnu.shsh ./build_abacus_gnu.sh
  即可完成ABACUS本体的编译安装，大致输出如下：-- The CXX compiler identification is GNU 11.4.0
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
-- Check for working CXX compiler: /usr/bin/g++ - skipped
-- Detecting CXX compile features
-- Detecting CXX compile features - done
-- RapidJSON found. Headers: 
-- Found Git: /usr/bin/git (found version "2.34.1")
-- Found git: attempting to get commit info...
fatal: not a git repository (or any of the parent directories): .git
fatal: not a git repository (or any of the parent directories): .git
CMake Warning at CMakeLists.txt:104 (message):
  Failed to get git commit info
-- Found Cereal: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/cereal-master/include/cereal
-- Found PkgConfig: /usr/bin/pkg-config (found version "0.29.2")
-- Found ELPA: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/elpa-2025.01.001/cpu/lib/libelpa_openmp.so
-- Performing Test ELPA_VERSION_SATISFIES
-- Performing Test ELPA_VERSION_SATISFIES - Success
-- Found MPI_CXX: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openmpi-5.0.7/lib/libmpi.so (found version "3.1")
-- Found MPI: TRUE (found version "3.1")
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD - Success
-- Found Threads: TRUE
-- Found OpenMP_CXX: -fopenmp (found version "4.5")
-- Found OpenMP: TRUE (found version "4.5")
-- Looking for a CUDA compiler
-- Looking for a CUDA compiler - NOTFOUND
-- Found FFTW3: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/fftw-3.3.10/lib/libfftw3_omp.so
-- Looking for sgemm_
-- Looking for sgemm_ - not found
-- Looking for sgemm_
-- Looking for sgemm_ - found
-- Found BLAS: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openblas-0.3.29/lib/libopenblas.so
-- Looking for cheev_
-- Looking for cheev_ - found
-- Found LAPACK: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/openblas-0.3.29/lib/libopenblas.so;-lm;-ldl
CMake Warning (dev) at CMakeLists.txt:439 (find_package):
  Policy CMP0144 is not set: find_package uses upper-case <PACKAGENAME>_ROOT
  variables.  Run "cmake --help-policy CMP0144"for policy details.  Use the
  cmake_policy command to set the policy and suppress this warning.

  Environment variable SCALAPACK_ROOT is set to:

    /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/scalapack-2.2.2

  For compatibility, find_package is ignoring the variable, but code in a
  .cmake module might still use it.
This warning is for project developers.  Use -Wno-dev to suppress it.

-- Found ScaLAPACK: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/scalapack-2.2.2/lib/libscalapack.so
-- Checking for one of the modules 'libxc'
-- Found Libxc: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/install/libxc-7.0.0/lib/libxc.so
-- Found Libxc: version 7.0.0
-- Configuring done (1.4s)
-- Generating done (0.2s)
-- Build files have been written to: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/build_abacus_gnu
[  0%] Building CXX object source/module_rdmft/CMakeFiles/rdmft.dir/rdmft.cpp.o
[  0%] Building CXX object source/CMakeFiles/device.dir/module_hamilt_pw/hamilt_pwdft/kernels/nonlocal_op.cpp.o
...
[100%] Building CXX object source/module_base/CMakeFiles/base.dir/module_mixing/pulay_mixing.cpp.o
[100%] Building CXX object source/module_base/CMakeFiles/base.dir/module_mixing/broyden_mixing.cpp.o
[100%] Built target io_input
[100%] Built target io_advanced
[100%] Built target cell
[100%] Built target hamilt_lcao
[100%] Built target operator_ks_lcao
[100%] Built target base
[100%] Built target esolver
[100%] Built target io_basic
[100%] Built target lr
[100%] Building CXX object CMakeFiles/abacus.dir/source/main.cpp.o
[100%] Linking CXX executable abacus
[100%] Built target abacus
-- Install configuration: ""
-- Installing: /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/bin/abacus
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source /home/mikoto/tests/toolchain-dev-test/abacus-develop-LTS/toolchain/abacus_env.sh first !
 如上输出即为完成了ABACUS的编译安装。若想使用如此编译安装的ABACUS，只需要source abacus_env.sh
 即可加载ABACUS所有依赖库环境和ABACUS本体，此时可以通过abacus --version命令确认ABACUS已正确安装和加载：(base) mikoto@amd-cpu:toolchain$ source abacus_env.sh 
(base) mikoto@amd-cpu:toolchain$ abacus --version
ABACUS version v3.10.0

总结本教程是ABACUS用户教程的一部分，也是第一篇关于ABACUS编译安装的教程，讲解了安装ABACUS的一些方法，并以GNU Toolchain为例简单介绍了基于Toolchain安装ABACUS的过程和基础操作。 关于安装方法，后续教程将进一步更新：基于Intel Toolchain安装针对Intel CPU优化的ABACUS基于AMD Toolchain安装针对AMD CPU优化的ABACUS基于Toolchain安装ABACUS的额外功能插件基于Toolchain编译安装GPU版本的ABACUS通过Conda和Docker快速部署ABACUS的办法 谢谢大家观看！如果你有任何问题，欢迎联系我们！扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/WR2BB3JK1zGQQ9T83IBcOA*
