# Graph Report - .  (2026-04-13)

## Corpus Check
- 27 files · ~0 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 388 nodes · 726 edges · 19 communities detected
- Extraction: 52% EXTRACTED · 48% INFERRED · 0% AMBIGUOUS · INFERRED: 351 edges (avg confidence: 0.5)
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
- `pytest configuration and fixtures.` --uses--> `TestContext`  [INFERRED]
  tests/conftest.py → tests/protocols.py
- `pytest configuration and fixtures.` --uses--> `WikiLinkParser`  [INFERRED]
  tests/conftest.py → tests/helpers/wiki_link_parser.py
- `All markdown files in wiki directory.` --uses--> `TestContext`  [INFERRED]
  tests/conftest.py → tests/protocols.py
- `All markdown files in wiki directory.` --uses--> `WikiLinkParser`  [INFERRED]
  tests/conftest.py → tests/helpers/wiki_link_parser.py
- `QualityTests` --uses--> `AgentKnowledgeVerifier`  [INFERRED]
  tests/test_quality.py → tests/helpers/agent_verifier.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.08
Nodes (29): ABC, VerificationReport, L5TestConfig, execute_layer(), Unified protocol interface for CI testing layers.  Each test layer implements Te, Test execution context., Test execution result., Base class for test layers. (+21 more)

### Community 1 - "Community 1"
Cohesion: 0.07
Nodes (19): CouplingChecker, CouplingIssue, 知识点耦合关系校验。  校验： - 参数-模块依赖一致性 - 页面间引用关系完整性 - 知识图谱连通性, consistency_layer(), ConsistencyTests, TestL2Consistency, build_wiki_index(), Wiki 文件索引管理  用于 L1 结构测试的链接解析，通过索引表验证链接有效性。 (+11 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (15): GitStatus, GitUtils, Git operations wrapper for drift detection., Git repository status., Git operations wrapper., Run git command and return output., Get current git status., Get git status for a submodule. (+7 more)

### Community 3 - "Community 3"
Cohesion: 0.11
Nodes (17): AgentKnowledgeVerifier, BatchResult, Claim, ConfidenceLevel, create_agent_verifier(), DeepResult, get_test_reports_dir(), Agent L5 知识一致性验证器。  验证逻辑： 1. 抽样 - 优先 EXTRACTED 置信度页面 2. 批量比对 - 快速扫描，粗粒度评分 3. 深度比 (+9 more)

### Community 4 - "Community 4"
Cohesion: 0.12
Nodes (13): Enum, api_key(), ClaimCache, create_verifier_for_agent(), from_file(), LLMConfig, LLMProvider, LLMVerifier (+5 more)

### Community 5 - "Community 5"
Cohesion: 0.11
Nodes (12): ParameterDef, Regex-based C++ parameter extraction from ABACUS source., Parameter definition from source., Parse ABACUS C++ source for parameter definitions., Extract parameter definitions from source file., Extract all parameters from source directory., Get parameters documented in wiki., Compare source parameters with wiki documentation. (+4 more)

### Community 6 - "Community 6"
Cohesion: 0.18
Nodes (5): CompileResult, FileChange, IncrementalCompiler, main(), # TODO: 实现文档编译

### Community 7 - "Community 7"
Cohesion: 0.14
Nodes (9): Confidence, get_transformation_path(), PhysicalQuantityQuery, query_charge_density(), 根据查询和上下文消歧                  消歧规则：         - 如果查询包含 "SCF 收敛" → 优先返回 in/out, 查询电荷密度状态          Args:         query: 查询字符串         context: 上下文信息，如 {'topic':, 获取状态转换路径          Args:         from_stage: 起始阶段         to_stage: 目标阶段, StateNode (+1 more)

### Community 8 - "Community 8"
Cohesion: 0.18
Nodes (6): LintIssue, LintReport, main(), 检查 Cross-reference 有效性, 解析所有 Cross-references, WikiLinter

### Community 9 - "Community 9"
Cohesion: 0.15
Nodes (8): KnowledgeWiki, 获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co, 获取最佳实践                  Args:             calc_type: 计算类型（如 relax, scf, band）, ABACUS Knowledge Wiki 客户端          用于查询和更新知识库, 初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径, 查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）, 获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）, WikiPage

### Community 10 - "Community 10"
Cohesion: 0.17
Nodes (7): PARAM_TO_SOURCE 应包含已知参数映射, MODULE_TO_SOURCE 应包含已知模块映射, KEYWORD_TO_MODULES 应包含关键词映射, TestWikiSourceMatcher, Wiki→源码映射器  将 Wiki 页面映射到相关 ABACUS 源码文件/目录。 优先级：直接引用 > 参数名映射 > 模块名映射 > 关键词匹配, Wiki 页面到 ABACUS 源码的映射器, WikiSourceMatcher

### Community 11 - "Community 11"
Cohesion: 0.23
Nodes (4): structure_layer(), StructureTests, TestL1Structure, TestLayer

### Community 12 - "Community 12"
Cohesion: 0.32
Nodes (3): LintIssue, main(), WikiLinter

### Community 13 - "Community 13"
Cohesion: 0.32
Nodes (3): IndexBuilder, main(), PageMetadata

### Community 14 - "Community 14"
Cohesion: 0.2
Nodes (3): pytest configuration and fixtures., All markdown files in wiki directory., wiki_files()

### Community 15 - "Community 15"
Cohesion: 0.48
Nodes (6): generate_charge_density_states(), generate_iteration_edge(), generate_transformation_edges_v2(), get_stage_description(), main(), 生成迭代边：rho_symm → 下一轮 rho_in

### Community 16 - "Community 16"
Cohesion: 0.52
Nodes (6): find_function_in_ast(), find_source_file_nodes(), generate_transformation_edges(), load_ast_data(), load_config(), main()

### Community 17 - "Community 17"
Cohesion: 1.0
Nodes (1): Helper modules for CI testing.

### Community 18 - "Community 18"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **50 isolated node(s):** `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）`, `获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）`, `获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co` (+45 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 17`** (2 nodes): `__init__.py`, `Helper modules for CI testing.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 18`** (2 nodes): `run_all.py`, `main()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TestContext` connect `Community 0` to `Community 1`, `Community 2`, `Community 5`, `Community 11`, `Community 14`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Why does `TestLayer` connect `Community 0` to `Community 1`, `Community 2`, `Community 11`, `Community 5`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Why does `TestResult` connect `Community 0` to `Community 1`, `Community 2`, `Community 11`, `Community 5`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `TestResult` (e.g. with `ConsistencyTests` and `TestL2Consistency`) actually correct?**
  _`TestResult` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 23 inferred relationships involving `TestLayer` (e.g. with `ConsistencyTests` and `TestL2Consistency`) actually correct?**
  _`TestLayer` has 23 INFERRED edges - model-reasoned connections that need verification._
- **Are the 25 inferred relationships involving `TestContext` (e.g. with `pytest configuration and fixtures.` and `All markdown files in wiki directory.`) actually correct?**
  _`TestContext` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Are the 12 inferred relationships involving `QualityTests` (e.g. with `.test_completeness()` and `.test_golden_qa_structure()`) actually correct?**
  _`QualityTests` has 12 INFERRED edges - model-reasoned connections that need verification._