# 方案C：代码为真相源 + PDF增量补充 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现代码为真相源 + PDF 增量补充的知识融合系统，以代码 AST 提取为 Wiki 真相源，PDF 文档作为补充说明注入，检测并报告代码与 PDF 的冲突。

**Architecture:** 新增 PdfExtractor（PDF 知识提取）、ConflictDetector（冲突检测）、KnowledgeFuser（知识融合）、ConflictReport（冲突报告）四个组件，修改 wiki_source_matcher.py 增加 PDF→Wiki 匹配逻辑。

**Tech Stack:** Python, pathlib, re, dataclasses, pytest

---

## File Structure

| 文件 | 类型 | 责任 |
|------|------|------|
| `tests/helpers/pdf_extractor.py` | 新增 | 从 PDF 全文提取结构化知识，匹配到 Wiki 页面 |
| `tests/helpers/conflict_detector.py` | 新增 | 检测代码 vs PDF 冲突（默认值、功能描述、参数存在性） |
| `tests/helpers/knowledge_fuser.py` | 新增 | 融合代码+PDF 知识到单一 Wiki 页面 |
| `tests/helpers/conflict_report.py` | 新增 | 生成 PDF vs 代码冲突报告（Markdown + JSON） |
| `tests/helpers/wiki_source_matcher.py` | 修改 | 增加 PDF→Wiki 页面匹配方法 |
| `tests/test_pdf_integration.py` | 新增 | 单元测试 |

---

### Task 1: PdfExtractor - PDF 知识提取与匹配

**Files:**
- Create: `tests/helpers/pdf_extractor.py`
- Test: `tests/test_pdf_integration.py::TestPdfExtractor`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pdf_integration.py
import pytest
from pathlib import Path
from tests.helpers.pdf_extractor import PdfExtractor, PdfKnowledge


class TestPdfExtractor:
    """PDF 知识提取测试"""

    @pytest.fixture
    def extractor(self):
        return PdfExtractor()

    @pytest.fixture
    def sample_pdf_text(self):
        return """
## 2.3 平面波基组

平面波基组的精度由 ecutwfc 参数控制。推荐默认值为 50 Ry（PW基组）或 100 Ry（LCAO基组）。

ecutwfc = 50 Ry

该参数影响截断能平面波基组的精度。较高的 ecutwfc 值意味着更精确但更耗时的计算。

## 2.4 结构优化

relax_cg_thr 参数用于控制共轭梯度算法的收敛阈值，默认值为 0.1。

relax_cg_thr = 0.1

当原子间最大力小于该阈值时，结构优化认为已收敛。
        """

    def test_param_name_matching(self, extractor, sample_pdf_text, tmp_path):
        """参数名精确匹配"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")
        (wiki_root / "relax_cg_thr.md").write_text("# relax_cg_thr\n")

        knowledges = extractor.extract_and_match(sample_pdf_text, wiki_root.parent.parent.parent)

        # 应匹配到 ecutwfc 和 relax_cg_thr
        matched_params = [k.param_name for k in knowledges]
        assert "ecutwfc" in matched_params
        assert "relax_cg_thr" in matched_params

    def test_pdf_knowledge_structure(self, extractor, sample_pdf_text, tmp_path):
        """PDF 知识数据结构"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        knowledges = extractor.extract_and_match(sample_pdf_text, wiki_root.parent.parent.parent)

        ecutwfc_knowledge = [k for k in knowledges if k.param_name == "ecutwfc"][0]
        assert ecutwec_knowledge.wiki_page.name == "ecutwfc.md"
        assert "50 Ry" in ecutwfc_knowledge.value
        assert "平面波基组" in ecutwfc_knowledge.source

    def test_no_match_returns_empty(self, extractor, tmp_path):
        """无匹配时返回空列表"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)

        knowledges = extractor.extract_and_match("无相关内容", wiki_root.parent.parent.parent)
        assert knowledges == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_integration.py::TestPdfExtractor -v`
Expected: FAIL with "ModuleNotFoundError"

- [ ] **Step 3: Write minimal implementation**

```python
"""PDF 知识提取器

从 PDF 全文提取结构化知识，匹配到 Wiki 页面。
"""

from pathlib import Path
from typing import List, Dict
from dataclasses import dataclass
import re


@dataclass
class PdfKnowledge:
    """从 PDF 提取的知识"""
    param_name: str
    value: str
    source: str  # PDF 中的上下文
    wiki_page: Path


class PdfExtractor:
    """从 PDF 全文提取结构化知识"""

    # PDF 关键词 → Wiki 参数名映射
    PDF_KEYWORDS_TO_PARAM: Dict[str, str] = {
        "平面波基组.*ecutwfc": "ecutwfc",
        "电荷密度截断.*ecutrho": "ecutrho",
        "KS 求解器.*ks_solver": "ks_solver",
        "混合参数.*mixing_beta": "mixing_beta",
        "自旋极化.*nspin": "nspin",
        "对称性.*symmetry": "symmetry",
        "展宽方法.*smearing": "smearing_method",
        "结构优化.*relax_method": "relax_method",
        "共轭梯度.*relax_cg_thr": "relax_cg_thr",
        "力阈值.*force_thr": "force_thr",
        "应力阈值.*stress_thr": "stress_thr",
        "k点.*kpoints": "kpoints",
        "kspacing.*kspacing": "kspacing",
    }

    # PDF 章节 → Wiki 页面映射
    PDF_CHAPTER_TO_WIKI: Dict[str, str] = {
        "平面波基组": "ecutwfc",
        "电荷密度截断": "ecutrho",
        "KS 求解器": "ks_solver",
        "混合参数": "mixing_beta",
        "自旋极化": "nspin",
        "对称性": "symmetry",
        "展宽方法": "smearing_method",
        "结构优化": "relax_method",
        "分子动力学": "md_nstep",
        "弛豫方法": "relax_method",
    }

    def extract_and_match(self, pdf_text: str, wiki_root: Path) -> List[PdfKnowledge]:
        """从 PDF 提取知识并匹配到 Wiki 页面

        Args:
            pdf_text: PDF 全文文本
            wiki_root: Wiki 根目录

        Returns:
            匹配到的 PDF 知识列表
        """
        knowledges = []
        param_pages = list((wiki_root / "extracted" / "parameters").rglob("*.md"))
        param_names = {p.stem: p for p in param_pages}

        # 方式1: 参数名精确匹配 + 值提取
        param_pattern = re.compile(r'(\w+)\s*[=:]\s*([^\n,;]{3,50})')
        for match in param_pattern.finditer(pdf_text):
            param_name = match.group(1)
            param_value = match.group(2).strip()
            if param_name in param_names:
                context = self._get_context(pdf_text, match.start(), 200)
                knowledges.append(PdfKnowledge(
                    param_name=param_name,
                    value=param_value,
                    source=context,
                    wiki_page=param_names[param_name],
                ))

        # 方式2: 章节标题匹配
        for chapter, wiki_name in self.PDF_CHAPTER_TO_WIKI.items():
            if wiki_name in param_names:
                chapter_pattern = re.compile(rf'##?\s*.*{chapter}.*?\n(.*?)(?=\n##|\Z)', re.DOTALL)
                chapter_match = chapter_pattern.search(pdf_text)
                if chapter_match:
                    chapter_content = chapter_match.group(1)[:300]
                    knowledges.append(PdfKnowledge(
                        param_name=wiki_name,
                        value=None,
                        source=chapter_content,
                        wiki_page=param_names[wiki_name],
                    ))

        # 方式3: 关键词匹配
        for pattern, param_name in self.PDF_KEYWORDS_TO_PARAM.items():
            if param_name in param_names:
                match = re.search(pattern, pdf_text, re.IGNORECASE)
                if match:
                    context = self._get_context(pdf_text, match.start(), 200)
                    knowledges.append(PdfKnowledge(
                        param_name=param_name,
                        value=None,
                        source=context,
                        wiki_page=param_names[param_name],
                    ))

        # 去重
        return self._deduplicate(knowledges)

    def _get_context(self, text: str, pos: int, context_size: int) -> str:
        """获取匹配位置周围的上下文"""
        start = max(0, pos - context_size // 2)
        end = min(len(text), pos + context_size // 2)
        return text[start:end].strip()

    def _deduplicate(self, knowledges: List[PdfKnowledge]) -> List[PdfKnowledge]:
        """去重：同一参数只保留一个条目"""
        seen = set()
        result = []
        for k in knowledges:
            if k.param_name not in seen:
                seen.add(k.param_name)
                result.append(k)
        return result
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_pdf_integration.py::TestPdfExtractor -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/pdf_extractor.py tests/test_pdf_integration.py
git commit -m "feat: add PdfExtractor for PDF knowledge extraction and matching"
```

---

### Task 2: ConflictDetector - 冲突检测

**Files:**
- Create: `tests/helpers/conflict_detector.py`
- Test: `tests/test_pdf_integration.py::TestConflictDetector`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pdf_integration.py - 追加
from tests.helpers.conflict_detector import ConflictDetector, Conflict


class TestConflictDetector:
    """冲突检测测试"""

    @pytest.fixture
    def detector(self):
        return ConflictDetector()

    def test_default_value_conflict(self, detector):
        """默认值冲突检测"""
        code_value = "0"
        pdf_value = "50 Ry"

        conflicts = detector.detect("ecutwfc", code_value, pdf_value)

        assert len(conflicts) == 1
        assert conflicts[0].param_name == "ecutwfc"
        assert conflicts[0].conflict_type == "default_value"
        assert conflicts[0].code_value == "0"
        assert conflicts[0].pdf_value == "50 Ry"
        assert conflicts[0].resolution == "code_wins"

    def test_no_conflict_same_values(self, detector):
        """值相同无冲突"""
        conflicts = detector.detect("mixing_beta", "0.8", "0.8")
        assert conflicts == []

    def test_param_not_in_code(self, detector):
        """PDF 有参数，代码无"""
        conflicts = detector.detect("old_param", None, "some_value")

        assert len(conflicts) == 1
        assert conflicts[0].conflict_type == "param_not_in_code"
        assert conflicts[0].resolution == "pdf_supplement"

    def test_param_not_in_pdf(self, detector):
        """代码有参数，PDF 无"""
        conflicts = detector.detect("new_param", "value", None)
        assert conflicts == []  # 不是冲突，是代码新增
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_integration.py::TestConflictDetector -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
"""冲突检测器

检测代码 vs PDF 的冲突：默认值、功能描述、参数存在性。
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Conflict:
    """冲突详情"""
    param_name: str
    conflict_type: str  # "default_value" | "param_not_in_code" | "feature_description"
    code_value: Optional[str]
    pdf_value: Optional[str]
    resolution: str  # "code_wins" | "pdf_supplement" | "manual_review"
    description: str = ""


class ConflictDetector:
    """检测代码与 PDF 之间的冲突"""

    def detect(
        self,
        param_name: str,
        code_value: Optional[str],
        pdf_value: Optional[str],
    ) -> List[Conflict]:
        """检测单个参数的冲突

        Args:
            param_name: 参数名
            code_value: 代码中的值
            pdf_value: PDF 中的值

        Returns:
            冲突列表
        """
        conflicts = []

        # 情况1: 代码和 PDF 都有值，但不同
        if code_value and pdf_value and self._values_differ(code_value, pdf_value):
            conflicts.append(Conflict(
                param_name=param_name,
                conflict_type="default_value",
                code_value=code_value,
                pdf_value=pdf_value,
                resolution="code_wins",
                description=f"默认值冲突：代码={code_value}, PDF={pdf_value}",
            ))

        # 情况2: PDF 有参数，代码无
        elif pdf_value and not code_value:
            conflicts.append(Conflict(
                param_name=param_name,
                conflict_type="param_not_in_code",
                code_value=None,
                pdf_value=pdf_value,
                resolution="pdf_supplement",
                description=f"PDF 提及参数 {param_name}，但代码中未找到",
            ))

        # 情况3: 代码有参数，PDF 无 → 不是冲突，是代码新增

        return conflicts

    def _values_differ(self, code_val: str, pdf_val: str) -> bool:
        """判断两个值是否实质性不同"""
        # 规范化比较
        code_norm = code_val.strip().lower()
        pdf_norm = pdf_val.strip().lower()

        if code_norm == pdf_norm:
            return False

        # 数字比较（忽略单位）
        import re
        code_num = re.findall(r'[\d.]+', code_norm)
        pdf_num = re.findall(r'[\d.]+', pdf_norm)

        if code_num and pdf_num:
            try:
                return abs(float(code_num[0]) - float(pdf_num[0])) > 0.001
            except ValueError:
                pass

        return True
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_pdf_integration.py::TestConflictDetector -v`
Expected: PASS (4 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/conflict_detector.py tests/test_pdf_integration.py
git commit -m "feat: add ConflictDetector for code vs PDF conflict detection"
```

---

### Task 3: KnowledgeFuser - 知识融合

**Files:**
- Create: `tests/helpers/knowledge_fuser.py`
- Test: `tests/test_pdf_integration.py::TestKnowledgeFuser`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pdf_integration.py - 追加
from tests.helpers.knowledge_fuser import KnowledgeFuser


class TestKnowledgeFuser:
    """知识融合测试"""

    @pytest.fixture
    def fuser(self):
        return KnowledgeFuser()

    def test_fuse_code_with_pdf_supplement(self, fuser, tmp_path):
        """融合代码真相源 + PDF 补充说明"""
        wiki_page = tmp_path / "ecutwfc.md"
        wiki_page.write_text("# ecutwfc\n\n## 参数规格\n\n默认值: 0\n")

        pdf_content = "平面波基组的精度由 ecutwfc 控制。推荐值为 50 Ry。"
        conflicts = []

        result = fuser.fuse(wiki_page, pdf_content, conflicts)

        assert "📖 PDF 补充说明" in result
        assert "平面波基组" in result
        assert "默认值: 0" in result  # 代码真相保留

    def test_fuse_with_conflict_annotation(self, fuser, tmp_path):
        """融合时标注冲突"""
        wiki_page = tmp_path / "ecutwfc.md"
        wiki_page.write_text("# ecutwfc\n\n## 参数规格\n\n默认值: 0\n")

        from tests.helpers.conflict_detector import Conflict
        conflicts = [Conflict(
            param_name="ecutwfc",
            conflict_type="default_value",
            code_value="0",
            pdf_value="50 Ry",
            resolution="code_wins",
        )]
        pdf_content = "推荐值为 50 Ry。"

        result = fuser.fuse(wiki_page, pdf_content, conflicts)

        assert "⚠️ PDF 与代码差异" in result
        assert "PDF 值: 50 Ry" in result
        assert "代码值: 0" in result
        assert "默认值: 0" in result  # 代码真相保留

    def test_fuse_pdf_only_no_conflict(self, fuser, tmp_path):
        """无冲突时直接补充 PDF 内容"""
        wiki_page = tmp_path / "test.md"
        wiki_page.write_text("# test\n\n## 描述\n")

        result = fuser.fuse(wiki_page, "这是 PDF 的补充说明。", [])

        assert "📖 PDF 补充说明" in result
        assert "这是 PDF 的补充说明" in result
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_integration.py::TestKnowledgeFuser -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
"""知识融合器

将代码真相源与 PDF 补充说明融合到单一 Wiki 页面。
"""

from pathlib import Path
from typing import List
from tests.helpers.conflict_detector import Conflict


class KnowledgeFuser:
    """融合代码 + PDF 知识"""

    def fuse(
        self,
        wiki_page: Path,
        pdf_content: str,
        conflicts: List[Conflict],
    ) -> str:
        """融合知识到 Wiki 页面

        Args:
            wiki_page: Wiki 页面路径
            pdf_content: PDF 相关内容
            conflicts: 冲突列表

        Returns:
            融合后的 Wiki 内容
        """
        original = wiki_page.read_text(encoding="utf-8", errors="ignore")
        lines = original.strip().split("\n")

        # 确保有置信度标注
        if "置信度" not in original:
            lines.insert(1, "\n> 置信度: EXTRACTED (真相源: 代码)\n")

        # 添加 PDF 补充说明
        if pdf_content:
            lines.append("")
            lines.append("## 📖 PDF 补充说明")
            lines.append("")
            lines.append(pdf_content)

        # 添加冲突标注
        param_conflicts = [c for c in conflicts if c.param_name == wiki_page.stem]
        if param_conflicts:
            lines.append("")
            lines.append("## ⚠️ PDF 与代码差异")
            lines.append("")
            for conflict in param_conflicts:
                lines.append(f"- **PDF 值**: {conflict.pdf_value}")
                lines.append(f"- **代码值**: {conflict.code_value}")
                lines.append(f"- **处理**: 以代码为准")
                lines.append("")

        return "\n".join(lines)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_pdf_integration.py::TestKnowledgeFuser -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/knowledge_fuser.py tests/test_pdf_integration.py
git commit -m "feat: add KnowledgeFuser for code+PDF knowledge fusion"
```

---

### Task 4: ConflictReport - 冲突报告生成

**Files:**
- Create: `tests/helpers/conflict_report.py`
- Test: `tests/test_pdf_integration.py::TestConflictReport`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pdf_integration.py - 追加
import json
from tests.helpers.conflict_report import ConflictReport


class TestConflictReport:
    """冲突报告测试"""

    def test_report_generation(self, tmp_path):
        """生成冲突报告"""
        from tests.helpers.conflict_detector import Conflict

        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
            Conflict("relax_cg_thr", "default_value", "0.5", "0.1", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)

        assert report.summary["total"] == 2
        assert report.summary["conflicts"] == 2
        assert report.summary["code_wins"] == 2

    def test_save_markdown(self, tmp_path):
        """保存 Markdown 报告"""
        from tests.helpers.conflict_detector import Conflict

        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)
        md_path = report.save_to_file(tmp_path)

        assert md_path.exists()
        content = md_path.read_text()
        assert "PDF vs 代码 冲突报告" in content
        assert "ecutwfc" in content
        assert "50 Ry" in content

    def test_save_json(self, tmp_path):
        """保存 JSON 报告"""
        from tests.helpers.conflict_detector import Conflict

        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)
        json_path = report.save_json(tmp_path)

        data = json.loads(json_path.read_text())
        assert data["summary"]["total"] == 1
        assert len(data["conflicts"]) == 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_integration.py::TestConflictReport -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
"""冲突报告生成

生成 PDF vs 代码冲突的 Markdown 和 JSON 报告。
输出目录: `.test_reports/`（不加入 git）
"""

from dataclasses import dataclass
from typing import List, Dict
from pathlib import Path
import json
from datetime import datetime
from tests.helpers.conflict_detector import Conflict


@dataclass
class ConflictReport:
    """PDF vs 代码冲突报告"""

    timestamp: str
    summary: Dict
    conflicts: List[Conflict]

    @classmethod
    def from_conflicts(cls, conflicts: List[Conflict]) -> "ConflictReport":
        """从冲突列表生成报告"""
        total = len(conflicts)
        code_wins = sum(1 for c in conflicts if c.resolution == "code_wins")
        pdf_supplement = sum(1 for c in conflicts if c.resolution == "pdf_supplement")
        manual_review = sum(1 for c in conflicts if c.resolution == "manual_review")

        return cls(
            timestamp=datetime.now().isoformat(),
            summary={
                "total": total,
                "conflicts": total,
                "code_wins": code_wins,
                "pdf_supplement": pdf_supplement,
                "manual_review": manual_review,
            },
            conflicts=conflicts,
        )

    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"conflict_report_{ts}.md").resolve()

        lines = [
            "# PDF vs 代码 冲突报告",
            "",
            f"> 时间: {self.timestamp}",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总匹配 | {self.summary['total']} |",
            f"| 冲突 | {self.summary['conflicts']} |",
            f"| 以代码为准 | {self.summary['code_wins']} |",
            f"| PDF 补充 | {self.summary['pdf_supplement']} |",
            f"| 需人工审核 | {self.summary['manual_review']} |",
            "",
            "## 冲突详情",
            "",
        ]

        for i, conflict in enumerate(self.conflicts, 1):
            lines.extend([
                f"### {i}. {conflict.param_name}",
                "",
                f"- **PDF 值**: {conflict.pdf_value}",
                f"- **代码值**: {conflict.code_value}",
                f"- **冲突类型**: {conflict.conflict_type}",
                f"- **处理**: 以代码为准" if conflict.resolution == "code_wins" else f"- **处理**: {conflict.resolution}",
                "",
                "---",
                "",
            ])

        output_path.write_text("\n".join(lines), encoding="utf-8")
        return output_path

    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"conflict_report_{ts}.json").resolve()

        data = {
            "timestamp": self.timestamp,
            "summary": self.summary,
            "conflicts": [
                {
                    "param_name": c.param_name,
                    "conflict_type": c.conflict_type,
                    "code_value": c.code_value,
                    "pdf_value": c.pdf_value,
                    "resolution": c.resolution,
                    "description": c.description,
                }
                for c in self.conflicts
            ],
        }

        output_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return output_path
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_pdf_integration.py::TestConflictReport -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```bash
git add tests/helpers/conflict_report.py tests/test_pdf_integration.py
git commit -m "feat: add ConflictReport for PDF vs code conflict reporting"
```

---

### Task 5: 集成测试与运行入口

**Files:**
- Create: `tests/run_code_truth_verification.py`
- Modify: `tests/test_pdf_integration.py` (集成测试)

- [ ] **Step 1: Write the failing test**

```python
# tests/test_pdf_integration.py - 追加
import subprocess
import sys


class TestCodeTruthIntegration:
    """代码为真相源集成测试"""

    def test_cli_help(self):
        """CLI 帮助信息"""
        result = subprocess.run(
            [sys.executable, "tests/run_code_truth_verification.py", "--help"],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "--pdf" in result.stdout
        assert "--wiki" in result.stdout

    def test_dry_run(self, tmp_path):
        """dry-run 模式"""
        # 创建测试 wiki 页面
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n\n默认值: 0\n")

        # 创建测试 PDF 文本
        pdf_file = tmp_path / "pdf.txt"
        pdf_file.write_text("ecutwfc = 50 Ry\n\n平面波基组的精度由 ecutwfc 控制。")

        result = subprocess.run(
            [
                sys.executable, "tests/run_code_truth_verification.py",
                "--wiki", str(tmp_path / "wiki"),
                "--pdf", str(pdf_file),
                "--output", str(tmp_path / "reports"),
            ],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "冲突" in result.stdout or "Conflict" in result.stdout

        # 检查报告已生成
        reports = list((tmp_path / "reports").glob("conflict_report_*.json"))
        assert len(reports) > 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_integration.py::TestCodeTruthIntegration -v`
Expected: FAIL

- [ ] **Step 3: Write minimal implementation**

```python
#!/usr/bin/env python3
"""代码为真相源 + PDF 增量补充验证入口脚本

用法:
    python tests/run_code_truth_verification.py [选项]
"""

import sys
from pathlib import Path

# Ensure project root is in Python path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import argparse
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="代码为真相源 + PDF 增量补充验证")
    parser.add_argument("--wiki", default="wiki/", help="Wiki 根目录")
    parser.add_argument("--pdf", default="raw/docs/_ABACUS_Developer_V0p2_full.txt", help="PDF 全文提取文本")
    parser.add_argument("--output", default=".test_reports/", help="报告输出目录")
    parser.add_argument("--dry-run", action="store_true", help="仅收集，不写入")

    args = parser.parse_args()

    wiki_root = Path(args.wiki)
    pdf_file = Path(args.pdf)
    output_dir = Path(args.output)

    print("=" * 60)
    print("代码为真相源 + PDF 增量补充验证")
    print("=" * 60)
    print(f"  Wiki:  {wiki_root}")
    print(f"  PDF:   {pdf_file}")
    print(f"  Output: {output_dir}")
    print()

    from tests.helpers.pdf_extractor import PdfExtractor
    from tests.helpers.conflict_detector import ConflictDetector
    from tests.helpers.knowledge_fuser import KnowledgeFuser
    from tests.helpers.conflict_report import ConflictReport

    # 加载 PDF 文本
    if not pdf_file.exists():
        print(f"WARNING: PDF 文本文件不存在: {pdf_file}")
        pdf_text = ""
    else:
        pdf_text = pdf_file.read_text(encoding="utf-8", errors="ignore")
        print(f"PDF 文本加载: {len(pdf_text)} 字符")

    # 提取 PDF 知识并匹配
    extractor = PdfExtractor()
    pdf_knowledges = extractor.extract_and_match(pdf_text, wiki_root)
    print(f"PDF 知识匹配: {len(pdf_knowledges)} 条")

    # 检测冲突
    detector = ConflictDetector()
    all_conflicts = []
    for knowledge in pdf_knowledges:
        # 从 Wiki 页面提取代码值
        code_value = None
        if knowledge.wiki_page.exists():
            content = knowledge.wiki_page.read_text(encoding="utf-8", errors="ignore")
            # 简单提取：查找"默认值"或"值"
            import re
            val_match = re.search(r'(?:默认值|值)\s*[:：]\s*(.+)', content)
            if val_match:
                code_value = val_match.group(1).strip()

        conflicts = detector.detect(knowledge.param_name, code_value, knowledge.value)
        all_conflicts.extend(conflicts)

    print(f"冲突检测: {len(all_conflicts)} 条")

    # 生成报告
    report = ConflictReport.from_conflicts(all_conflicts)
    md_path = report.save_to_file(output_dir)
    json_path = report.save_json(output_dir)

    print(f"\n报告已保存 (点击或复制路径打开):")
    print(f"  Markdown: {md_path}")
    print(f"  JSON:     {json_path}")

    # 输出摘要
    if all_conflicts:
        print(f"\n冲突摘要:")
        for conflict in all_conflicts:
            print(f"  ❌ {conflict.param_name}: PDF={conflict.pdf_value}, Code={conflict.code_value}")
    else:
        print(f"\n✅ 无冲突发现")

    print()
    print("=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_pdf_integration.py::TestCodeTruthIntegration -v`
Expected: PASS (2 tests)

- [ ] **Step 5: Run all tests**

```bash
pytest tests/test_pdf_integration.py -v
```
Expected: All 12 tests pass (3+4+3+2)

- [ ] **Step 6: Commit**

```bash
git add tests/run_code_truth_verification.py tests/test_pdf_integration.py
git commit -m "feat: add code truth verification entry point and integration tests"
```

---

### Task 6: 最终验证

**Files:**
- Verify: all files

- [ ] **Step 1: Run full test suite**

```bash
cd /root/projects/abacus-knowledge-wiki
pytest tests/test_pdf_integration.py -v --tb=short
```
Expected: All 12 tests pass

- [ ] **Step 2: Run existing tests**

```bash
pytest tests/ -v --tb=short -x
```
Expected: All existing tests still pass

- [ ] **Step 3: Dry-run verification**

```bash
python tests/run_code_truth_verification.py --output .test_reports/
```
Expected: Conflict report generated in .test_reports/

- [ ] **Step 4: Final commit**

```bash
git status
git add -A
git commit -m "feat: complete code-as-truth-with-pdf-supplement system

- Add PdfExtractor for PDF knowledge extraction
- Add ConflictDetector for code vs PDF conflict detection
- Add KnowledgeFuser for knowledge fusion
- Add ConflictReport for conflict reporting
- Add CLI entry point and integration tests"
```

---

## Self-Review

**1. Spec coverage:**

| Spec Requirement | Task |
|------------------|------|
| PdfExtractor | Task 1 ✅ |
| ConflictDetector | Task 2 ✅ |
| KnowledgeFuser | Task 3 ✅ |
| ConflictReport | Task 4 ✅ |
| CLI entry point | Task 5 ✅ |
| Integration tests | Task 5 ✅ |

**2. Placeholder scan:** None found.

**3. Type consistency:**
- `PdfKnowledge` used in Task 1 and Task 5 - consistent
- `Conflict` used in Task 2, 3, 4, 5 - consistent
- `ConflictReport` used in Task 4 and Task 5 - consistent

**4. All code has content:** Every step includes complete code.