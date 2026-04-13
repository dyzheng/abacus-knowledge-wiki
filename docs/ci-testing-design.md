# ABACUS LLM Wiki CI 测试方案设计文档

> 版本: v2.0  
> 日期: 2026-04-12  
> 状态: 设计文档，待实现

---

## 一、问题定义

### 1.1 核心矛盾

LLM Wiki 的本质矛盾是：

```
Wiki 是 Raw 层的"编译产物"
  ↓
Raw 层（ABACUS 源码）持续更新
  ↓
Wiki 层可能过时，但缺乏自动检测
  ↓
知识准确性无法保证
```

### 1.2 目标

构建一个分层 CI 测试体系，在以下场景自动触发：
- **PR 合并时**：Wiki 内容变更
- **Raw 更新时**：abacus-source 有新 commit
- **定期巡检**：每周健康检查

### 1.3 设计约束

| 约束 | 要求 |
|------|------|
| **零 LLM 成本** | 基础测试（L1-L4）不消耗 token |
| **快速反馈** | L1-L2 < 15 秒，不阻塞日常操作 |
| **可本地运行** | 开发者本地可执行 |
| **渐进式** | 可逐步实现，不一次性完成 |
| **协议清晰** | 每层实现统一接口，扩展只需实现接口 |

### 1.4 五层分层设计原理

为什么需要五层而不是三层？

| 层级 | 解决的问题 | 方向 | 必要性 |
|------|-----------|------|--------|
| L1: Structure | 文件格式合规 | 无方向 | 三层也有 |
| L2: Consistency | 页面关系有效 | 双向 | 三层也有 |
| L3: Drift | 源码变了 Wiki 没变 | **正向（Raw→Wiki）** | 三层缺少 |
| L4: Traceability | Wiki 断言能否追溯到源码 | **逆向（Wiki→Raw）** | 三层缺少 |
| L5: Knowledge Quality | 断言事实是否正确 | LLM-assisted | 三层可选 |

**核心论断**：L3 和 L4 方向不同，不应合并：
- L3 检测"源码漂移"（Raw 层变更，Wiki 层未跟进）
- L4 检测"断言追溯"（Wiki 层断言，能否找到 Raw 层来源）

两者解决不同问题，合并会导致概念混乱。三层架构缺少逆向追溯能力，Wiki 断言来源无法验证。

---

## 二、业界调研

### 2.1 文档 CI 测试（GitLab / Netlify 模式）

| 检查项 | 工具 | 触发时机 |
|--------|------|---------|
| Markdown lint | markdownlint | 每次 .md 变更 |
| 链接检查 | broken-link-checker | PR 合并 |
| 样式合规 | Vale / TextLint | PR 合并 |
| 构建验证 | Hugo / MkDocs | PR 合并 |

**借鉴**：Docs-as-Code 理念 — 文档当代码对待。

### 2.2 RAG 评估（DeepEval / RAGAS 模式）

| 维度 | 指标 | 方法 |
|------|------|------|
| Retriever | Context Relevance | 黄金数据集匹配 |
| Generator | Faithfulness | LLM-as-Judge |
| 端到端 | Answer Relevance | 人工标注集 |

**借鉴**：黄金数据集 + 组件级测试。

### 2.3 知识图谱验证（KGValidator 模式）

| 验证类型 | 方法 |
|---------|------|
| 结构一致性 | Schema validation |
| 语义一致性 | LLM-as-Judge |
| 事实正确性 | 外部知识库比对 |

**借鉴**：LLM 用于语义验证，规则引擎用于结构验证。

### 2.4 文档漂移检测（API Drift 模式）

| 策略 | 实现 |
|------|------|
| Snapshot diff | 对比当前 vs 上次快照 |
| Source diff | 检测源码变更点 |
| Agent review | AI 自动写更新 PR |

**借鉴**：基于 git diff 的变更检测 + 自动触发 re-compile。

---

## 三、架构设计

### 3.1 五层测试架构

```
┌─────────────────────────────────────────────────────────────┐
│ L5: Knowledge Quality (知识质量)                             │
│ • 事实正确性验证 (LLM-assisted)                               │
│ • 矛盾检测 (LLM-assisted)                                    │
│ • 黄金 QA 测试集                                             │
│                                                              │
│ ⚡ 慢 (1-5 min) | 💰 消耗 token                              │
├─────────────────────────────────────────────────────────────┤
│ L4: Traceability (可追溯性)                                  │
│ • Wiki→Raw 来源验证                                          │
│ • 参数定义一致性检查                                          │
│ • 源码签名比对                                                │
│                                                              │
│ ⚡ 中 (30-60s) | 💰 零 token                                 │
├─────────────────────────────────────────────────────────────┤
│ L3: Drift Detection (漂移检测)                               │
│ • Raw 层变更检测                                             │
│ • Wiki 页面过时标记                                          │
│ • 增量编译触发                                                │
│                                                              │
│ ⚡ 中 (10-30s) | 💰 零 token                                 │
├─────────────────────────────────────────────────────────────┤
│ L2: Consistency (一致性)                                     │
│ • Cross-reference 有效性                                     │
│ • 置信度标签合规                                             │
│ • 索引/日志完整性                                            │
│                                                              │
│ ⚡ 快 (<10s) | 💰 零 token                                   │
├─────────────────────────────────────────────────────────────┤
│ L1: Structure (结构)                                        │
│ • Markdown 语法                                              │
│ • 文件命名规范                                               │
│ • 模板合规                                                   │
│ • Wiki link 有效性                                           │
│                                                              │
│ ⚡ 极快 (<5s) | 💰 零 token                                  │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 测试触发矩阵

**关键原则**：不是每层都每次运行，按触发事件选择性执行，避免阻塞日常操作。

| 触发事件 | 跑哪些层 | 时间 | 阻塞？ | 说明 |
|---------|---------|------|--------|------|
| **每次 ingest** | L1 | <5s | 不阻塞 | 快速验证格式合规 |
| **Wiki PR 变更** | L1+L2 | <15s | 可接受 | 快速反馈，阻塞合理 |
| **Raw 更新（git pull）** | L1+L3 | <30s | 可接受 | 检测漂移，合理等待 |
| **每周巡检** | L1-L4 | <2min | 不阻塞 | 后台运行，定时触发 |
| **Release 前** | 全部五层 | <5min | 可接受 | 关键节点，深入检查 |

**设计要点**：
- L1 每次 ingest 都跑，时间 <5s，不阻塞日常操作
- L3 只在 Raw 更新时触发，而非每次 ingest
- L5 只在每周/Release 触发，成本可控

### 3.3 协议设计原则

**核心原则**：每层实现统一接口，新增测试类型只需实现接口，无需修改现有代码。

#### 统一接口定义

```python
# tests/protocols.py
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class TestContext:
    """测试上下文"""
    wiki_root: str
    raw_root: str
    trigger: str  # 'ingest' | 'wiki_pr' | 'raw_update' | 'weekly' | 'release'
    
@dataclass
class TestResult:
    """测试结果"""
    layer: str
    passed: bool
    errors: list[str]
    warnings: list[str]
    info: list[str]
    duration_ms: int

class TestLayer(ABC):
    """测试层基类"""
    
    @abstractmethod
    def run(self, context: TestContext) -> TestResult:
        """执行测试"""
        pass
    
    # 生命周期钩子（可选）
    def before_test(self, context: TestContext) -> None:
        """测试前准备"""
        pass
    
    def after_test(self, context: TestContext, result: TestResult) -> None:
        """测试后清理"""
        pass
    
    def on_fail(self, context: TestContext, result: TestResult) -> None:
        """失败时回调"""
        pass
```

#### 扩展模式

| 模式 | 说明 | 示例 |
|------|------|------|
| Open Extension | 新增测试只需实现接口 | 新增 `ParameterConsistencyTest` 继承 `TestLayer` |
| Substitutional Extension | 新实现可替换旧实现 | 用 `MACEConsistencyTest` 替换 `DeePMDConsistencyTest` |
| Additive Extension | 新层可监听旧层结果 | L5 可作为 Observer 监听 L4 结果 |

#### 配置层设计

L5 的成本控制策略应作为配置，而非硬编码：

```yaml
# tests/config/l5_config.yaml
L5_KNOWLEDGE_QUALITY:
  trigger: "weekly" | "release"
  model: "gpt-4o-mini"
  sample_rate: 0.1
  cache_enabled: true
  max_tokens_per_run: 50000
  estimated_cost: "$0.05"
```

**设计要点**：配置层独立于 L5 实现，不影响核心逻辑，遵循 Open/Closed Principle。

### 3.4 CI Pipeline 设计

```yaml
# .github/workflows/wiki-ci.yml
name: Wiki CI

on:
  push:
    branches: [main]
    paths:
      - 'wiki/**'
      - 'raw/**'
  pull_request:
    paths:
      - 'wiki/**'
  schedule:
    - cron: '0 2 * * 1'  # 每周一 2:00 UTC

jobs:
  # ── L1: Structure ──
  structure-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run L1 tests
        run: python3 tests/test_structure.py

  # ── L2: Consistency ──
  consistency-check:
    runs-on: ubuntu-latest
    needs: structure-check
    steps:
      - uses: actions/checkout@v4
      - name: Run L2 tests
        run: python3 tests/test_consistency.py

  # ── L3: Drift Detection ──
  drift-check:
    runs-on: ubuntu-latest
    if: github.event_name == 'schedule' || contains(github.event.head_commit.message, 'raw update')
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Run L3 tests
        run: python3 tests/test_drift.py

  # ── L4: Traceability ──
  traceability-check:
    runs-on: ubuntu-latest
    if: github.event_name == 'schedule'
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Run L4 tests
        run: python3 tests/test_traceability.py

  # ── L5: Knowledge Quality ──
  quality-check:
    runs-on: ubuntu-latest
    if: github.event_name == 'schedule'
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Run L5 tests
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: python3 tests/test_quality.py
```

---

## 四、各层测试详细设计

### 4.1 L1: Structure Tests (结构测试)

> ⚡ < 5 秒 | 💰 零 token | 每次 Wiki .md 变更必跑

#### 测试清单

| # | 测试名 | 检查内容 | 严重度 | 实现方式 |
|---|--------|---------|--------|---------|
| 1.1 | `markdown-syntax` | Markdown 语法错误 | ERROR | 正则 + ast 解析 |
| 1.2 | `wiki-link-existence` | `[[链接]]` 指向存在的页面 | ERROR | 文件系统扫描 |
| 1.3 | `wiki-link-format` | Wiki link 格式合规 | WARNING | 正则匹配 |
| 1.4 | `file-naming` | 文件名符合命名规范 | WARNING | 正则匹配 |
| 1.5 | `template-compliance` | 页面包含必需章节 | INFO | 模板匹配 |
| 1.6 | `yaml-frontmatter` | 元数据格式正确 | ERROR | YAML 解析 |
| 1.7 | `no-orphan-pages` | 所有页面至少被一个链接引用 | WARNING | 链接图分析 |
| 1.8 | `encoding-check` | 文件编码 UTF-8 | ERROR | 编码检测 |

#### 伪代码

```python
# tests/test_structure.py
class StructureTests:
    def wiki_link_existence(self):
        """检查所有 [[wiki-link]] 是否指向存在的文件"""
        broken = []
        for md_file in wiki_files():
            content = read(md_file)
            links = extract_wiki_links(content)  # [[target]]
            for link in links:
                target = resolve_link(link, md_file)
                if not file_exists(target):
                    broken.append(f"{md_file}: [[{link}]] → {target} 不存在")
        assert not broken, f"Broken wiki links:\n" + "\n".join(broken)
    
    def file_naming(self):
        """文件名符合规范：小写、连字符、无中文"""
        violations = []
        for md_file in wiki_files():
            name = Path(md_file).stem
            if not re.match(r'^[a-z0-9][a-z0-9-]*$', name):
                violations.append(f"{md_file}: 不符合命名规范")
        assert not violations
```

---

### 4.2 L2: Consistency Tests (一致性测试)

> ⚡ < 10 秒 | 💰 零 token | 每次 Wiki 变更必跑

#### 测试清单

| # | 测试名 | 检查内容 | 严重度 | 实现方式 |
|---|--------|---------|--------|---------|
| 2.1 | `cross-ref-validity` | Cross-reference 双向有效 | ERROR | 双向链接扫描 |
| 2.2 | `confidence-labels` | 置信度标签格式合规 | WARNING | 正则匹配 |
| 2.3 | `index-completeness` | index.md 包含所有页面 | ERROR | 目录遍历对比 |
| 2.4 | `log-integrity` | 最近 ingest 操作有日志 | WARNING | 日志解析 |
| 2.5 | `no-circular-refs` | 无循环引用 | INFO | 图遍历 |
| 2.6 | `source-attribution` | 每个断言有来源标注 | WARNING | 来源模式匹配 |
| 2.7 | `confidence-range` | 置信度值在合法范围 | ERROR | 范围检查 |

#### 伪代码

```python
# tests/test_consistency.py
class ConsistencyTests:
    def index_completeness(self):
        """index.md 必须包含 wiki/ 下所有页面"""
        all_pages = set()
        for root, dirs, files in os.walk('wiki/'):
            for f in files:
                if f.endswith('.md') and f not in ('index.md', 'log.md'):
                    page_id = relative_path(root, f)
                    all_pages.add(page_id)
        
        index_content = read('wiki/index.md')
        indexed_pages = extract_indexed_pages(index_content)
        
        missing = all_pages - indexed_pages
        assert not missing, f"未在 index.md 中注册的页面:\n" + "\n".join(missing)
    
    def cross_ref_validity(self):
        """Cross-reference 必须双向有效"""
        for md_file in wiki_files():
            content = read(md_file)
            refs = extract_cross_refs(content)  # [[PageName]] 模式
            for ref in refs:
                target = resolve_page(ref)
                if not target:
                    report(f"{md_file}: 引用不存在的页面 [[{ref}]]")
                # 检查反向链接
                target_content = read(target)
                if not has_backlink(target_content, md_file):
                    report(f"{md_file} → {target}: 缺少反向链接", level=INFO)
```

---

### 4.3 L3: Drift Detection Tests (漂移检测)

> ⚡ 10-30 秒 | 💰 零 token | Raw 更新或定期触发

#### 测试清单

| # | 测试名 | 检查内容 | 严重度 | 实现方式 |
|---|--------|---------|--------|---------|
| 3.1 | `raw-git-status` | abacus-source 是否有新 commit | WARNING | git diff |
| 3.2 | `file-hash-check` | Raw 文件哈希 vs 编译记录 | ERROR | SHA256 对比 |
| 3.3 | `stale-page-detection` | Wiki 页面可能过时 | WARNING | 时间戳对比 |
| 3.4 | `new-module-scan` | 源码是否有新模块 | INFO | 目录扫描 |
| 3.5 | `api-change-scan` | 源码 API 是否有变更 | WARNING | tree-sitter diff |
| 3.6 | `compile-state-sync` | 编译状态文件是否同步 | ERROR | 状态文件验证 |

#### 伪代码

```python
# tests/test_drift.py
class DriftDetectionTests:
    def raw_git_status(self):
        """检测 abacus-source 是否有新提交"""
        subprocess.run(['git', 'submodule', 'update', '--remote'], 
                      cwd='raw/abacus-source', check=True)
        result = subprocess.run(
            ['git', 'log', '--oneline', '-1'],
            cwd='raw/abacus-source', capture_output=True, text=True
        )
        current_head = result.stdout.strip()
        
        # 对比记录的 hash
        compile_state = load_json('.compile_state.json')
        recorded_head = compile_state.get('abacus_source_head')
        
        if recorded_head and current_head != recorded_head:
            report(f"abacus-source 有新提交:\n  记录: {recorded_head}\n  当前: {current_head}",
                   level=WARNING)
    
    def file_hash_check(self):
        """Raw 文件哈希变化检测"""
        compile_state = load_json('.compile_state.json')
        recorded_hashes = compile_state.get('file_hashes', {})
        
        current_hashes = {}
        for raw_file in raw_files():
            current_hashes[raw_file] = sha256(read(raw_file))
        
        changed = []
        for f, h in current_hashes.items():
            if f in recorded_hashes and recorded_hashes[f] != h:
                changed.append(f)
        
        if changed:
            report(f"以下 Raw 文件已变更:\n" + "\n".join(changed), level=WARNING)
    
    def stale_page_detection(self):
        """检测可能过时的 Wiki 页面"""
        compile_state = load_json('.compile_state.json')
        pages_by_file = compile_state.get('pages_by_file', {})
        
        stale_pages = []
        for raw_file, wiki_pages in pages_by_file.items():
            if file_hash_changed(raw_file):
                for page in wiki_pages:
                    last_compiled = get_last_compile_time(page)
                    if last_compiled < get_file_mtime(raw_file):
                        stale_pages.append(page)
        
        if stale_pages:
            report(f"可能过时的 Wiki 页面:\n" + "\n".join(stale_pages), level=WARNING)
    
    def new_module_scan(self):
        """扫描源码是否有新模块"""
        known_modules = load_json('wiki/data/known-modules.json')
        current_modules = discover_modules('raw/abacus-source/source/')
        
        new_modules = set(current_modules) - set(known_modules)
        if new_modules:
            report(f"发现新源码模块:\n" + "\n".join(new_modules), level=INFO)
    
    def api_change_scan(self):
        """tree-sitter 检测 API 变更"""
        # 对 module_parameter 等关键模块进行 AST diff
        old_ast = load_ast('wiki/data/ast-snapshot.json')
        new_ast = extract_ast('raw/abacus-source/source/module_parameter/')
        
        changes = diff_ast(old_ast, new_ast)
        if changes:
            report(f"API 变更 detected:\n{format_changes(changes)}", level=WARNING)
```

---

### 4.4 L4: Traceability Tests (可追溯性测试)

> ⚡ 30-60 秒 | 💰 零 token | 定期或 Raw 更新触发

#### 测试清单

| # | 测试名 | 检查内容 | 严重度 | 实现方式 |
|---|--------|---------|--------|---------|
| 4.1 | `source-exists` | Wiki 页面的来源文件存在 | ERROR | 来源路径验证 |
| 4.2 | `parameter-definition-sync` | Wiki 参数定义与源码一致 | ERROR | AST 提取对比 |
| 4.3 | `claim-attribution` | Wiki 中的断言可追溯到 Raw | WARNING | 来源标注检查 |
| 4.4 | `code-signature-match` | 源码签名（函数名/参数）匹配 | ERROR | tree-sitter 比对 |
| 4.5 | `orphan-source-pages` | 有来源页面但无 Wiki 页面 | INFO | 反向扫描 |

#### 伪代码

```python
# tests/test_traceability.py
class TraceabilityTests:
    def parameter_definition_sync(self):
        """Wiki 中的参数定义必须与源码 INPUT 参数注册一致"""
        # 1. 从源码提取参数定义
        source_params = extract_params_from_source(
            'raw/abacus-source/source/module_parameter/'
        )
        
        # 2. 从 Wiki 提取参数定义
        wiki_params = extract_params_from_wiki(
            'wiki/concepts/parameters/'
        )
        
        # 3. 对比
        missing_in_wiki = source_params - wiki_params
        extra_in_wiki = wiki_params - source_params  # 可能是已删除的参数
        
        if missing_in_wiki:
            report(f"源码有但 Wiki 缺失的参数:\n" + "\n".join(missing_in_wiki),
                   level=ERROR)
        
        if extra_in_wiki:
            report(f"Wiki 有但源码可能已删除的参数:\n" + "\n".join(extra_in_wiki),
                   level=WARNING)
    
    def code_signature_match(self):
        """Wiki 引用的代码签名必须与当前源码匹配"""
        # 检查 Wiki 中引用的函数/类是否在源码中存在
        for wiki_page in wiki_files():
            content = read(wiki_page)
            code_refs = extract_code_references(content)  # module_xxx.cpp:func_name
            
            for ref in code_refs:
                if not verify_code_signature(ref):
                    report(f"{wiki_page}: 代码签名不匹配 {ref}", level=ERROR)
```

---

### 4.5 L5: Knowledge Quality Tests (知识质量测试)

> ⚡ 1-5 分钟 | 💰 消耗 token | 每周或 Release 前

#### 测试清单

| # | 测试名 | 检查内容 | 严重度 | 实现方式 |
|---|--------|---------|--------|---------|
| 5.1 | `fact-check` | 关键事实正确性验证 | ERROR | LLM-as-Judge |
| 5.2 | `contradiction-detect` | 页面间无矛盾 | ERROR | LLM 对比分析 |
| 5.3 | `golden-qa` | 黄金问答集通过 | ERROR | QA 匹配测试 |
| 5.4 | `completeness-check` | 关键知识领域有覆盖 | WARNING | 覆盖率分析 |
| 5.5 | `readability-score` | 页面可读性达标 | INFO | 文本分析 |

#### 伪代码

```python
# tests/test_quality.py
class KnowledgeQualityTests:
    def fact_check(self):
        """随机抽样验证 Wiki 中的事实"""
        # 策略：随机抽取 5 个页面的关键断言
        samples = sample_pages(wiki_files(), n=5)
        
        for page in samples:
            content = read(page)
            claims = extract_claims(content)
            
            for claim in claims:
                result = llm_verify(
                    claim=claim,
                    context=claim.source_content,  # 来源文件内容
                    model="gpt-4o-mini"  # 低成本模型
                )
                if not result.verified:
                    report(f"{page}: 事实可能不准确: {claim.text}", 
                           level=ERROR)
    
    def contradiction_detect(self):
        """检测 Wiki 页面间的矛盾"""
        # 对有共同主题的页面进行对比
        topic_groups = group_pages_by_topic(wiki_files())
        
        for topic, pages in topic_groups.items():
            if len(pages) < 2:
                continue
            
            result = llm_check_contradictions(
                pages=[(p, read(p)) for p in pages],
                topic=topic,
                model="gpt-4o-mini"
            )
            
            if result.contradictions:
                for c in result.contradictions:
                    report(f"矛盾检测 [{topic}]:\n  {c.page_a} vs {c.page_b}: {c.description}",
                           level=WARNING)
    
    def golden_qa(self):
        """黄金问答集测试"""
        golden = load_json('tests/data/golden-qa.json')
        
        passed = 0
        failed = 0
        
        for qa in golden:
            answer = query_wiki(qa['question'])
            
            result = llm_evaluate_answer(
                question=qa['question'],
                expected=qa['expected_answer'],
                actual=answer,
                model="gpt-4o-mini"
            )
            
            if result.passed:
                passed += 1
            else:
                failed += 1
                report(f"QA 失败: {qa['question']}\n  期望: {qa['expected_answer']}\n  实际: {answer}",
                       level=ERROR)
        
        accuracy = passed / (passed + failed) if (passed + failed) > 0 else 1.0
        assert accuracy >= 0.8, f"QA 准确率 {accuracy:.1%} < 80%"
```

#### 黄金数据集格式

```json
// tests/data/golden-qa.json
[
  {
    "question": "Fe 的 ecutwfc 推荐值是多少？",
    "expected_answer": "推荐 80-100 Ry，参考 wiki/entities/elements/Fe.md",
    "category": "parameter",
    "source_file": "wiki/entities/elements/Fe.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "SCF 不收敛的常见原因有哪些？",
    "expected_answer": "1. 混合参数过大 2. k 点不足 3. 初始结构不合理",
    "category": "failure",
    "source_file": "wiki/failures/scf-not-converged.md",
    "confidence": "INFERRED"
  }
]
```

---

## 五、实施路线图

### Phase 1: 基础结构层（1-2 天）

```
✅ 已有：
- wiki_linter_v2.py (INFO 级别检查)

新增：
[ ] tests/test_structure.py
    - wiki_link_existence (broken link 检测)
    - file_naming (命名规范)
    - markdown_syntax
    - index_completeness
[ ] pytest 集成
[ ] GitHub Actions workflow (L1 only)
```

### Phase 2: 漂移检测层（2-3 天）

```
[ ] tests/test_drift.py
    - raw_git_status (git submodule 变更检测)
    - file_hash_check (文件哈希对比)
    - stale_page_detection (过时页面标记)
[ ] .compile_state.json 增强
    - 记录 abacus_source_head
    - 记录 pages_by_file 映射
[ ] 触发机制：git hook / cron
```

### Phase 3: 可追溯性层（3-5 天）

```
[ ] tests/test_traceability.py
    - parameter_definition_sync (参数定义对比)
    - code_signature_match (代码签名验证)
[ ] tree-sitter AST 提取集成
    - 关键模块参数提取
    - 与 Wiki 参数页面对比
[ ] 自动标记过时页面
```

### Phase 4: 知识质量层（5-7 天）

```
[ ] tests/test_quality.py
    - fact_check (事实抽查)
    - contradiction_detect (矛盾检测)
    - golden_qa (黄金问答)
[ ] 黄金数据集构建
    - 手动编写 20-30 个 QA 对
    - 分类：parameter / failure / best-practice
[ ] LLM 评估 pipeline
    - gpt-4o-mini 低成本验证
    - 结果缓存
```

### Phase 5: 整合与自动化（2-3 天）

```
[ ] 完整 GitHub Actions workflow
[ ] 本地运行脚本: python3 tests/run_all.py
[ ] 测试报告生成
[ ] Slack/钉钉 通知集成
[ ] 自动 re-compile 触发
```

---

## 六、文件结构

```
abacus-knowledge-wiki/
├── tests/                          # 测试目录 (新增)
│   ├── __init__.py
│   ├── test_structure.py           # L1: 结构测试
│   ├── test_consistency.py         # L2: 一致性测试
│   ├── test_drift.py              # L3: 漂移检测
│   ├── test_traceability.py       # L4: 可追溯性
│   ├── test_quality.py            # L5: 知识质量
│   ├── conftest.py                # pytest 配置
│   ├── helpers/
│   │   ├── wiki_link_parser.py    # Wiki link 解析
│   │   ├── ast_extractor.py       # AST 提取工具
│   │   ├── llm_evaluator.py       # LLM 评估封装
│   │   └── git_utils.py           # Git 操作封装
│   └── data/
│       ├── golden-qa.json          # 黄金问答集
│       └── known-modules.json      # 已知模块列表
│
├── .github/
│   └── workflows/
│       └── wiki-ci.yml            # CI 配置
│
├── .compile_state.json            # 编译状态 (增强)
├── tools/
│   └── wiki_linter_v2.py          # 现有 linter
│
└── docs/
    └── ci-testing-design.md       # 本设计文档
```

---

## 七、关键设计决策

### 7.1 为什么五层而不是三层？

**核心区别**：L3 和 L4 方向不同，解决不同问题，不应合并。

| 层级 | 方向 | 检测问题 | 三层方案 |
|------|------|---------|---------|
| L3: Drift | **正向（Raw→Wiki）** | 源码变了 Wiki 没变 | 缺少 |
| L4: Traceability | **逆向（Wiki→Raw）** | Wiki 断言能否追溯源码 | 缺少 |

**选择五层的理由**：
1. **L3/L4 方向不同**：正向漂移检测和逆向追溯验证是两个独立问题
2. **Wiki 断言来源验证**：三层缺少逆向追溯，Wiki 断言来源无法验证
3. **分层触发**：不是每次都要跑所有测试，触发时机设计是关键
4. **零 token 成本优先**：L1-L4 不消耗 LLM token，只有 L5 消耗

### 7.2 触发时机设计原则

**关键原则**：快速测试不阻塞日常操作，慢速测试定期运行。

| 事件 | 跑哪些层 | 时间 | 设计理由 |
|------|---------|------|---------|
| ingest | L1 | <5s | 格式合规快速检查，不阻塞 |
| Wiki PR | L1+L2 | <15s | 快速反馈，阻塞合理 |
| Raw 更新 | L1+L3 | <30s | 检测漂移，合理等待 |
| 每周巡检 | L1-L4 | <2min | 后台运行，不阻塞日常 |
| Release | 全部五层 | <5min | 关键节点，深入检查 |

### 7.3 协议设计原则

**核心原则**：新增测试类型只需实现接口，无需修改现有代码。

| 设计要点 | 说明 |
|---------|------|
| 统一接口 | `TestLayer.run(context) → TestResult` |
| 生命周期钩子 | `before_test()`, `after_test()`, `on_fail()`（可选） |
| Observer 模式 | L5 可监听 L4 结果，实现 Additive Extension |
| 配置层独立 | L5 成本控制策略作为配置，不硬编码 |

**扩展成本对比**：

| 方案 | 新增测试成本 |
|------|-------------|
| 三层 | 判断"塞进哪一层"，可能修改现有层逻辑 |
| 五层（协议清晰） | 只需实现接口，无需修改现有代码（Open/Closed） |

### 7.4 为什么用 pytest 而不是自定义框架？

- pytest 成熟、有丰富的 plugin 生态
- CI/CD 天然支持 (pytest --junitxml)
- 开发者熟悉
- 支持参数化测试 (golden QA)

### 7.5 LLM 评估成本控制

L5 是唯一消耗 token 的层，成本控制策略：

| 策略 | 效果 |
|------|------|
| 只在每周/Release 触发 | 不是每次 PR，减少触发次数 |
| 使用 gpt-4o-mini | 比 gpt-4 便宜 10-50x |
| 随机抽样（5页） | 不是全量检查 |
| 语义缓存 | 相同断言不重复评估 |

**成本估算**：每周运行，抽样 5 页 × 10 断言 × 500 token = 25000 token ≈ $0.05（gpt-4o-mini）

**配置层设计**：成本控制策略作为配置而非硬编码，遵循 Open/Closed Principle。

### 7.6 如何处理测试失败？

| 严重度 | 行为 | 示例 |
|--------|------|------|
| **ERROR** | CI 失败，必须修复 | broken wiki link, 参数定义不匹配 |
| **WARNING** | CI 通过，但报告 | 页面过时, 缺少反向链接 |
| **INFO** | 仅记录 | 新模块发现, 置信度未标注 |

### 7.7 维护成本控制

| 控制措施 | 说明 |
|---------|------|
| 每层独立仓库 | 避免耦合，降低维护难度 |
| 配置文件化 | 非硬编码，灵活调整 |
| 协议清晰 | 新增测试只需实现接口 |
| 文档完善 | 每层有清晰的测试清单和伪代码 |

---

## 八、预期效果

### 8.1 测试覆盖率目标

| 层级 | 测试数 | 覆盖范围 |
|------|--------|---------|
| L1 | 8 | 所有 .md 文件 |
| L2 | 7 | 所有页面关系 |
| L3 | 6 | Raw 层 + 编译状态 |
| L4 | 5 | Wiki→Raw 映射 |
| L5 | 5 | 黄金 QA + 抽样 |
| **总计** | **31** | 全链路 |

### 8.2 检测能力矩阵

| 问题类型 | 检测时机 | 检测方式 | 预计检出率 |
|---------|---------|---------|-----------|
| Wiki link 断裂 | PR 时 | L1 | 100% |
| 索引遗漏 | PR 时 | L2 | 100% |
| Raw 源码更新 | 合并/定期 | L3 | 100% |
| Wiki 页面过时 | 合并/定期 | L3+L4 | ~80% |
| 参数定义漂移 | 定期 | L4 | ~90% |
| 知识矛盾 | 定期 | L5 | ~70% |
| 事实错误 | 定期 | L5 | ~60% |

---

## 九、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| LLM 评估成本高 | 频繁触发 token 消耗 | 抽样 + 低成本模型 + 缓存 |
| tree-sitter 提取不准确 | 误报 | 人工 review 首次结果 |
| Git submodule 同步慢 | CI 时间过长 | 浅克隆 + 增量更新 |
| 黄金数据集维护成本 | 测试过时 | 与 ingest 操作联动更新 |

---

## 十、总结

### 核心设计原则

1. **五层分层设计**：L3 和 L4 方向不同（正向漂移 vs 逆向追溯），不应合并
2. **分层触发**：不是每层都每次运行，触发时机设计是关键
3. **零 token 优先**：L1-L4 完全不消耗 LLM token，只有 L5 消耗
4. **协议清晰**：每层实现统一接口，新增测试只需实现接口
5. **配置层独立**：L5 成本控制策略作为配置，不硬编码

### 设计要点

| 要点 | 说明 |
|------|------|
| Drift 和 Traceability 独立 | 方向不同，不应合并 |
| 触发时机表明确 | L1 每次 ingest，L3 只在 Raw 更新，L5 每周/Release |
| 协议统一 | `TestLayer.run(context) → TestResult` |
| 成本配置化 | L5 的模型、抽样、缓存策略作为配置 |
| 维护独立 | 每层独立仓库，避免耦合 |

### 立即可做的（Phase 1）

- `test_structure.py` — Wiki link 有效性检查
- `test_consistency.py` — 索引完整性和交叉引用
- GitHub Actions 基础 workflow
- 统一接口定义（`TestLayer` 协议）

### 需要规划时间（Phase 2-5）

- 漂移检测和可追溯性 — 依赖 AST 提取完善
- 知识质量测试 — 需要构建黄金数据集
- 全链路自动化 — 整合所有层

---

*文档版本: v2.0*  
*更新日期: 2026-04-12*  
*下一步: 基于本设计文档实现 Phase 1 测试*
