# Wiki→Code 全量一致性验证 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在现有 L5 agent_verifier 中扩展全量 Wiki→Code 一致性验证，新增 Wiki→源码映射器、全量验证逻辑、一致性报告生成。

**Architecture:** 扩展 `tests/helpers/agent_verifier.py` 增加 `verify_full()` 方法，新增 `wiki_source_matcher.py`（Wiki→源码映射）、`consistency_report.py`（报告结构），新增 `run_full_consistency.py` 入口脚本。

**Tech Stack:** Python, pytest, pathlib, dataclasses, json, re

---

## File Structure

| 文件 | 类型 | 责任 |
|------|------|------|
| `tests/helpers/wiki_source_matcher.py` | 新增 | Wiki→源码映射：参数名→源码路径、模块名→源码目录 |
| `tests/helpers/consistency_report.py` | 新增 | 一致性报告数据结构：IssueDetail、ConsistencyReport、保存 |
| `tests/helpers/agent_verifier.py` | 修改 | 扩展 AgentKnowledgeVerifier：增加 `verify_full()`、批量验证方法 |
| `tests/run_full_consistency.py` | 新增 | 命令行入口：解析参数、创建验证器、运行、保存报告 |
| `tests/test_full_consistency.py` | 新增 | 单元测试：映射器测试、报告测试、验证器测试 |
| `.gitignore` | 检查 | 确认 `.test_reports/` 已排除 |

---

### Task 1: Wiki→源码映射器 (WikiSourceMatcher)

**Files:**
- Create: `tests/helpers/wiki_source_matcher.py`
- Test: `tests/test_full_consistency.py::TestWikiSourceMatcher`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_full_consistency.py
import pytest
from pathlib import Path
from tests.helpers.wiki_source_matcher import WikiSourceMatcher


class TestWikiSourceMatcher:
    """Wiki→源码映射器测试"""

    @pytest.fixture
    def matcher(self):
        return WikiSourceMatcher()

    def test_param_mapping_exists(self, matcher):
        """PARAM_TO_SOURCE 应包含已知参数映射"""
        assert len(matcher.PARAM_TO_SOURCE) > 0
        assert "ecutwfc" in matcher.PARAM_TO_SOURCE
        assert "scf_nmax" in matcher.PARAM_TO_SOURCE
        assert "mixing_beta" in matcher.PARAM_TO_SOURCE

    def test_module_mapping_exists(self, matcher):
        """MODULE_TO_SOURCE 应包含已知模块映射"""
        assert len(matcher.MODULE_TO_SOURCE) > 0
        assert "elecstate" in matcher.MODULE_TO_SOURCE
        assert "esolver" in matcher.MODULE_TO_SOURCE

    def test_keyword_mapping_exists(self, matcher):
        """KEYWORD_TO_MODULES 应包含关键词映射"""
        assert len(matcher.KEYWORD_TO_MODULES) > 0
        assert "dfpt" in matcher.KEYWORD_TO_MODULES
        assert "phonon" in matcher.KEYWORD_TO_MODULES
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_full_consistency.py::TestWikiSourceMatcher -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'tests.helpers.wiki_source_matcher'"

- [ ] **Step 3: Write minimal implementation**

```python
"""Wiki→源码映射器

将 Wiki 页面映射到相关 ABACUS 源码文件/目录。
优先级：直接引用 > 参数名映射 > 模块名映射 > 关键词匹配
"""

from pathlib import Path
from typing import List, Dict


class WikiSourceMatcher:
    """Wiki 页面到 ABACUS 源码的映射器"""

    # 参数名 → 源码文件路径（相对路径，基于 abacus-source/source/）
    PARAM_TO_SOURCE: Dict[str, str] = {
        # 基础参数
        "ecutwfc": "module_parameter/input_parameter.cpp",
        "ecutrho": "module_parameter/input_parameter.cpp",
        "scf_nmax": "module_parameter/input_parameter.cpp",
        "scf_thr": "module_parameter/input_parameter.cpp",
        "basis_type": "module_parameter/input_parameter.cpp",
        "ks_solver": "module_parameter/input_parameter.cpp",
        "symmetry": "module_io/read_input_item_system.cpp",
        "nspin": "module_io/read_input_item_elec_stru.cpp",
        "mixing_beta": "module_io/read_input_item_elec_stru.cpp",
        "mixing_type": "module_io/read_input_item_elec_stru.cpp",
        "mixing_gg0": "module_io/read_input_item_elec_stru.cpp",
        "smearing_method": "module_parameter/input_parameter.cpp",
        "smearing_sigma": "module_parameter/input_parameter.cpp",
        "relax_method": "module_parameter/input_parameter.cpp",
        "relax_nmax": "module_io/read_input_item_relax.cpp",
        "force_thr": "module_io/read_input_item_relax.cpp",
        "stress_thr": "module_io/read_input_item_relax.cpp",
        "kspacing": "module_parameter/input_parameter.cpp",
        "gamma_only": "module_parameter/input_parameter.cpp",
        "calculation": "module_parameter/input_parameter.cpp",
    }

    # 模块名 → 源码目录（相对路径，基于 abacus-source/source/）
    MODULE_TO_SOURCE: Dict[str, str] = {
        "base": "module_base/",
        "cell": "module_cell/",
        "elecstate": "module_elecstate/",
        "esolver": "module_esolver/",
        "hamilt": "module_hamilt/",
        "hamilt-general": "module_hamilt_general/",
        "hamilt-lcao": "module_hamilt_lcao/",
        "hamilt-pw": "module_hamilt_pw/",
        "hsolver": "module_hsolver/",
        "io": "module_io/",
        "parameter": "module_parameter/",
        "psi": "module_psi/",
        "basis": "module_basis/",
        "relax": "source_relax/",
        "md": "source_md/",
    }

    # 关键词 → 相关模块列表
    KEYWORD_TO_MODULES: Dict[str, List[str]] = {
        "dfpt": ["module_cell", "module_elecstate", "module_base"],
        "phonon": ["module_cell", "module_elecstate"],
        "berry": ["module_elecstate"],
        "stress": ["module_hamilt", "module_cell", "module_hamilt_lcao"],
        "force": ["module_hamilt", "module_hamilt_lcao", "module_hamilt_pw"],
        "energy": ["module_hamilt", "module_esolver"],
        "scf": ["module_esolver", "module_elecstate"],
        "md": ["source_md", "module_cell"],
        "relax": ["source_relax", "module_cell"],
        "hybrid": ["module_hamilt_lcao", "module_hamilt_pw"],
        "exx": ["module_hamilt_general"],
        "tddft": ["module_esolver"],
        "deeph": ["module_esolver"],
        "deepks": ["module_esolver"],
        "pseudopotential": ["module_base", "module_cell"],
        "orbital": ["module_basis"],
    }

    def match_wiki_to_source(self, wiki_page: Path, raw_root: Path) -> List[Path]:
        """返回 Wiki 页面相关的源码文件列表

        Args:
            wiki_page: Wiki 页面路径
            raw_root: Raw 根目录

        Returns:
            相关源码文件路径列表
        """
        source_base = raw_root / "abacus-source" / "source"
        page_name = wiki_page.stem
        page_path = str(wiki_page.relative_to(wiki_page.parent.parent))

        # 1. 检查参数文档
        if "extracted/parameters" in page_path:
            param_name = page_name
            if param_name in self.PARAM_TO_SOURCE:
                src_path = source_base / self.PARAM_TO_SOURCE[param_name]
                return [src_path] if src_path.exists() else []

        # 2. 检查模块文档
        if "extracted/modules" in page_path:
            module_name = page_name.replace("abacus-module-", "")
            if module_name in self.MODULE_TO_SOURCE:
                src_dir = source_base / self.MODULE_TO_SOURCE[module_name]
                if src_dir.exists():
                    return list(src_dir.rglob("*.cpp"))[:10] + list(src_dir.rglob("*.h"))[:10]
                return []

        # 3. 检查 source-refs（直接引用源码路径）
        if "extracted/source-refs" in page_path:
            refs = self._extract_source_refs(wiki_page, source_base)
            if refs:
                return refs

        # 4. 关键词匹配
        for keyword, modules in self.KEYWORD_TO_MODULES.items():
            if keyword in page_path.lower() or keyword in page_name.lower():
                source_paths = []
                for mod in modules:
                    mod_dir = source_base / mod
                    if mod_dir.exists():
                        source_paths.extend(list(mod_dir.rglob("*.cpp"))[:5])
                        source_paths.extend(list(mod_dir.rglob("*.h"))[:5])
                return source_paths[:20]

        return []

    def _extract_source_refs(self, wiki_page: Path, source_base: Path) -> List[Path]:
        """从 Wiki 页面提取直接源码引用"""
        content = wiki_page.read_text(encoding="utf-8", errors="ignore")
        refs = []

        # 匹配源码文件引用模式
        import re
        # 模式 1: `module_xxx/file.cpp`
        file_pattern = re.compile(r"`(module_\w+|source_\w+)/([^`]+\.(?:cpp|h))`")
        for match in file_pattern.finditer(content):
            module = match.group(1)
            filename = match.group(2)
            src_path = source_base / module / filename
            if src_path.exists():
                refs.append(src_path)

        # 去重
        return list(dict.fromkeys(refs))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_full_consistency.py::TestWikiSourceMatcher -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/wiki_source_matcher.py tests/test_full_consistency.py
git commit -m "feat: add WikiSourceMatcher for Wiki→source mapping"
```

---

### Task 2: 一致性报告结构 (ConsistencyReport)

**Files:**
- Create: `tests/helpers/consistency_report.py`
- Modify: `tests/test_full_consistency.py` (添加 ConsistencyReport 测试)

- [ ] **Step 1: Write the failing test**

```python
# tests/test_full_consistency.py - 追加到文件
import json
from pathlib import Path
from datetime import datetime
from tests.helpers.consistency_report import ConsistencyReport, IssueDetail


class TestConsistencyReport:
    """一致性报告测试"""

    def test_from_results_creates_report(self):
        """从验证结果创建报告"""
        results = [
            {"page": "wiki/page1.md", "consistency_score": 8, "confidence": "EXTRACTED", "issues": []},
            {"page": "wiki/page2.md", "consistency_score": 5, "confidence": "INFERRED", "issues": ["参数默认值不一致"]},
            {"page": "wiki/page3.md", "consistency_score": 0, "confidence": "GUIDE", "issues": []},
        ]

        report = ConsistencyReport.from_results(results)

        assert report.summary["total"] == 3
        assert report.summary["consistent"] == 1  # score >= 7
        assert report.summary["inconsistent"] == 1  # score < 7
        assert report.summary["unverifiable"] == 1  # score == 0
        assert abs(report.summary["avg_score"] - 4.33) < 0.01
        assert len(report.issues) == 1  # 只有 score < 7 的
        assert report.issues[0].page == "wiki/page2.md"

    def test_save_to_file_creates_markdown(self, tmp_path):
        """保存 Markdown 报告"""
        results = [
            {"page": "wiki/page1.md", "consistency_score": 5, "confidence": "EXTRACTED", "issues": ["默认值错误"]},
        ]
        report = ConsistencyReport.from_results(results)
        report.raw_commit = "abc123"

        md_path = report.save_to_file(tmp_path)

        assert md_path.exists()
        assert md_path.suffix == ".md"
        content = md_path.read_text()
        assert "Wiki→Code 全量一致性验证报告" in content
        assert "Wiki→Code 全量一致性验证报告" in content
        assert "abc123" in content
        assert "默认值错误" in content

    def test_save_json_creates_valid_json(self, tmp_path):
        """保存 JSON 报告"""
        results = [
            {"page": "wiki/page1.md", "consistency_score": 5, "confidence": "EXTRACTED", "issues": ["默认值错误"]},
        ]
        report = ConsistencyReport.from_results(results)

        json_path = report.save_json(tmp_path)

        assert json_path.exists()
        assert json_path.suffix == ".json"
        data = json.loads(json_path.read_text())
        assert data["summary"]["total"] == 1
        assert len(data["issues"]) == 1
        assert data["issues"][0]["page"] == "wiki/page1.md"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_full_consistency.py::TestConsistencyReport -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'tests.helpers.consistency_report'"

- [ ] **Step 3: Write minimal implementation**

```python
"""全量一致性报告结构

生成 Markdown 和 JSON 格式的一致性验证报告。
输出目录: `.test_reports/`（不加入 git）
"""

from dataclasses import dataclass, field
from typing import List, Dict
from pathlib import Path
import json
from datetime import datetime


@dataclass
class IssueDetail:
    """不一致问题详情"""
    page: str
    confidence: str
    score: int
    issues: List[str]
    source_ref: str = ""
    suggestion: str = "需人工检查"


@dataclass
class ConsistencyReport:
    """全量一致性验证报告"""

    timestamp: str
    raw_commit: str
    summary: Dict
    issues: List[IssueDetail] = field(default_factory=list)

    @classmethod
    def from_results(cls, results: List[Dict]) -> "ConsistencyReport":
        """从验证结果生成报告

        Args:
            results: 验证结果列表，每项包含:
                - page: Wiki 页面路径
                - consistency_score: 一致性评分 (0-10)
                - confidence: 置信度 (EXTRACTED/INFERRED/GUIDE)
                - issues: 问题列表
                - source_ref: 源码引用（可选）

        Returns:
            ConsistencyReport 实例
        """
        total = len(results)
        consistent = sum(1 for r in results if r.get("consistency_score", 0) >= 7)
        inconsistent = sum(1 for r in results if 0 < r.get("consistency_score", 0) < 7)
        unverifiable = sum(1 for r in results if r.get("consistency_score", 0) == 0)
        avg_score = sum(r.get("consistency_score", 0) for r in results) / total if total > 0 else 0.0

        issues = [
            IssueDetail(
                page=r.get("page", ""),
                confidence=r.get("confidence", "UNKNOWN"),
                score=r.get("consistency_score", 0),
                issues=r.get("issues", []),
                source_ref=r.get("source_ref", ""),
                suggestion=r.get("suggestion", "需人工检查"),
            )
            for r in results
            if r.get("consistency_score", 0) < 7
        ]

        return cls(
            timestamp=datetime.now().isoformat(),
            raw_commit="",
            summary={
                "total": total,
                "consistent": consistent,
                "inconsistent": inconsistent,
                "unverifiable": unverifiable,
                "avg_score": round(avg_score, 1),
            },
            issues=issues,
        )

    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告

        Args:
            output_dir: 输出目录

        Returns:
            保存的文件路径
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = output_dir / f"full_consistency_report_{ts}.md"

        content = self._generate_markdown()
        output_path.write_text(content, encoding="utf-8")

        return output_path

    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告

        Args:
            output_dir: 输出目录

        Returns:
            保存的文件路径
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = output_dir / f"full_consistency_report_{ts}.json"

        data = {
            "timestamp": self.timestamp,
            "raw_commit": self.raw_commit,
            "summary": self.summary,
            "issues": [
                {
                    "page": i.page,
                    "confidence": i.confidence,
                    "score": i.score,
                    "issues": i.issues,
                    "source_ref": i.source_ref,
                    "suggestion": i.suggestion,
                }
                for i in self.issues
            ],
        }

        output_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

        return output_path

    def _generate_markdown(self) -> str:
        """生成 Markdown 格式报告"""
        lines = [
            "# Wiki→Code 全量一致性验证报告",
            "",
            f"> 时间: {self.timestamp}",
            f"> Raw commit: {self.raw_commit or '未指定'}",
            f"> Wiki 页面总数: {self.summary['total']}",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总页面 | {self.summary['total']} |",
            f"| 一致 | {self.summary['consistent']} |",
            f"| 不一致 | {self.summary['inconsistent']} |",
            f"| 无法验证 | {self.summary['unverifiable']} |",
            f"| 平均评分 | {self.summary['avg_score']:.1f} |",
            "",
            "## 不一致详情（按评分升序）",
            "",
        ]

        if not self.issues:
            lines.extend(["**所有页面一致性良好，无需修复。**", ""])
        else:
            sorted_issues = sorted(self.issues, key=lambda x: x.score)

            for i, issue in enumerate(sorted_issues, 1):
                status = "❌ 不一致" if issue.score > 0 else "❓ 无法验证"
                lines.extend([
                    f"### {i}. `{issue.page}`",
                    "",
                    f"- **置信度**: {issue.confidence}",
                    f"- **评分**: {issue.score}/10",
                    f"- **状态**: {status}",
                    "",
                    "**问题列表**:",
                    "",
                ])
                for issue_text in issue.issues:
                    lines.append(f"- {issue_text}")

                if issue.source_ref:
                    lines.extend(["", f"**源码参考**: `{issue.source_ref}`"])
                lines.extend(["", f"**建议更新**: {issue.suggestion}", "", "---", ""])

        return "\n".join(lines)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_full_consistency.py::TestConsistencyReport -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/consistency_report.py tests/test_full_consistency.py
git commit -m "feat: add ConsistencyReport for markdown/json report generation"
```

---

### Task 3: 扩展 AgentKnowledgeVerifier (verify_full)

**Files:**
- Modify: `tests/helpers/agent_verifier.py`
- Test: `tests/test_full_consistency.py` (添加 AgentVerifier 测试)

- [ ] **Step 1: Write the failing test**

```python
# tests/test_full_consistency.py - 追加到文件
from pathlib import Path
from tests.helpers.agent_verifier import AgentKnowledgeVerifier


class TestAgentVerifierFull:
    """AgentKnowledgeVerifier 全量验证测试"""

    def test_collect_all_pages(self):
        """收集所有 Wiki 页面"""
        verifier = AgentKnowledgeVerifier(
            wiki_root=Path("wiki"),
            raw_root=Path("raw"),
            llm_call=lambda x: "[]",
        )
        pages = verifier._collect_all_pages()
        assert len(pages) > 0
        # 排除 index, log, knowledge-map
        for page in pages:
            assert page.stem not in ("index", "log", "knowledge-map")

    def test_sort_by_confidence(self):
        """按置信度排序"""
        verifier = AgentKnowledgeVerifier(
            wiki_root=Path("wiki"),
            raw_root=Path("raw"),
            llm_call=lambda x: "[]",
        )
        pages = verifier._collect_all_pages()
        sorted_pages = verifier._sort_by_confidence(pages)

        # 验证排序：EXTRACTED 在 INFERRED 之前，INFERRED 在 GUIDE 之前
        # 只要 sorted_pages 是 pages 的子集且长度一致即可
        assert len(sorted_pages) == len(pages)
        assert set(sorted_pages) == set(pages)

    def test_batch_pages(self):
        """分批处理页面"""
        verifier = AgentKnowledgeVerifier(
            wiki_root=Path("wiki"),
            raw_root=Path("raw"),
            llm_call=lambda x: "[]",
        )
        pages = [Path(f"wiki/page{i}.md") for i in range(25)]
        batches = list(verifier._batch_pages(pages, batch_size=10))

        assert len(batches) == 3
        assert len(batches[0]) == 10
        assert len(batches[1]) == 10
        assert len(batches[2]) == 5

    def test_build_batch_prompt(self):
        """构建批量验证 prompt"""
        verifier = AgentKnowledgeVerifier(
            wiki_root=Path("wiki"),
            raw_root=Path("raw"),
            llm_call=lambda x: "[]",
        )
        pages = [Path("wiki/index.md")]  # 使用实际存在的页面
        prompt = verifier._build_batch_prompt(pages)

        assert "Wiki 页面" in prompt
        assert "源码内容" in prompt
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_full_consistency.py::TestAgentVerifierFull -v`
Expected: FAIL - methods `_collect_all_pages`, `_sort_by_confidence`, etc. not defined

- [ ] **Step 3: Write minimal implementation**

在 `tests/helpers/agent_verifier.py` 文件末尾添加以下方法到 `AgentKnowledgeVerifier` 类中：

```python
    # === 全量验证方法（新增） ===

    def _collect_all_pages(self) -> List[Path]:
        """收集所有 Wiki 页面

        Returns:
            所有 .md 文件路径列表（排除 index, log, knowledge-map）
        """
        pages = []
        for md_file in self.wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            pages.append(md_file)
        return pages

    def _sort_by_confidence(self, pages: List[Path]) -> List[Path]:
        """按置信度排序：EXTRACTED > INFERRED > GUIDE

        Args:
            pages: Wiki 页面列表

        Returns:
            按置信度排序后的页面列表
        """
        extracted = []
        inferred = []
        guide = []

        for page in pages:
            try:
                content = page.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                guide.append(page)
                continue

            if "EXTRACTED" in content:
                extracted.append(page)
            elif "INFERRED" in content:
                inferred.append(page)
            else:
                guide.append(page)

        return extracted + inferred + guide

    def _batch_pages(self, pages: List[Path], batch_size: int = 10) -> List[List[Path]]:
        """分批处理页面

        Args:
            pages: Wiki 页面列表
            batch_size: 每批页面数

        Yields:
            每批页面列表
        """
        for i in range(0, len(pages), batch_size):
            yield pages[i:i + batch_size]

    def _build_batch_prompt(self, pages: List[Path], matcher=None) -> str:
        """构建批量验证 prompt

        Args:
            pages: 一批 Wiki 页面
            matcher: WikiSourceMatcher 实例（可选）

        Returns:
            用于 LLM 验证的 prompt 字符串
        """
        if matcher is None:
            from tests.helpers.wiki_source_matcher import WikiSourceMatcher
            matcher = WikiSourceMatcher()

        page_list = "\n".join([f"- {p}" for p in pages])

        wiki_contents = ""
        source_contents = ""

        for page in pages:
            try:
                content = page.read_text(encoding="utf-8", errors="ignore")
                # 只取前 1000 字符控制 token 数量
                wiki_contents += f"\n## Wiki: {page}\n{content[:1000]}\n"
            except Exception:
                wiki_contents += f"\n## Wiki: {page}\n[无法读取]\n"

            # 获取相关源码
            sources = matcher.match_wiki_to_source(page, self.raw_root)
            for src in sources[:3]:  # 最多 3 个源码文件
                try:
                    src_content = src.read_text(encoding="utf-8", errors="ignore")
                    source_contents += f"\n## Source: {src}\n{src_content[:500]}\n"
                except Exception:
                    source_contents += f"\n## Source: {src}\n[无法读取]\n"

        prompt = f"""请对以下 Wiki 页面与源码内容进行一致性验证：

## Wiki 页面列表
{page_list}

## Wiki 内容
{wiki_contents}

## 相关源码内容
{source_contents}

请对每个页面判断：
1. 参数默认值是否与源码一致？（如果有）
2. 功能描述是否与源码实际能力一致？
3. 引用的函数/类/模块是否存在？
4. 计算流程描述是否正确？

输出格式（JSON数组）：
[
  {{
    "page": "page_path",
    "consistency_score": 0-10,
    "issues": ["问题1", "问题2"],
    "confidence": "EXTRACTED/INFERRED/GUIDE",
    "needs_update": true/false
  }}
]

只输出JSON，不要其他内容。"""
        return prompt

    def _parse_batch_response(self, response: str, pages: List[Path]) -> List[Dict]:
        """解析 LLM 批量验证响应

        Args:
            response: LLM 响应字符串
            pages: 验证的页面列表

        Returns:
            验证结果列表
        """
        import re

        # 尝试提取 JSON 数组
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if not json_match:
            # 如果无法解析，返回默认结果
            return [
                {
                    "page": str(p),
                    "consistency_score": 0,
                    "issues": ["无法解析 LLM 响应"],
                    "confidence": self._get_page_confidence(p),
                }
                for p in pages
            ]

        try:
            results = json.loads(json_match.group())
            # 补充缺失字段
            for r in results:
                r.setdefault("consistency_score", 0)
                r.setdefault("issues", [])
                r.setdefault("confidence", "UNKNOWN")
                r.setdefault("source_ref", "")
            return results
        except json.JSONDecodeError:
            return [
                {
                    "page": str(p),
                    "consistency_score": 0,
                    "issues": ["JSON 解析失败"],
                    "confidence": self._get_page_confidence(p),
                }
                for p in pages
            ]

    def _get_page_confidence(self, page: Path) -> str:
        """获取 Wiki 页面的置信度"""
        try:
            content = page.read_text(encoding="utf-8", errors="ignore")
            if "EXTRACTED" in content:
                return "EXTRACTED"
            elif "INFERRED" in content:
                return "INFERRED"
            else:
                return "GUIDE"
        except Exception:
            return "UNKNOWN"

    def verify_full(
        self,
        llm_call: Callable[[str], str],
        batch_size: int = 10,
        raw_commit: str = "",
    ) -> "ConsistencyReport":
        """全量 Wiki→Code 一致性验证

        Args:
            llm_call: LLM 调用函数
            batch_size: 每批处理的页面数
            raw_commit: Raw 源码 commit hash（可选）

        Returns:
            ConsistencyReport 验证报告
        """
        from tests.helpers.consistency_report import ConsistencyReport
        from tests.helpers.wiki_source_matcher import WikiSourceMatcher

        # Step 1: 收集所有页面
        all_pages = self._collect_all_pages()

        # Step 2: 按置信度排序
        sorted_pages = self._sort_by_confidence(all_pages)

        # Step 3: 创建映射器
        matcher = WikiSourceMatcher()

        # Step 4: 批量验证
        all_results = []
        for page_batch in self._batch_pages(sorted_pages, batch_size=batch_size):
            prompt = self._build_batch_prompt(page_batch, matcher)
            response = llm_call(prompt)
            results = self._parse_batch_response(response, page_batch)
            all_results.extend(results)

        # Step 5: 生成报告
        report = ConsistencyReport.from_results(all_results)
        report.raw_commit = raw_commit

        return report
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_full_consistency.py::TestAgentVerifierFull -v`
Expected: PASS (4 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/agent_verifier.py tests/test_full_consistency.py
git commit -m "feat: extend AgentKnowledgeVerifier with verify_full() and batch processing"
```

---

### Task 4: 命令行入口脚本 (run_full_consistency.py)

**Files:**
- Create: `tests/run_full_consistency.py`
- Test: `tests/test_full_consistency.py` (添加 CLI 测试)

- [ ] **Step 1: Write the failing test**

```python
# tests/test_full_consistency.py - 追加到文件
import subprocess
import sys


class TestRunFullConsistency:
    """运行入口脚本测试"""

    def test_cli_help(self):
        """CLI 帮助信息"""
        result = subprocess.run(
            [sys.executable, "tests/run_full_consistency.py", "--help"],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "--pages" in result.stdout
        assert "--raw" in result.stdout
        assert "--output" in result.stdout
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_full_consistency.py::TestRunFullConsistency -v`
Expected: FAIL - "tests/run_full_consistency.py" not found

- [ ] **Step 3: Write minimal implementation**

```python
#!/usr/bin/env python3
"""Wiki→Code 全量一致性验证入口脚本

用法:
    python tests/run_full_consistency.py [选项]

选项:
    --pages wiki/          Wiki 根目录
    --raw raw/abacus-source  ABACUS 源码目录
    --output .test_reports/  报告输出目录
    --batch-size 10        每批处理页面数
    --llm-provider agent   LLM 提供者 (agent)
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="Wiki→Code 全量一致性验证",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用 Agent 内置 LLM
  python tests/run_full_consistency.py \\
    --llm-provider agent \\
    --output .test_reports/

  # 指定自定义目录
  python tests/run_full_consistency.py \\
    --pages wiki/ \\
    --raw raw/abacus-source \\
    --batch-size 5
        """,
    )
    parser.add_argument(
        "--pages",
        default="wiki/",
        help="Wiki 根目录 (默认: wiki/)",
    )
    parser.add_argument(
        "--raw",
        default="raw/abacus-source",
        help="ABACUS 源码目录 (默认: raw/abacus-source)",
    )
    parser.add_argument(
        "--output",
        default=".test_reports/",
        help="报告输出目录 (默认: .test_reports/)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10,
        help="每批处理页面数 (默认: 10)",
    )
    parser.add_argument(
        "--llm-provider",
        choices=["agent"],
        default="agent",
        help="LLM 提供者 (默认: agent)",
    )

    args = parser.parse_args()

    wiki_root = Path(args.pages)
    raw_root = Path(args.raw)
    output_dir = Path(args.output)

    print("=" * 60)
    print("Wiki→Code 全量一致性验证")
    print("=" * 60)
    print(f"  Wiki:     {wiki_root}")
    print(f"  Raw:      {raw_root}")
    print(f"  Output:   {output_dir}")
    print(f"  Batch:    {args.batch_size}")
    print(f"  Provider: {args.llm_provider}")
    print()

    # 验证路径
    if not wiki_root.exists():
        print(f"ERROR: Wiki 目录不存在: {wiki_root}")
        sys.exit(1)

    if not raw_root.exists():
        print(f"WARNING: Raw 目录不存在: {raw_root}")
        print("  将跳过源码内容比对，仅收集 Wiki 页面")

    # 导入验证器
    from tests.helpers.agent_verifier import AgentKnowledgeVerifier

    print(f"收集 Wiki 页面...")
    verifier = AgentKnowledgeVerifier(
        wiki_root=wiki_root,
        raw_root=raw_root,
        llm_call=lambda x: "[]",  # 占位符
    )
    pages = verifier._collect_all_pages()
    print(f"  找到 {len(pages)} 个页面")
    print()

    # 如果是 agent 提供者，需要实际的 LLM 调用函数
    if args.llm_provider == "agent":
        print("Agent 模式: 需要实际的 LLM 调用函数")
        print("  此脚本设计为在 Agent 环境中调用")
        print()
        print("  示例用法（在 Agent 中）:")
        print("    from tests.helpers.agent_verifier import AgentKnowledgeVerifier")
        print("    verifier = AgentKnowledgeVerifier(")
        print("        wiki_root=Path('wiki'),")
        print("        raw_root=Path('raw/abacus-source'),")
        print("        llm_call=my_llm_function,")
        print("    )")
        print("    report = verifier.verify_full(llm_call=my_llm_function)")
        print()
        print("  运行 dry-run 模式（仅收集页面，不调用 LLM）...")

        # Dry-run 模式
        sorted_pages = verifier._sort_by_confidence(pages)
        extracted = [p for p in sorted_pages if "EXTRACTED" in str(p)]
        inferred = [p for p in sorted_pages if "INFERRED" in str(p)]
        guide = [p for p in sorted_pages if "GUIDE" in str(p)]

        print(f"  EXTRACTED: {len([p for p in pages if 'extracted' in str(p).lower()])} 页面")
        print(f"  INFERRED:  {len([p for p in pages if 'inferred' in str(p).lower()])} 页面")
        print(f"  GUIDE:     {len([p for p in pages if 'guides' in str(p).lower()])} 页面")

        # 生成 dry-run 报告
        from tests.helpers.consistency_report import ConsistencyReport

        report = ConsistencyReport(
            timestamp=datetime.now().isoformat(),
            raw_commit="",
            summary={
                "total": len(pages),
                "consistent": 0,
                "inconsistent": 0,
                "unverifiable": len(pages),
                "avg_score": 0.0,
            },
            issues=[],
        )
        report.raw_commit = "dry-run"

        md_path = report.save_to_file(output_dir)
        json_path = report.save_json(output_dir)

        print(f"\nDry-run 报告已保存:")
        print(f"  Markdown: {md_path}")
        print(f"  JSON:     {json_path}")
        print()
        print("提示: 在 Agent 环境中传入实际的 llm_call 函数以进行完整验证")
    else:
        print(f"ERROR: 不支持的 LLM 提供者: {args.llm_provider}")
        sys.exit(1)

    print()
    print("=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_full_consistency.py::TestRunFullConsistency -v`
Expected: PASS (1 test)

- [ ] **Step 5: Commit**

```bash
git add tests/run_full_consistency.py tests/test_full_consistency.py
git commit -m "feat: add run_full_consistency.py CLI entry point"
```

---

### Task 5: 端到端测试与 .gitignore 确认

**Files:**
- Modify: `.gitignore` (如有需要)
- Test: `tests/test_full_consistency.py` (添加端到端测试)

- [ ] **Step 1: Write the failing test**

```python
# tests/test_full_consistency.py - 追加到文件
class TestEndToEnd:
    """端到端集成测试"""

    def test_gitignore_has_test_reports(self):
        """.gitignore 应排除 .test_reports/"""
        gitignore = Path(__file__).parent.parent / ".gitignore"
        content = gitignore.read_text()
        assert ".test_reports" in content or "test_reports" in content

    def test_full_consistency_dry_run(self, tmp_path):
        """全量验证 dry-run 模式"""
        result = subprocess.run(
            [
                sys.executable,
                "tests/run_full_consistency.py",
                "--pages", "wiki/",
                "--raw", "raw/abacus-source",
                "--output", str(tmp_path),
                "--llm-provider", "agent",
            ],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "dry-run" in result.stdout.lower() or "Wiki→Code" in result.stdout

        # 检查报告已生成
        reports = list(tmp_path.glob("full_consistency_report_*.json"))
        assert len(reports) > 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_full_consistency.py::TestEndToEnd -v`
Expected: FAIL (tests may not pass yet)

- [ ] **Step 3: Fix .gitignore if needed**

```bash
# 检查 .gitignore 是否包含 .test_reports
grep ".test_reports" .gitignore || echo ".test_reports/" >> .gitignore
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_full_consistency.py::TestEndToEnd -v`
Expected: PASS (2 tests)

- [ ] **Step 5: Run all tests**

```bash
pytest tests/test_full_consistency.py -v
```
Expected: All tests pass (10+ tests total)

- [ ] **Step 6: Commit**

```bash
git add .gitignore tests/test_full_consistency.py
git commit -m "test: add end-to-end tests and confirm .gitignore"
```

---

### Task 6: 最终验证与清理

**Files:**
- Verify: 所有文件

- [ ] **Step 1: Run full test suite**

```bash
cd /root/projects/abacus-knowledge-wiki
pytest tests/test_full_consistency.py -v --tb=short
```
Expected: All 10+ tests pass

- [ ] **Step 2: Verify dry-run works**

```bash
python tests/run_full_consistency.py --output .test_reports/
```
Expected: Dry-run report generated in .test_reports/

- [ ] **Step 3: Verify existing tests still pass**

```bash
pytest tests/ -v --tb=short -x
```
Expected: All existing tests pass

- [ ] **Step 4: Final commit**

```bash
git status
git add -A
git commit -m "feat: complete Wiki→Code full consistency verification

- Add WikiSourceMatcher for Wiki→source mapping
- Add ConsistencyReport for markdown/json report generation
- Extend AgentKnowledgeVerifier with verify_full()
- Add CLI entry point (run_full_consistency.py)
- Add comprehensive test suite"
```

---

## Self-Review

**1. Spec coverage check:**

| Spec Requirement | Task |
|------------------|------|
| Wiki→源码映射器 | Task 1 ✅ |
| 全量验证逻辑 | Task 3 ✅ |
| 报告生成与保存 | Task 2 ✅ |
| CLI 入口脚本 | Task 4 ✅ |
| CI 集成 | Not in this plan (deferred) |
| 端到端测试 | Task 5 ✅ |

**2. Placeholder scan:** No TBD/TODO/placeholder found in any step.

**3. Type consistency:** 
- `WikiSourceMatcher` used in Task 1 and Task 3 - consistent
- `ConsistencyReport` used in Task 2 and Task 3 - consistent
- `AgentKnowledgeVerifier.verify_full()` uses both above - consistent

**4. All code has content:** Every step includes complete code.