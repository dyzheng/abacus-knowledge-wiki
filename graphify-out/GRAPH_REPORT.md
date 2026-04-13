# Graph Report - .  (2026-04-13)

## Corpus Check
- 25 files · ~0 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 373 nodes · 708 edges · 18 communities detected
- Extraction: 51% EXTRACTED · 49% INFERRED · 0% AMBIGUOUS · INFERRED: 346 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## God Nodes (most connected - your core abstractions)
1. `TestResult` - 29 edges
2. `TestLayer` - 29 edges
3. `TestContext` - 27 edges
4. `QualityTests` - 26 edges
5. `AgentKnowledgeVerifier` - 22 edges
6. `WikiIndex` - 20 edges
7. `WikiLinkParser` - 20 edges
8. `CouplingChecker` - 19 edges
9. `IncrementalCompiler` - 19 edges
10. `ConsistencyTests` - 17 edges

## Surprising Connections (you probably didn't know these)
- `知识点耦合关系校验。  校验： - 参数-模块依赖一致性 - 页面间引用关系完整性 - 知识图谱连通性` --uses--> `WikiLinkParser`  [INFERRED]
  tests/helpers/coupling_checker.py → tests/helpers/wiki_link_parser.py
- `pytest configuration and fixtures.` --uses--> `TestContext`  [INFERRED]
  tests/conftest.py → tests/protocols.py
- `pytest configuration and fixtures.` --uses--> `WikiLinkParser`  [INFERRED]
  tests/conftest.py → tests/helpers/wiki_link_parser.py
- `All markdown files in wiki directory.` --uses--> `TestContext`  [INFERRED]
  tests/conftest.py → tests/protocols.py
- `All markdown files in wiki directory.` --uses--> `WikiLinkParser`  [INFERRED]
  tests/conftest.py → tests/helpers/wiki_link_parser.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.07
Nodes (28): AgentKnowledgeVerifier, BatchResult, Claim, create_agent_verifier(), DeepResult, get_test_reports_dir(), Agent L5 知识一致性验证器。  验证逻辑： 1. 抽样 - 优先 EXTRACTED 置信度页面 2. 批量比对 - 快速扫描，粗粒度评分 3. 深度比, 保存报告到临时文件夹          Args:             output_dir: 输出目录（建议使用 .test_reports/） (+20 more)

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (18): L1: Structure Tests - File format compliance.  Tests run: <5 seconds, zero token, pytest wrapper for L1 tests., structure_layer(), StructureTests, TestL1Structure, build_wiki_index(), Wiki 文件索引管理  用于 L1 结构测试的链接解析，通过索引表验证链接有效性。, Wiki 文件索引      索引结构: {代号: 路径}     - 短代号: 文件名（如 "ecutwfc"）     - 全路径代号: 相对路径（如 "c (+10 more)

### Community 2 - "Community 2"
Cohesion: 0.1
Nodes (15): ABC, execute_layer(), Unified protocol interface for CI testing layers.  Each test layer implements Te, Test execution result., Base class for test layers., Execute a test layer with lifecycle hooks., run(), Severity (+7 more)

### Community 3 - "Community 3"
Cohesion: 0.1
Nodes (15): ParameterDef, Regex-based C++ parameter extraction from ABACUS source., Parameter definition from source., Parse ABACUS C++ source for parameter definitions., Extract parameter definitions from source file., Extract all parameters from source directory., Get parameters documented in wiki., Compare source parameters with wiki documentation. (+7 more)

### Community 4 - "Community 4"
Cohesion: 0.15
Nodes (8): CouplingChecker, CouplingIssue, 知识点耦合关系校验。  校验： - 参数-模块依赖一致性 - 页面间引用关系完整性 - 知识图谱连通性, consistency_layer(), ConsistencyTests, L2: Consistency Tests - Page relationship validity.  Tests run: <10 seconds, zer, pytest wrapper for L2 tests., TestL2Consistency

### Community 5 - "Community 5"
Cohesion: 0.14
Nodes (10): api_key(), ClaimCache, create_verifier_for_agent(), from_file(), LLMConfig, LLMProvider, LLMVerifier, L5 LLM 配置框架。  定义 LLM 测试的配置接口，支持： - model 选择 - sample_rate 抽样率 - cache 缓存策略 - cos (+2 more)

### Community 6 - "Community 6"
Cohesion: 0.18
Nodes (5): CompileResult, FileChange, IncrementalCompiler, main(), # TODO: 实现文档编译

### Community 7 - "Community 7"
Cohesion: 0.12
Nodes (12): ConfidenceLevel, Enum, Confidence, get_transformation_path(), PhysicalQuantityQuery, query_charge_density(), 根据查询和上下文消歧                  消歧规则：         - 如果查询包含 "SCF 收敛" → 优先返回 in/out, 查询电荷密度状态          Args:         query: 查询字符串         context: 上下文信息，如 {'topic': (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.11
Nodes (12): GitStatus, GitUtils, Git operations wrapper for drift detection., Git repository status., Git operations wrapper., Run git command and return output., Get current git status., Get git status for a submodule. (+4 more)

### Community 9 - "Community 9"
Cohesion: 0.18
Nodes (6): LintIssue, LintReport, main(), 检查 Cross-reference 有效性, 解析所有 Cross-references, WikiLinter

### Community 10 - "Community 10"
Cohesion: 0.15
Nodes (8): KnowledgeWiki, 获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co, 获取最佳实践                  Args:             calc_type: 计算类型（如 relax, scf, band）, ABACUS Knowledge Wiki 客户端          用于查询和更新知识库, 初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径, 查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）, 获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）, WikiPage

### Community 11 - "Community 11"
Cohesion: 0.32
Nodes (3): LintIssue, main(), WikiLinter

### Community 12 - "Community 12"
Cohesion: 0.32
Nodes (3): IndexBuilder, main(), PageMetadata

### Community 13 - "Community 13"
Cohesion: 0.2
Nodes (3): pytest configuration and fixtures., All markdown files in wiki directory., wiki_files()

### Community 14 - "Community 14"
Cohesion: 0.48
Nodes (6): generate_charge_density_states(), generate_iteration_edge(), generate_transformation_edges_v2(), get_stage_description(), main(), 生成迭代边：rho_symm → 下一轮 rho_in

### Community 15 - "Community 15"
Cohesion: 0.52
Nodes (6): find_function_in_ast(), find_source_file_nodes(), generate_transformation_edges(), load_ast_data(), load_config(), main()

### Community 16 - "Community 16"
Cohesion: 1.0
Nodes (1): Helper modules for CI testing.

### Community 17 - "Community 17"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **48 isolated node(s):** `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）`, `获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）`, `获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co` (+43 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 16`** (2 nodes): `__init__.py`, `Helper modules for CI testing.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 17`** (2 nodes): `run_all.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TestContext` connect `Community 0` to `Community 1`, `Community 2`, `Community 3`, `Community 4`, `Community 13`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Why does `TestLayer` connect `Community 2` to `Community 0`, `Community 1`, `Community 3`, `Community 4`?**
  _High betweenness centrality (0.109) - this node is a cross-community bridge._
- **Why does `TestResult` connect `Community 2` to `Community 0`, `Community 1`, `Community 3`, `Community 4`?**
  _High betweenness centrality (0.109) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `TestResult` (e.g. with `ConsistencyTests` and `TestL2Consistency`) actually correct?**
  _`TestResult` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 23 inferred relationships involving `TestLayer` (e.g. with `ConsistencyTests` and `TestL2Consistency`) actually correct?**
  _`TestLayer` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `TestContext` (e.g. with `pytest configuration and fixtures.` and `All markdown files in wiki directory.`) actually correct?**
  _`TestContext` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 12 inferred relationships involving `QualityTests` (e.g. with `.test_completeness()` and `.test_golden_qa_structure()`) actually correct?**
  _`QualityTests` has 12 INFERRED edges - model-reasoned connections that need verification._