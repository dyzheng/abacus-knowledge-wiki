# ABACUS 安装教程- Toolchain (5) - GPU (1)

> **日期**: 2025/10/13
> **作者**: 原子算筹
> **来源**: https://mp.weixin.qq.com/s/YekI3LXy7vuTN36ut5M6Rg
> **提取日期**: 2026-04-13

---

安装简介教程作者：量子御坂贡献者：(暂无，欢迎参与！)上次更新时间：2025-10-13关键词：ABACUS安装，Toolchain,  GPU01 前言ABACUS业已发布了3.10-LTS稳定版，并仍在持续迭代当中，不少用户都希望能在自己的机器上部署ABACUS软件，体验ABACUS带来的计算效率提升。ABACUS Toolchain是一套内置于ABACUS仓库中的bash脚本集，它能帮助我们在线或离线地编译安装ABACUS所需的软件依赖，自动处理各个依赖库的环境变量，并基于这些依赖库快速完成ABACUS源码编译过程，实现高效、高性能、易修改和易移植的自动化ABACUS编译方案。本教程基于2025-02版本的ABACUS Toolchain撰写，目前，ABACUS Toolchain支持如下编译安装功能：GNU Toolchain，也称GCC Toolchain,即从足够版本的GNU编译套件（gcc, g++, gfortran）出发，从头编译安装ABACUS依赖库及ABACUS本体的Toolchain方法。Intel Toolchain，即基于Intel的编译器、数学库和并行库（通常打包在Intel-OneAPI或Intel-parallel-xe-studio内）编译安装ABACUS依赖库及ABACUS本体的Toolchain方法。AMD Toolchain，即基于AMD的编译器和数学库进行ABACUS编译安装的方法，细分为GCC-AOCL Toolchain和AOCC-AOCL Toolchain。总体来说，ABACUS Toolchain希望达到的愿景是：方便用户高效地从源码编译最适合当前服务器环境的ABACUS，并能快速测试不同依赖库类型的Toolchain编译所得ABACUS的计算效率。建立一套ABACUS源码编译的标准流程，ABACUS开发者可以直接在Toolchain中控制ABACUS各个依赖库的版本和编译方式，而不需要自行编译并手动加入各种编译选项。近期，有很多用户问到Toolchain能不能支持GPU版ABACUS的编译安装，这当然是可以的！简单编辑Toolchain的相关脚本，即可完成这一过程。接下来我们将以GNU Toolchain为例，介绍如何安装支持NVIDIA GPU异构化加速的ABACUS。GNU Toolchain的具体介绍可以看此前的教程：ABACUS安装教程 - Toolchain (1-GNU）02 相关依赖文档里面关于NVIDIA GPU支持的ABACUS的信息为：https://abacus.deepmodeling.com/en/stable/advanced/acceleration/cuda.html。总结下来，针对NVIDIA GPU异构化加速的ABACUS，GPU相关的依赖库如下：CUDA，包括CUDA中的cuBLAS，cuSolver和cuFFT。这些一般都是包含在CUDA整体里面的。针对LCAO的高性能多卡GPU加速，以下两个额外依赖库需至少选择其一：GPU支持的ELPA。需要在ELPA编译时打开相关GPU选项，这一部分的编译安装可以基于Toolchain完成。cuSolverMP。这个库不直接包含在CUDA中，需要额外安装，一般通过HPC_SDK包来安装。Toolchain并没有内置相关的下载与安装。本教程不进行CUDA和cuSolverMP安装的教学，基于HPC_SDK安装cuSolverMP及其相关依赖的方法可以参考Toolchain README。同时，基于一般的GPU-ABACUS编译使用实践，本教程支持的CUDA版本为11.6 - 12.9，并能良好支持所有CUDA架构编号（CUDA Architectures，又称CUDA计算兼容性编号）在6.0 - 9.0之内的GPU。编号高于9.0的GPU的编译通过案例比较匮乏，但存在成功编译5090加速的ABACUS的案例。相关编号与对应GPU型号可以在https://developer.nvidia.com/cuda-gpus网站上查询到。注：由于各种原因，推荐大家安装的CUDA版本不要高于12.9，同时推荐在编译GPU-ABACUS时，gcc版本不高于13.2。当然了，针对ABACUS本体，该需要的数学库，MPI并行库和其他依赖库都是不可缺少的。接下来就教大家如何使用Toolchain完成依赖库安装和ABACUS本体安装。03 依赖库安装本教程将以202502版本的GNU Toolchain为例展开。通过vim等方式打开toolchain_gnu.sh：#!/bin/bash
#SBATCH -J install
#SBATCH -N 1
#SBATCH -n 16
#SBATCH -o compile.log
#SBATCH -e compile.err

# JamesMisaka in 2025-05-05
# install abacus dependency by gnu-toolchain
# one can use mpich or openmpi. openmpi will be faster and less compatiable
# libtorch and libnpy are for deepks support, which can be =no
# if you want to run EXX calculation, you should set --with-libri=install

# gpu-lcao supporting modify: CUDA_PATH and --enable-cuda
# export CUDA_PATH=/usr/local/cuda

./install_abacus_toolchain.sh \
--with-gcc=system \
--with-intel=no \
--with-openblas=install \
--with-openmpi=install \
--with-cmake=install \
--with-scalapack=install \
--with-libxc=install \
--with-fftw=install \
--with-elpa=install \
--with-cereal=install \
--with-rapidjson=install \
--with-libtorch=no \
--with-libnpy=no \
--with-libri=no \
--with-libcomm=no \
--with-4th-openmpi=no \
| tee compile.log
# to use openmpi-version4: set --with-4th-openmpi=yes
# to enable gpu-lcao, add the following lines:
# --enable-cuda \
# --gpu-ver=75 \ 
# one should check your gpu compute capability number 
# and use it in --gpu-ver
可以发现这个文件里其实是有和GPU编译相关的信息的。对于GPU支持的ELPA（用于多卡GPU-LCAO计算），需要在toolchain的主脚本调用部分加入。--enable-cuda \
--gpu-ver 75 \
这样两个选项。注意，./install_abacus_toolchain.sh与后面的相关选项代表的是原本应该在一行里的一整个脚本运行命令，反斜杠分行代表与下面一行的命令连成一句话，所以反斜杠之间不能有任何注释打断。选项中，--gpu-ver选项用于指定编译ELPA所用的GPU的CUDA架构编号，如前文所述，它与GPU硬件型号有关，可以在https://developer.nvidia.com/cuda-gpus网站上查询到。一般来说查询到的编号是带小数点的，如7.5, 8.6等。这里这个--gpu-ver支持两个输入带小数点的输入。去掉小数点的输入，如75, 86。推荐大家使用第二种，比较便于输入和内部处理。对于V100，该值为75，对于A100，该值为80。与此同时，需要通过export CUDA_PATH或者其他方式，让Toolchain知道CUDA在哪。以某个有A100的服务器为例，编辑好之后的toolchain_gnu.sh如下：#!/bin/bash
#SBATCH -J install
#SBATCH -N 1
#SBATCH -n 16
#SBATCH -o compile.log
#SBATCH -e compile.err

# JamesMisaka in 2025-05-05
# install abacus dependency by gnu-toolchain
# one can use mpich or openmpi. openmpi will be faster and less compatiable
# libtorch and libnpy are for deepks support, which can be =no
# if you want to run EXX calculation, you should set --with-libri=install

# gpu-lcao supporting modify: CUDA_PATH and --enable-cuda
# export CUDA_PATH=/usr/local/cuda

module load CUDA/11.6 GCC/11.1.0

./install_abacus_toolchain.sh \
--with-gcc=system \
--with-intel=no \
--with-openblas=install \
--with-openmpi=install \
--with-cmake=install \
--with-scalapack=install \
--with-libxc=install \
--with-fftw=install \
--with-elpa=install \
--with-cereal=install \
--with-rapidjson=install \
--with-libtorch=no \
--with-libnpy=no \
--with-libri=no \
--with-libcomm=no \
--with-4th-openmpi=no \
--enable-cuda \
--gpu-ver=80 \
| tee compile.log
# to use openmpi-version4: set --with-4th-openmpi=yes
# to enable gpu-lcao, add the following lines:
# one should check your gpu compute capability number 
# and use it in --gpu-ver
上述脚本没使用CUDA_PATH环境变量，而是使用服务器自身Module包管理器加载CUDA环境变量，来确保Toolchain识别到CUDA。运行编辑后的该脚本编译ABACUS所需依赖库，示例输出如下。Checking system GCC version for gcc, intel and amd toolchain
Your System gcc/g++/gfortran version should be consistent
Minimum required version: 5
Your gcc version: 11.1.0
Your g++ version: 11.1.0
Your gfortran version: 11.1.0
Your GCC version seems to be enough for ABACUS installation.
Notice: GPU compilation is enabled, and GPU compatibility is set via --gpu-ver to sm_80.
Compiling with 48 processes for target native.
==================== Finding GCC from system paths ====================
path to gcc is /opt/compiler/gcc-11.1.0/bin/gcc
path to g++ is /opt/compiler/gcc-11.1.0/bin/g++
path to gfortran is /opt/compiler/gcc-11.1.0/bin/gfortran
Found include directory /opt/compiler/gcc-11.1.0/include
Found lib directory /opt/compiler/gcc-11.1.0/lib64
Step gcc took 0.00 seconds.
Step intel took 0.00 seconds.
Step amd took 0.00 seconds.
==================== Getting proc arch info using OpenBLAS tools ====================
OpenBLAS detected LIBCORE = skylakex
OpenBLAS detected ARCH    = x86_64
==================== Installing CMake ====================
cmake-3.31.7 is already installed, skipping it.
Step cmake took 0.00 seconds.
==================== Installing OpenMPI ====================
openmpi-5.0.7 is already installed, skipping it.
Found directory /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/bin
Found directory /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/lib
Found directory /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/include
mpiexec is installed as /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/bin/mpiexec
mpicc is installed as /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/bin/mpicc
mpicxx is installed as /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/bin/mpicxx
mpifort is installed as /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/bin/mpifort
Step openmpi took 0.00 seconds.
==================== Installing OpenBLAS ====================
openblas-0.3.29 is already installed, skipping it.
Step openblas took 0.00 seconds.
==================== Installing LIBXC ====================
libxc-7.0.0 is already installed, skipping it.
Step libxc took 0.00 seconds.
==================== Installing FFTW ====================
fftw-3.3.10 is already installed, skipping it.
Step fftw took 1.00 seconds.
==================== Installing ScaLAPACK ====================
scalapack-2.2.2 is already installed, skipping it.
Step scalapack took 0.00 seconds.
==================== Installing ELPA ====================
elpa-2025.01.001.tar.gz is found
Installing from scratch into /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/elpa-2025.01.001/nvidia
Step elpa took 275.00 seconds.
==================== Installing CEREAL ====================
cereal-master is already installed, skipping it.
Step cereal took 0.00 seconds.
==================== Installing RAPIDJSON ====================
rapidjson-master is already installed, skipping it.
Step rapidjson took 0.00 seconds.
Step libtorch took 0.00 seconds.
Step libnpy took 0.00 seconds.
Step libri took 0.00 seconds.
Step libcomm took 0.00 seconds.
========================== usage =========================
Done!
To use the installed tools and libraries and ABACUS version
compiled with it you will first need to execute at the prompt:
source /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/setup
To build ABACUS by gnu-toolchain, just use:
    ./build_abacus_gnu.sh
To build ABACUS by intel-toolchain, just use:
    ./build_abacus_intel.sh
To build ABACUS by amd-toolchain in gcc-aocl, just use:
    ./build_abacus_gcc-aocl.sh
To build ABACUS by amd-toolchain in aocc-aocl, just use:
    ./build_abacus_aocc-aocl.sh
or you can modify the builder scripts to suit your needs.
可以看到：有些之前已经安装过的数学库就跳过编译了GPU版本ELPA在nvidia子文件夹下编译。如果没在上述脚本中指定GPU编译选项，则将默认在cpu子文件夹下编译CPU版本ELPA。当然，如果你不需要GPU版ELPA，可以不用编辑toolchain*.sh脚本，直接编译相关依赖库。注：有说法认为通过nvcc等NVIDIA CUDA自身的编译器编译的OpenMPI能具备更好的GPU并行性能，感兴趣的用户可以自行尝试。04 ABACUS编译1.不含cusolvermp由于cuSolverMP支持的ABACUS相对比较难装，因此本部分教学不含cuSolverMP的GPU支持ABACUS的编译。依赖库安装完毕后，编辑build_abacus_gnu.sh脚本#!/bin/bash
#SBATCH -J build
#SBATCH -N 1
#SBATCH -n 16
#SBATCH -o install.log
#SBATCH -e install.err
# JamesMisaka in 2025.03.09

# Build ABACUS by gnu-toolchain

# module load openmpi

ABACUS_DIR=..
TOOL=$(pwd)
INSTALL_DIR=$TOOL/install
source$INSTALL_DIR/setup
cd$ABACUS_DIR
ABACUS_DIR=$(pwd)

BUILD_DIR=build_abacus_gnu
rm -rf $BUILD_DIR

PREFIX=$ABACUS_DIR
LAPACK=$INSTALL_DIR/openblas-0.3.29/lib
SCALAPACK=$INSTALL_DIR/scalapack-2.2.2/lib
ELPA=$INSTALL_DIR/elpa-2025.01.001/cpu
# ELPA=$INSTALL_DIR/elpa-2025.01.001/nvidia # for gpu-lcao
FFTW3=$INSTALL_DIR/fftw-3.3.10
CEREAL=$INSTALL_DIR/cereal-master/include/cereal
LIBXC=$INSTALL_DIR/libxc-7.0.0
RAPIDJSON=$INSTALL_DIR/rapidjson-master/
# LIBRI=$INSTALL_DIR/LibRI-0.2.1.0
# LIBCOMM=$INSTALL_DIR/LibComm-master
# LIBTORCH=$INSTALL_DIR/libtorch-2.1.2/share/cmake/Torch
# LIBNPY=$INSTALL_DIR/libnpy-1.0.1/include
# DEEPMD=$HOME/apps/anaconda3/envs/deepmd # v3.0 might have problem

cmake -B $BUILD_DIR -DCMAKE_INSTALL_PREFIX=$PREFIX \
        -DCMAKE_CXX_COMPILER=g++ \
        -DMPI_CXX_COMPILER=mpicxx \
        -DLAPACK_DIR=$LAPACK \
        -DSCALAPACK_DIR=$SCALAPACK \
        -DELPA_DIR=$ELPA \
        -DFFTW3_DIR=$FFTW3 \
        -DCEREAL_INCLUDE_DIR=$CEREAL \
        -DLibxc_DIR=$LIBXC \
        -DENABLE_LCAO=ON \
        -DENABLE_LIBXC=ON \
        -DUSE_OPENMP=ON \
        -DUSE_ELPA=ON \
        -DENABLE_RAPIDJSON=ON \
        -DRapidJSON_DIR=$RAPIDJSON \
#         -DENABLE_DEEPKS=1 \
#         -DTorch_DIR=$LIBTORCH \
#         -Dlibnpy_INCLUDE_DIR=$LIBNPY \
#         -DENABLE_LIBRI=ON \
#         -DLIBRI_DIR=$LIBRI \
#         -DLIBCOMM_DIR=$LIBCOMM \
#             -DDeePMD_DIR=$DEEPMD \
#         -DUSE_CUDA=ON \
#         -DENABLE_CUSOLVERMP=ON \
#         -D CAL_CUSOLVERMP_PATH=/opt/nvidia/hpc_sdk/Linux_x86_64/2x.xx/math_libs/1x.x/targets/x86_64-linux/lib

# # add mkl env for libtorch to link
# if one want to install libtorch, mkl should be load in build process
# for -lmkl when load libtorch
# module load mkl

# if one want's to include deepmd, your system gcc version should be >= 11.3.0 for glibc requirements

cmake --build $BUILD_DIR -j `nproc` 
cmake --install $BUILD_DIR 2>/dev/null

# generate abacus_env.sh
cat << EOF > "${TOOL}/abacus_env.sh"
#!/bin/bash
source$INSTALL_DIR/setup
export PATH="${PREFIX}/bin":\${PATH}
EOF

# generate information
cat << EOF
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source${TOOL}/abacus_env.sh first !
"""
EOF
通过打开相关注释，在cmake -B部分添加相关CUDA部分，即可在编译ABACUS时加入GPU支持选项。同时，如果使用了GPU版ELPA，需要将ELPA的目录的子目录修改为nvidia。在不使用cuSolverMP的情况下，打开-DUSE_CUDA=ON即可。针对某服务器，此时完整的编译脚本如下：#!/bin/bash
#SBATCH -J build
#SBATCH -N 1
#SBATCH -n 16
#SBATCH -o install.log
#SBATCH -e install.err
# JamesMisaka in 2025.03.09

# Build ABACUS by gnu-toolchain

# module load openmpi
module load GCC/11.1.0 CUDA/11.6

ABACUS_DIR=..
TOOL=$(pwd)
INSTALL_DIR=$TOOL/install
source$INSTALL_DIR/setup
cd$ABACUS_DIR
ABACUS_DIR=$(pwd)

BUILD_DIR=build_abacus_gnu
rm -rf $BUILD_DIR

PREFIX=$ABACUS_DIR
LAPACK=$INSTALL_DIR/openblas-0.3.29/lib
SCALAPACK=$INSTALL_DIR/scalapack-2.2.2/lib
# ELPA=$INSTALL_DIR/elpa-2025.01.001/cpu
ELPA=$INSTALL_DIR/elpa-2025.01.001/nvidia # for gpu-lcao
FFTW3=$INSTALL_DIR/fftw-3.3.10
CEREAL=$INSTALL_DIR/cereal-master/include/cereal
LIBXC=$INSTALL_DIR/libxc-7.0.0
RAPIDJSON=$INSTALL_DIR/rapidjson-master/
LIBRI=$INSTALL_DIR/LibRI-0.2.1.0
LIBCOMM=$INSTALL_DIR/LibComm-master
# LIBTORCH=$INSTALL_DIR/libtorch-2.1.2/share/cmake/Torch
# LIBNPY=$INSTALL_DIR/libnpy-1.0.1/include
# DEEPMD=$HOME/apps/anaconda3/envs/deepmd # v3.0 might have problem

cmake -B $BUILD_DIR -DCMAKE_INSTALL_PREFIX=$PREFIX \
        -DCMAKE_CXX_COMPILER=g++ \
        -DMPI_CXX_COMPILER=mpicxx \
        -DLAPACK_DIR=$LAPACK \
        -DSCALAPACK_DIR=$SCALAPACK \
        -DELPA_DIR=$ELPA \
        -DFFTW3_DIR=$FFTW3 \
        -DCEREAL_INCLUDE_DIR=$CEREAL \
        -DLibxc_DIR=$LIBXC \
        -DENABLE_LCAO=ON \
        -DENABLE_LIBXC=ON \
        -DUSE_OPENMP=ON \
        -DUSE_ELPA=ON \
        -DENABLE_RAPIDJSON=ON \
        -DRapidJSON_DIR=$RAPIDJSON \
         -DUSE_CUDA=ON \
         | tee install.log
#         -DENABLE_CUSOLVERMP=ON \
#         -DCAL_CUSOLVERMP_PATH=$HPCSDK/math_libs/11.8/lib64 \
#         -DENABLE_DEEPKS=1 \
#         -DTorch_DIR=$LIBTORCH \
#         -Dlibnpy_INCLUDE_DIR=$LIBNPY \
#         -DENABLE_LIBRI=ON \
#         -DLIBRI_DIR=$LIBRI \
#         -DLIBCOMM_DIR=$LIBCOMM \
#             -DDeePMD_DIR=$DEEPMD \

# # add mkl env for libtorch to link
# if one want to install libtorch, mkl should be load in build process
# for -lmkl when load libtorch
# module load mkl

# if one want's to include deepmd, your system gcc version should be >= 11.3.0 for glibc requirements

cmake --build $BUILD_DIR -j `nproc` 
cmake --install $BUILD_DIR 2>/dev/null

# generate abacus_env.sh
cat << EOF > "${TOOL}/abacus_env.sh"
#!/bin/bash
module load GCC/11.1.0 CUDA/11.6 
source$INSTALL_DIR/setup
export PATH="${PREFIX}/bin":\${PATH}
EOF

# generate information
cat << EOF
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source${TOOL}/abacus_env.sh first !
"""
EOF
在该服务器上，GCC和CUDA的环境变量是通过module load方式导入的。在没有module包管理器的服务器上，你可以通过export CUDA_PATH=/usr/local/cuda这一直接指定CUDA_PATH环境变量的形式导入CUDA环境。你也可以通过-DCMAKE_CUDA_COMPILER=${path to cuda toolkit}/bin/nvcc在编译ABACUS时，显式指定CUDA nvcc的位置。编译输出示例如下：-- The CXX compiler identification is GNU 11.1.0
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
-- Check for working CXX compiler: /opt/compiler/gcc-11.1.0/bin/g++ - skipped
-- Detecting CXX compile features
-- Detecting CXX compile features - done
-- RapidJSON found. Headers: 
-- Found Git: /usr/bin/git (found version "2.26.0")
-- Found git: attempting to get commit info...
-- Current commit hash: 1be7425f0
-- Last commit date: Tue Apr 1 10:55:07 2025 +0000
-- Found Cereal: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/cereal-master/include/cereal
-- Found PkgConfig: /usr/bin/pkg-config (found version "1.6.3")
-- Found ELPA: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/elpa-2025.01.001/nvidia/lib/libelpa_openmp.so
-- Performing Test ELPA_VERSION_SATISFIES
-- Performing Test ELPA_VERSION_SATISFIES - Success
-- Found MPI_CXX: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/lib/libmpi.so (found version "3.1")
-- Found MPI: TRUE (found version "3.1")
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD - Failed
-- Looking for pthread_create in pthreads
-- Looking for pthread_create in pthreads - not found
-- Looking for pthread_create in pthread
-- Looking for pthread_create in pthread - found
-- Found Threads: TRUE
-- Found OpenMP_CXX: -fopenmp (found version "4.5")
-- Found OpenMP: TRUE (found version "4.5")
-- Looking for a CUDA compiler
-- Looking for a CUDA compiler - /usr/local/cuda-11.6/bin/nvcc
-- Found CUDAToolkit: /usr/local/cuda-11.6/targets/x86_64-linux/include (found version "11.6.124")
-- The CUDA compiler identification is NVIDIA 11.6.124 with host compiler GNU 11.1.0
-- Detecting CUDA compiler ABI info
-- Detecting CUDA compiler ABI info - done
-- Check for working CUDA compiler: /usr/local/cuda-11.6/bin/nvcc - skipped
-- Detecting CUDA compile features
-- Detecting CUDA compile features - done
-- Found FFTW3: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/fftw-3.3.10/lib/libfftw3_omp.so
-- Looking for sgemm_
-- Looking for sgemm_ - not found
-- Looking for sgemm_
-- Looking for sgemm_ - found
-- Found BLAS: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openblas-0.3.29/lib/libopenblas.so
-- Looking for cheev_
-- Looking for cheev_ - found
-- Found LAPACK: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openblas-0.3.29/lib/libopenblas.so;-lpthread;-lm;-ldl
CMake Warning (dev) at CMakeLists.txt:439 (find_package):
  Policy CMP0144 is not set: find_package uses upper-case <PACKAGENAME>_ROOT
  variables.  Run "cmake --help-policy CMP0144"for policy details.  Use the
  cmake_policy command to set the policy and suppress this warning.

  Environment variable SCALAPACK_ROOT is set to:

    /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/scalapack-2.2.2

  For compatibility, find_package is ignoring the variable, but code in a
  .cmake module might still use it.
This warning is for project developers.  Use -Wno-dev to suppress it.

-- Found ScaLAPACK: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/scalapack-2.2.2/lib/libscalapack.so
-- Checking for one of the modules 'libxc'
-- Found Libxc: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/libxc-7.0.0/lib/libxc.so
-- Found Libxc: version 7.0.0
-- Configuring done (8.9s)
-- Generating done (0.2s)
-- Build files have been written to: /home/mps/apps/abacus/abacus-3.10.0/build_abacus_gnu
[  0%] Building CXX object source/module_hamilt_lcao/module_tddft/CMakeFiles/tddft.dir/evolve_psi.cpp.o
···
···
···
-- Install configuration: ""
-- Installing: /home/mikoto/abacus-develop/bin/abacus
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source /home/mikoto/abacus-develop/toolchain/abacus_env.sh first !
在source abacus_env.sh后通过abacus --version检查abacus编译正常，即可使用GPU加速的ABACUS了。当然，ABACUS的多卡加速计算需要在mpirun的使用上下一些功夫，这就是具体案例具体分析的问题了。注：对于PW基组ABACUS的多卡加速而言，如果你确信你的MPI支持CUDA Aware，可以加入-DUSE_CUDA_MPI=ON编译选项。相关内容可参照ABACUS文档中Build with CUDA support部分。基于Intel Toolchain也是可以编译GPU加速的ABACUS的，但不能使用icpx等基于LLVM的Intel最新编译器，并且在GPU加速计算上的效果一般不会比GNU Toolchain的效果好。同时，针对LTS版本ABACUS，使用GPU加速LCAO计算时，单卡一般采用cusolver做为ks_solver，多卡并行场景一般采用elpa作为ks_solver，故不使用cusolvermp及相关依赖库是可以的，并且会省很多功夫。并且在实践中，我们发现双卡，四卡等少量卡数并行场景下，也可以采用cusolver作为ks_solver，其效率有时甚至会比cusolvermp和elpa还要高，也欢迎大家尝试。并且，大家可能发现编译ABACUS时不需要指定GPU架构数值，这是因为ABACUS的CMakefile中内置了对60, 70, 75, 80, 86, 89等GPU架构支持的ABACUS编译信息。用户可以通过-DCMAKE_CUDA_ARCHITECTURES来指定特定的GPU架构信息进行编译。2.包含cusolvermp此时，build_abacus_gnu.sh脚本中，除了CUDA相关选项之外，还要加入cusolvermp相关的选项。-DUSE_CUDA=ON \
-DENABLE_CUSOLVERMP=ON \
-D CAL_CUSOLVERMP_PATH=/path/to/your/cusolvermp/lib
注意，cmake -B代表的是原本应该在一行里的一整个编译设置命令，反斜杠分行代表与下面一行的命令连成一句话，所以反斜杠之间不能有任何注释打断，反斜杠后面也不能有空格。一般来说，cuSolverMP及其相关依赖环境是通过NVIDIA HPC_SDK部署的，所以你在安装cusolvermp支持的ABACUS时，需要正确加载HPC_SDK环境，一般来说，HPC_SDK安装包里会提供相应的modulefile，供你基于module包管理器加载环境。在某A100服务器上，基于CUDA，GPU-ELPA和HPC_SDK的cuSolverMP安装GPU支持的ABACUS最终的build_abacus_gcc.sh脚本如下：#!/bin/bash
#SBATCH -J build
#SBATCH -N 1
#SBATCH -n 16
#SBATCH -o install.log
#SBATCH -e install.err
# JamesMisaka in 2025.03.09

# Build ABACUS by gnu-toolchain

# module load openmpi
module load GCC/11.1.0 CUDA/11.6 nvhpc

ABACUS_DIR=..
TOOL=$(pwd)
INSTALL_DIR=$TOOL/install
source$INSTALL_DIR/setup
cd$ABACUS_DIR
ABACUS_DIR=$(pwd)

BUILD_DIR=build_abacus_gnu
rm -rf $BUILD_DIR

PREFIX=$ABACUS_DIR
LAPACK=$INSTALL_DIR/openblas-0.3.29/lib
SCALAPACK=$INSTALL_DIR/scalapack-2.2.2/lib
# ELPA=$INSTALL_DIR/elpa-2025.01.001/cpu
ELPA=$INSTALL_DIR/elpa-2025.01.001/nvidia # for gpu-lcao
FFTW3=$INSTALL_DIR/fftw-3.3.10
CEREAL=$INSTALL_DIR/cereal-master/include/cereal
LIBXC=$INSTALL_DIR/libxc-7.0.0
RAPIDJSON=$INSTALL_DIR/rapidjson-master/
LIBRI=$INSTALL_DIR/LibRI-0.2.1.0
LIBCOMM=$INSTALL_DIR/LibComm-master
# LIBTORCH=$INSTALL_DIR/libtorch-2.1.2/share/cmake/Torch
# LIBNPY=$INSTALL_DIR/libnpy-1.0.1/include
# DEEPMD=$HOME/apps/anaconda3/envs/deepmd # v3.0 might have problem

HPCSDK=$HOME/apps/hpc_sdk/Linux_x86_64/2025
export LD_LIBRARY_PATH="$HPCSDK/comm_libs/12.6/hpcx/latest/ucc/lib":$LD_LIBRARY_PATH
export LD_LIBRARY_PATH="$HPCSDK/comm_libs/12.6/hpcx/latest/ucx/lib":$LD_LIBRARY_PATH

cmake -B $BUILD_DIR -DCMAKE_INSTALL_PREFIX=$PREFIX \
        -DCMAKE_CXX_COMPILER=g++ \
        -DMPI_CXX_COMPILER=mpicxx \
        -DLAPACK_DIR=$LAPACK \
        -DSCALAPACK_DIR=$SCALAPACK \
        -DELPA_DIR=$ELPA \
        -DFFTW3_DIR=$FFTW3 \
        -DCEREAL_INCLUDE_DIR=$CEREAL \
        -DLibxc_DIR=$LIBXC \
        -DENABLE_LCAO=ON \
        -DENABLE_LIBXC=ON \
        -DUSE_OPENMP=ON \
        -DUSE_ELPA=ON \
        -DENABLE_RAPIDJSON=ON \
        -DRapidJSON_DIR=$RAPIDJSON \
         -DUSE_CUDA=ON \
         -DENABLE_CUSOLVERMP=ON \
         -DCAL_CUSOLVERMP_PATH=$HPCSDK/math_libs/11.8/lib64 \
         | tee install.log
#         -DENABLE_DEEPKS=1 \
#         -DTorch_DIR=$LIBTORCH \
#         -Dlibnpy_INCLUDE_DIR=$LIBNPY \
#         -DENABLE_LIBRI=ON \
#         -DLIBRI_DIR=$LIBRI \
#         -DLIBCOMM_DIR=$LIBCOMM \
#             -DDeePMD_DIR=$DEEPMD \

# # add mkl env for libtorch to link
# if one want to install libtorch, mkl should be load in build process
# for -lmkl when load libtorch
# module load mkl

# if one want's to include deepmd, your system gcc version should be >= 11.3.0 for glibc requirements

cmake --build $BUILD_DIR -j `nproc` 
cmake --install $BUILD_DIR 2>/dev/null

# generate abacus_env.sh
cat << EOF > "${TOOL}/abacus_env.sh"
#!/bin/bash
module load GCC/11.1.0 CUDA/11.6 nvhpc
export HPCSDK=$HOME/apps/hpc_sdk/Linux_x86_64/2025
export LD_LIBRARY_PATH="$HPCSDK/comm_libs/12.6/hpcx/latest/ucc/lib":\$LD_LIBRARY_PATH
export LD_LIBRARY_PATH="$HPCSDK/comm_libs/12.6/hpcx/latest/ucx/lib":\$LD_LIBRARY_PATH
source$INSTALL_DIR/setup
export PATH="${PREFIX}/bin":\${PATH}
EOF

# generate information
cat << EOF
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source${TOOL}/abacus_env.sh first !
"""
EOF
可以看到，为了在编译时使用cuSolverMP，该脚本中还特地通过module load的方式引入了nvhpc环境，并通过export的方式加入了cuSolverMP依赖的UCX，UCC的LD_LIBRARY_PATH环境变量。并且，编译完成之后生成的abacus_env.sh中也加入了相关的环境变量，确保source abacus_env.sh之后可以正常使用这个GPU加速的ABACUS。除了module load和export CUDA_PATH以外，你也可以通过-DCMAKE_CUDA_COMPILER=${path to cuda toolkit}/bin/nvcc在编译ABACUS时，显式指定CUDA nvcc的位置。编译输出示例如下：(base) [mps@GPU819 toolchain_gpu]$ ./build_abacus_gpu.sh 
-- The CXX compiler identification is GNU 11.1.0
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
-- Check for working CXX compiler: /opt/compiler/gcc-11.1.0/bin/g++ - skipped
-- Detecting CXX compile features
-- Detecting CXX compile features - done
-- RapidJSON found. Headers: 
-- Found Git: /usr/bin/git (found version "2.26.0")
-- Found git: attempting to get commit info...
-- Current commit hash: 1be7425f0
-- Last commit date: Tue Apr 1 10:55:07 2025 +0000
-- Found Cereal: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/cereal-master/include/cereal
-- Found PkgConfig: /usr/bin/pkg-config (found version "1.6.3")
-- Found ELPA: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/elpa-2025.01.001/nvidia/lib/libelpa_openmp.so
-- Performing Test ELPA_VERSION_SATISFIES
-- Performing Test ELPA_VERSION_SATISFIES - Success
-- Found MPI_CXX: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openmpi-5.0.7/lib/libmpi.so (found version "3.1")
-- Found MPI: TRUE (found version "3.1")
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD
-- Performing Test CMAKE_HAVE_LIBC_PTHREAD - Failed
-- Looking for pthread_create in pthreads
-- Looking for pthread_create in pthreads - not found
-- Looking for pthread_create in pthread
-- Looking for pthread_create in pthread - found
-- Found Threads: TRUE
-- Found OpenMP_CXX: -fopenmp (found version "4.5")
-- Found OpenMP: TRUE (found version "4.5")
-- Looking for a CUDA compiler
-- Looking for a CUDA compiler - /home/mps/apps/hpc_sdk/Linux_x86_64/25.1/compilers/bin/nvcc
-- Found CUDAToolkit: /home/mps/apps/hpc_sdk/Linux_x86_64/25.1/cuda/12.6/targets/x86_64-linux/include (found version "12.6.85")
-- The CUDA compiler identification is NVIDIA 12.6.85 with host compiler GNU 11.1.0
-- Detecting CUDA compiler ABI info
-- Detecting CUDA compiler ABI info - done
-- Check for working CUDA compiler: /home/mps/apps/hpc_sdk/Linux_x86_64/25.1/compilers/bin/nvcc - skipped
-- Detecting CUDA compile features
-- Detecting CUDA compile features - done
-- Found FFTW3: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/fftw-3.3.10/lib/libfftw3_omp.so
-- Looking for sgemm_
-- Looking for sgemm_ - not found
-- Looking for sgemm_
-- Looking for sgemm_ - found
-- Found BLAS: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openblas-0.3.29/lib/libopenblas.so
-- Looking for cheev_
-- Looking for cheev_ - found
-- Found LAPACK: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/openblas-0.3.29/lib/libopenblas.so;-lpthread;-lm;-ldl
CMake Warning (dev) at CMakeLists.txt:439 (find_package):
  Policy CMP0144 is not set: find_package uses upper-case <PACKAGENAME>_ROOT
  variables.  Run "cmake --help-policy CMP0144"for policy details.  Use the
  cmake_policy command to set the policy and suppress this warning.

  Environment variable SCALAPACK_ROOT is set to:

    /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/scalapack-2.2.2

  For compatibility, find_package is ignoring the variable, but code in a
  .cmake module might still use it.
This warning is for project developers.  Use -Wno-dev to suppress it.

-- Found ScaLAPACK: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/scalapack-2.2.2/lib/libscalapack.so
-- Checking for one of the modules 'libxc'
-- Found Libxc: /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/libxc-7.0.0/lib/libxc.so
-- Found Libxc: version 7.0.0
-- Configuring done (12.3s)
-- Generating done (0.3s)
-- Build files have been written to: /home/mps/apps/abacus/abacus-3.10.0/build_abacus_gnu
[  0%] Building CXX object source/CMakeFiles/driver.dir/driver.cpp.o
...
...
[100%] Built target gint
[100%] Building CXX object CMakeFiles/abacus.dir/source/main.cpp.o
[100%] Linking CXX executable abacus
/usr/bin/ld: warning: libcudart.so.11.0, needed by /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/elpa-2025.01.001/nvidia/lib/libelpa_openmp.so, may conflict with libcudart.so.12
/usr/bin/ld: warning: libcublas.so.11, needed by /home/mps/apps/abacus/toolchain_used/toolchain_gpu/install/elpa-2025.01.001/nvidia/lib/libelpa_openmp.so, may conflict with libcublas.so.12
[100%] Built target abacus
-- Install configuration: ""
-- Installing: /home/mps/apps/abacus/3.10.0-cuda116/bin/abacus
========================== usage =========================
Done!
To use the installed ABACUS version
You need to source /home/mps/apps/abacus/toolchain_used/toolchain_gpu/abacus_env.sh first !
可以发现此时的CUDA compiler路径指向nvhpc内部的路径，这正是加载了HPC_SDK环境的结果。05 总结本教程是 ABACUS 用户教程的一部分，也是ABACUS安装系列的第五个教程，讲解了使用 Toolchain 编译支持使用 NVIDIA-GPU 异构化加速的 ABACUS 的方法。同时，其他 ABACUS 相关教程也在陆续上线中，欢迎大家持续关注原子算筹公众号文章！谢谢大家观看！如果你有任何问题，欢迎联系我们！联系我们扫码关注“ABACUS”

---

*Source: https://mp.weixin.qq.com/s/YekI3LXy7vuTN36ut5M6Rg*
