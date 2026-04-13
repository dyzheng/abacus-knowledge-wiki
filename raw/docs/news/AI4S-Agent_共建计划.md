# AI4S-Agent 共建计划

> **日期**: 2025/06/31
> **作者**: 北京科学智能研究
> **来源**: https://mp.weixin.qq.com/s/Bq_Z0yhHOoMA4MxB78XG_g
> **提取日期**: 2026-04-13

---

本文档说明当前（2025/6/12）如何在本地的Linux环境（含WSL）中安装ABACUS agent和Google ADK，启动后如何运行一个简单的ABACUS计算。
要求：本地安装好conda和ABACUS（推荐安装v3.10 LTS版）
01 
本地环境体验ABACUS-agent-tools教程本地安装和启动创建并激活环境
conda create -n abacus-agent python=3.11conda activate abacus-agent
安装MCP，Google ADK，Litellm和science-agent-sdk
pip install mcp google-adk litellm science-agent-sdk
安装abacus-agent
git clone -b develop https://github.com/deepmodeling/ABACUS-agent-tools/cd abacus-agentpip install .
安装abacus-test
cd ..git clone -b develop https://github.com/pxlxingliang/abacus-test.gitcd abacus-testpip install .
如果没有安装ABACUS，可以使用conda安装：
conda install abacus "libblas=*=*mkl" mpich -c conda-forge
设置ABACUS agent tools所需的环境变量
在启动abacusagent之前，需要在配置文件中设置一些环境变量。该文件位于.abacusagent/env.json，如果没有该文件，可直接创建。
在本地运行ABACUS agent、Google ADK并进行ABACUS计算时，推荐至少设置如下环境变量：ABACUSAGENT_WORK_PATH、ABACUS_COMMAND、ABACUS_PP_PARH、ABACUS_ORB_PATH。添加环境变量只需在env.json中添加即可。
推荐使用APNS-v1中的efficiency轨道和赝势。
{    "_comments": {        "ABACUS_WORK_PATH": "The working directory for AbacusAgent, where all temporary files will be stored.",        "ABACUS_SUBMIT_TYPE": "The type of submission for ABACUS, can be local or bohrium.",        "ABACUSAGENT_HOST": "The host address for the AbacusAgent server.",        "ABACUSAGENT_PORT": "The port number for the AbacusAgent server.",        "ABACUSAGENT_MODEL": "The model to use for AbacusAgent, can be 'fastmcp', 'test', or 'dp'.",        "BOHRIUM_USERNAME": "The username for Bohrium.",        "BOHRIUM_PASSWORD": "The password for Bohrium.",        "BOHRIUM_PROJECT_ID": "The project ID for Bohrium.",        "BOHRIUM_ABACUS_IMAGE": "The image for Abacus on Bohrium.",        "BOHRIUM_ABACUS_MACHINE": "The machine type for Abacus on Bohrium.",        "BOHRIUM_ABACUS_COMMAND": "The command to run Abacus on Bohrium",        "ABACUS_COMMAND": "The command to execute Abacus on local machine.",        "ABACUS_PP_PATH": "The path to the pseudopotential library for Abacus.",        "ABACUS_ORB_PATH": "The path to the orbital library for Abacus.",        "_comments": "This dictionary contains the default environment variables for AbacusAgent."    }}
启动abacusagent（或者后台启动）
# 前台启动abacusagent# 后台启动nohup abacusagent &
默认使用的端口为50001，MCP server的地址为localhost。可使用abacusagent -h查看如何更换MCP后端、运行MCP server的IP地址和端口。
如果上一步骤不是后台启动，接下来新开一个终端，并加载上一个终端的python环境
准备被Google ADK使用的agent.py
mkdir my_agents && cd my_agentsmkdir abacus_agent && cd abacus_agent
创建agent.py并填写如下内容
import osfrom google.adk.agents import Agentfrom google.adk.models.lite_llm import LiteLlmfrom google.adk.tools.mcp_tool import MCPToolsetfrom google.adk.tools.mcp_tool.mcp_toolset import SseServerParamsfrom dp.agent.adapter.adk import CalculationMCPToolset# 在这里设置你使用的LLM所需的环境变量及自己使用的API keyos.environ['DEEPSEEK_API_KEY'] = ""model = LiteLlm(model='deepseek/deepseek-chat')instruction = """You are an expert in materials science and computational chemistry. "                "Help users perform ABACUS including single point calculation, structure optimization, molecular dynamics and property calculations. "                "The website of ABACUS documentation is at https://abacus.deepmodeling.com/en/latest/, please read it if necessary."                 "Use default parameters if the users do not mention, but let users confirm them before submission. "                "Always verify the input parameters to users and provide clear explanations of results."                "The LCAO basis is prefered."              """# 按照启动abacusagent时使用的端口修改这里的urltoolset = CalculationMCPToolset(    connection_params=SseServerParams(        url="http://localhost:50001/sse",    ))root_agent = Agent(    name="Abacus_agent",    model=model,    instruction=instruction,    tools=[toolset])
说明：
1. 需要一个LLM的API key并导入环境变量。示例中给出了使用Deepseek的API的方法，在第9行填写API key即可。使用其它LLM请查询需要导入的环境变量，并修改14行
2. 第12行给出了给LLM的提示词，可适当修改，以让LLM有更好的表现
3. 第23行中网址的端口需要与abacusagent启动时使用的端口相同
启动Google ADK
编写好agent.py后，在本地启动Google ADK
cd ..adk web
如果端口被占用，可修改端口：adk web --port 8001

浏览器访问给出的网址，即可开始对话。使用中文或英文对话均可。
下面是一个对水分子做relax计算，并给出优化后O-H键键长和H-O-H键键角的例子。
H2O1.010.00000000    0.00000000    0.00000000 0.00000000   10.00000000    0.00000000 0.00000000    0.00000000   10.00000000  O  H  1  2Cartesian4.89025267    4.76510552    4.317458695.79758521    5.07855692    4.307666114.34283524    5.35177489    3.79043572

添加自己编写的工具函数
目前可以在src/abacusagent/modules中添加自己编写的函数，使用装饰器@mcp.tool()即可。需要重启abacusagent和adk。
02 贡献案例计算功能案例——Bader电荷计算为实现Bader电荷计算，需要搭建如下工具函数：
根据给定ABACUS输入文件，计算电荷密度
将不同自旋成分输出电荷密度合并为一个文件
利用合并的文件进行Bader电荷分析，输出结果
因此创建文件bader.py，放置于src/abacusagent/modules/目录下，在文件中构建如下函数：
from abacusagent.init_mcp import mcp@mcp.tool() # important! to make this function visible to Agentdef calculate_charge_densities_with_abacus(    abacus: str,    jobdir: str) -> Optional[List[str]]:    """    calculate the charge densities (of different spin channels, if calculation    is polarized) within given prepared ABACUS job directory    Parameters:    abacus (str): Path to the abacus executable.    jobdir (str): Directory where the job files are located.
    Returns:    list: List of file names for the charge density cube files.    """@mcp.tool() # important! to make this function visible to Agentdef merge_charge_densities_of_different_spin(    cube_manipulator: str,    fcube: List[str]) -> str:    """    merge the charge densities of different spin channels into one file    Parameters:    cube_manipulator (str): Path to the cube manipulator executable.    fcube (list): List of file names for the cube files to be manipulated.
    Returns:    str: Output cube file path.    """@mcp.tool() # important! to make this function visible to Agentdef calculate_bader_charges(    bader: str,    fcube: str) -> List[str]:    """    Calculate Bader charges using the bader executable.    Parameters:    bader (str): Path to the bader executable.    fcube (str): Path to the cube file containing charge density.
    Returns:    list: A list of file names generated by the Bader analysis.    """
另为自动识别是否是自旋极化计算，以及输入输出文件的读取，实现若干工具函数。将上述主要期望Agent调用函数使用mcp_tool()装饰器进行装饰，即可实现Agent的调用。
算例贡献案例——NiO带隙
为了实现根据请求计算的材料自动从数据库中选取案例，编写了一个ABACUS-agent-tools中的工具函数，存放于src/abacusagent/modules/abacus.py中：
@mcp.tool()def abacus_prepare_example_material(    chemical_formula: Literal['NiO'] = 'NiO'    ) -> TypedDict("results", {"job_path": str, 'description': str}):    """    Prepare input files for ABACUS from given examples. Should only be used if the completely same material are requested to calculate.
    Currently examples are listed here:        - NiO: A typical antiferromagnetic material. The provided example calculate the band gap of NiO with PBE+U and the U for Ni 3d is 5 eV.    Args:        chemical_formula: The chemical formula of the material. Should be among provided examples.    Returns:        A dictionary contains the job path, with input files generated according to provided examples and original description in the example.    """    example_database_path = Path(__file__).resolve().parent / "example_data"    with open(example_database_path / f"{chemical_formula}.json") as fin:        job_info = json.load(fin)    input, stru = job_info['input'], job_info['stru']    current_time = time.strftime("%Y%m%d%H%M%S")    job_work_dir = Path(f"{os.environ['ABACUSAGENT_WORK_PATH']}") / f"{chemical_formula}-{current_time}"    temp_stru_file_path = f'/tmp/{chemical_formula}-{current_time}'    with open(temp_stru_file_path, "w") as fout:        for lines in stru:            fout.write(lines + "\n")    fout.close()    _, job_path = PrepInput(        files=temp_stru_file_path,        filetype="abacus/stru",        jobtype='scf',        lcao=True    ).run()    job_path = Path(job_path[0])    WriteInput(input, job_path / "INPUT")    os.remove(temp_stru_file_path)    shutil.move(job_path, job_work_dir)    return {'job_path': str(job_work_dir.absolute()),            'description': job_info['description']}
例如，在准备如下的NiO能隙计算案例（保存于src/abacusagent/modules/example_data/NiO.json）后，Agent即可发现数据库中已经保存了NiO能隙的案例，并自动读取数据库，准备ABACUS计算文件。
{        "description": "This example is calculating the band gap of NiO using APNS-v1 pseudopotential and orbital bundle. This material is a typical magnetic material. The magnetic moment of Ni atoms are in antiferromangetics form. The band gap are calculated using PBE+U with Ueff= 7 eV for Ni 3d orbital.",        "input": {            "suffix": "NiO",            "ntype": 2,            "calculation": "scf",            "ecutwfc": 100,            "scf_thr": 1e-07,            "scf_nmax": 200,            "smearing_method": "gaussian",            "smearing_sigma": 0.01,            "mixing_type": "broyden",            "mixing_beta": 0.2,            "mixing_gg0": 1.5,            "ks_solver": "genelpa",            "basis_type": "lcao",            "gamma_only": 0,            "symmetry": 1,            "nspin": 2,            "dft_plus_u": 1,            "orbital_corr": "2    -1",            "hubbard_u": "7.0  0.0",            "out_mul": 1,            "out_bandgap": 1,            "kspacing": 0.1        },        "stru": [            "ATOMIC_SPECIES",            "Ni  58.6934 Ni_ONCV_PBE-1.2.upf upf201",            "O  15.9994 O.upf upf201",            "NUMERICAL_ORBITAL",            "Ni_gga_8au_100Ry_4s2p2d1f.orb",            "O_gga_6au_100Ry_2s2p1d.orb",            "LATTICE_CONSTANT",            "1.8897260000",            "LATTICE_VECTORS",            "4.1632639461        2.0729584133        2.0729584133",            "2.0729584133        4.1632639461        2.0729584133",            "2.0729584133        2.0729584133        4.1632639461",            "ATOMIC_POSITIONS",            "Direct",            "Ni #label",            "0.0000   #magnetism",            "2 #number of atoms",            "0.0000000000        0.0000000000        0.0000000000 m 1 1 1 mag  1.3047",            "0.5000000000        0.5000000000        0.5000000000 m 1 1 1 mag -1.3047",            "O #label",            "0.0000   #magnetism",            "2 #number of atoms",            "0.2500000000        0.2500000000        0.2500000000 m 1 1 1 mag -0.0000",            "0.7500000000        0.7500000000        0.7500000000 m 1 1 1 mag -0.0000"        ],        "pp": "APNS-v1",        "orb": "APNS-v1"    }

后续的进一步开发希望实现模糊匹配，从数据库中选取与希望进行的计算最接近的案例，自动准备输入文件。
Bader电荷计算案例演示
bader.py中另创建了工作流的驱动函数（driver），命名为calculate：
@mcp.tool()def calculate(    jobdir: str,    abacus: str,    cube_manipulator: str,    bader: str) -> List[float]:    """    Calculate Bader charges for a given job directory, with ABACUS as    the dft software to calculate the charge density, and then postprocess    the charge density with the cube manipulator and Bader analysis.
    Parameters:    jobdir (str): Directory where the job files are located.    abacus (str): Path to the abacus executable.    cube_manipulator (str): Path to the cube manipulator executable.    bader (str): Path to the bader executable.
    Returns:    list: A list of Bader charges.    """
因此如果正确书写prompt，则可以直接得到Bader电荷的数值，Agent将自动进行ABACUS计算，cube文件处理和Bader后处理操作：

‍‍‍
- End -（如需转载图文请与公众号后台联系）关于AISI北京科学智能研究院（AI for Science Institute,Beijing，以下简称AISI）成立于2021年9月，致力于将人工智能技术与科学研究相结合，加速不同科学领域的发展和突破，推动科学研究范式的革新，建设引领世界的「AI for Science」基础设施体系。AISI的研究人员来自国内外顶尖高校、科研机构和科技企业，共同聚焦物理建模、数值算法、人工智能、高性能计算等交叉领域的核心问题。AISI致力于创造思想碰撞的学术环境，鼓励自由探索和跨界合作，共同探索人工智能与科学研究结合的新可能。如何加入北京科学智能研究院北京科学智能研究院多岗位热招进行中，加入我们，奔赴AI for Science新未来！岗位详情请点击：加入我们，推动AI for Science迈向新征程
期待优秀的你加入！

---

*Source: https://mp.weixin.qq.com/s/Bq_Z0yhHOoMA4MxB78XG_g*
