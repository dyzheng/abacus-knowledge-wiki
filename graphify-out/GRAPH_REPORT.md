# Graph Report - .  (2026-04-09)

## Corpus Check
- 8 files · ~0 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 124 nodes · 207 edges · 8 communities detected
- Extraction: 57% EXTRACTED · 43% INFERRED · 0% AMBIGUOUS · INFERRED: 88 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## God Nodes (most connected - your core abstractions)
1. `IncrementalCompiler` - 19 edges
2. `PhysicalQuantityQuery` - 13 edges
3. `WikiLinter` - 12 edges
4. `WikiLinter` - 12 edges
5. `KnowledgeWiki` - 11 edges
6. `IndexBuilder` - 10 edges
7. `LintIssue` - 7 edges
8. `CompileResult` - 6 edges
9. `LintIssue` - 6 edges
10. `main()` - 4 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Communities

### Community 0 - "Community 0"
Cohesion: 0.18
Nodes (5): CompileResult, FileChange, IncrementalCompiler, main(), # TODO: 实现文档编译

### Community 1 - "Community 1"
Cohesion: 0.13
Nodes (11): Enum, Confidence, get_transformation_path(), PhysicalQuantityQuery, query_charge_density(), 根据查询和上下文消歧                  消歧规则：         - 如果查询包含 "SCF 收敛" → 优先返回 in/out, 查询电荷密度状态          Args:         query: 查询字符串         context: 上下文信息，如 {'topic':, 获取状态转换路径          Args:         from_stage: 起始阶段         to_stage: 目标阶段 (+3 more)

### Community 2 - "Community 2"
Cohesion: 0.18
Nodes (6): LintIssue, LintReport, main(), 检查 Cross-reference 有效性, 解析所有 Cross-references, WikiLinter

### Community 3 - "Community 3"
Cohesion: 0.15
Nodes (8): KnowledgeWiki, 获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co, 获取最佳实践                  Args:             calc_type: 计算类型（如 relax, scf, band）, ABACUS Knowledge Wiki 客户端          用于查询和更新知识库, 初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径, 查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）, 获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）, WikiPage

### Community 4 - "Community 4"
Cohesion: 0.32
Nodes (3): LintIssue, main(), WikiLinter

### Community 5 - "Community 5"
Cohesion: 0.32
Nodes (3): IndexBuilder, main(), PageMetadata

### Community 6 - "Community 6"
Cohesion: 0.48
Nodes (6): generate_charge_density_states(), generate_iteration_edge(), generate_transformation_edges_v2(), get_stage_description(), main(), 生成迭代边：rho_symm → 下一轮 rho_in

### Community 7 - "Community 7"
Cohesion: 0.52
Nodes (6): find_function_in_ast(), find_source_file_nodes(), generate_transformation_edges(), load_ast_data(), load_config(), main()

## Knowledge Gaps
- **13 isolated node(s):** `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）`, `获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）`, `获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Are the 2 inferred relationships involving `PhysicalQuantityQuery` (e.g. with `query_charge_density()` and `get_transformation_path()`) actually correct?**
  _`PhysicalQuantityQuery` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.13 - nodes in this community are weakly interconnected._