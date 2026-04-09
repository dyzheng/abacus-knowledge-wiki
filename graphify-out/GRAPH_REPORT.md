# Graph Report - .  (2026-04-09)

## Corpus Check
- 5 files · ~0 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 76 nodes · 127 edges · 10 communities detected
- Extraction: 56% EXTRACTED · 44% INFERRED · 0% AMBIGUOUS · INFERRED: 56 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## God Nodes (most connected - your core abstractions)
1. `IncrementalCompiler` - 19 edges
2. `WikiLinter` - 12 edges
3. `KnowledgeWiki` - 11 edges
4. `IndexBuilder` - 10 edges
5. `CompileResult` - 6 edges
6. `LintIssue` - 6 edges
7. `main()` - 4 edges
8. `main()` - 4 edges
9. `main()` - 4 edges
10. `WikiPage` - 3 edges

## Surprising Connections (you probably didn't know these)
- `main()` --calls--> `IncrementalCompiler`  [INFERRED]
  tools/incremental_compiler.py → tools/incremental_compiler.py  _Bridges community 3 → community 5_
- `main()` --calls--> `WikiLinter`  [INFERRED]
  tools/wiki_linter.py → tools/wiki_linter.py  _Bridges community 2 → community 4_

## Communities

### Community 0 - "Community 0"
Cohesion: 0.15
Nodes (8): KnowledgeWiki, 获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co, 获取最佳实践                  Args:             calc_type: 计算类型（如 relax, scf, band）, ABACUS Knowledge Wiki 客户端          用于查询和更新知识库, 初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径, 查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）, 获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）, WikiPage

### Community 1 - "Community 1"
Cohesion: 0.32
Nodes (3): IndexBuilder, main(), PageMetadata

### Community 2 - "Community 2"
Cohesion: 0.36
Nodes (3): LintIssue, 检查 Cross-reference 有效性, WikiLinter

### Community 3 - "Community 3"
Cohesion: 0.43
Nodes (1): IncrementalCompiler

### Community 4 - "Community 4"
Cohesion: 0.29
Nodes (2): LintReport, main()

### Community 5 - "Community 5"
Cohesion: 0.4
Nodes (3): FileChange, main(), # TODO: 实现文档编译

### Community 6 - "Community 6"
Cohesion: 0.47
Nodes (1): CompileResult

### Community 7 - "Community 7"
Cohesion: 0.67
Nodes (0): 

### Community 8 - "Community 8"
Cohesion: 1.0
Nodes (1): TestHookClass

### Community 9 - "Community 9"
Cohesion: 1.0
Nodes (1): 解析所有 Cross-references

## Knowledge Gaps
- **10 isolated node(s):** `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）`, `获取元素的参数推荐                  Args:             element: 元素符号（如 Fe, Si, Cu）`, `获取失败模式的诊断建议                  Args:             failure_mode: 失败模式名称（如 scf-not-co` (+5 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 8`** (2 nodes): `test_ast.cpp`, `TestHookClass`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 9`** (2 nodes): `解析所有 Cross-references`, `._parse_links()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `IncrementalCompiler` connect `Community 3` to `Community 5`, `Community 6`, `Community 7`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Why does `WikiLinter` connect `Community 2` to `Community 9`, `Community 4`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `CompileResult` (e.g. with `.compile()` and `._compile_by_type()`) actually correct?**
  _`CompileResult` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ABACUS Knowledge Wiki 客户端          用于查询和更新知识库`, `初始化客户端                  Args:             wiki_path: abacus-knowledge-wiki 的路径`, `查询 wiki 页面                  Args:             page_path: 页面路径（相对于 wiki/ 目录）` to the rest of the system?**
  _10 weakly-connected nodes found - possible documentation gaps or missing edges._