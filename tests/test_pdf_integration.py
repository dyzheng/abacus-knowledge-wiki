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

        knowledges = extractor.extract_and_match(
            sample_pdf_text, wiki_root.parent.parent
        )

        matched_params = [k.param_name for k in knowledges]
        assert "ecutwfc" in matched_params
        assert "relax_cg_thr" in matched_params

    def test_pdf_knowledge_structure(self, extractor, sample_pdf_text, tmp_path):
        """PDF 知识数据结构"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        knowledges = extractor.extract_and_match(
            sample_pdf_text, wiki_root.parent.parent
        )

        ecutwfc_knowledge = [k for k in knowledges if k.param_name == "ecutwfc"][0]
        assert ecutwfc_knowledge.wiki_page.name == "ecutwfc.md"
        assert "50 Ry" in ecutwfc_knowledge.value
        assert "平面波基组" in ecutwfc_knowledge.source

    def test_no_match_returns_empty(self, extractor, tmp_path):
        """无匹配时返回空列表"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)

        knowledges = extractor.extract_and_match("无相关内容", wiki_root.parent.parent)
        assert knowledges == []

    def test_chapter_title_matching(self, extractor, tmp_path):
        """章节标题匹配"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        pdf_text = """
## 平面波基组

平面波基组是密度泛函理论计算中常用的基组类型。
推荐使用较高的截断能以获得精确的结果。
"""
        knowledges = extractor.extract_and_match(pdf_text, wiki_root.parent.parent)

        matched_params = [k.param_name for k in knowledges]
        assert "ecutwfc" in matched_params
        ecutwfc_knowledge = [k for k in knowledges if k.param_name == "ecutwfc"][0]
        assert ecutwfc_knowledge.value is None
        assert "截断能" in ecutwfc_knowledge.source

    def test_keyword_matching(self, extractor, tmp_path):
        """关键词模式匹配"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        pdf_text = """
本研究中平面波基组的截断能 ecutwfc 设置为 60 Ry。
"""
        knowledges = extractor.extract_and_match(pdf_text, wiki_root.parent.parent)

        matched_params = [k.param_name for k in knowledges]
        assert "ecutwfc" in matched_params
        ecutwfc_knowledge = [k for k in knowledges if k.param_name == "ecutwfc"][0]
        assert ecutwfc_knowledge.value is None

    def test_deduplication(self, extractor, tmp_path):
        """去重行为：同一参数只保留一个条目"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        pdf_text = """
## 平面波基组

平面波基组的精度由 ecutwfc 控制。

ecutwfc = 50 Ry

平面波基组 ecutwfc 推荐设置为 50 到 100 Ry 之间。
"""
        knowledges = extractor.extract_and_match(pdf_text, wiki_root.parent.parent)

        ecutwfc_count = sum(1 for k in knowledges if k.param_name == "ecutwfc")
        assert ecutwfc_count == 1

    def test_empty_string_input(self, extractor, tmp_path):
        """空字符串输入返回空列表"""
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n")

        knowledges = extractor.extract_and_match("", wiki_root.parent.parent)
        assert knowledges == []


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

        conflicts = [
            Conflict(
                param_name="ecutwfc",
                conflict_type="default_value",
                code_value="0",
                pdf_value="50 Ry",
                resolution="code_wins",
            )
        ]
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


import json
from tests.helpers.conflict_report import ConflictReport


class TestConflictReport:
    """冲突报告测试"""

    def test_report_generation(self, tmp_path):
        """生成冲突报告"""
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
        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)
        json_path = report.save_json(tmp_path)

        data = json.loads(json_path.read_text())
        assert data["summary"]["total"] == 1
        assert len(data["conflicts"]) == 1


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
        wiki_root = tmp_path / "wiki" / "extracted" / "parameters"
        wiki_root.mkdir(parents=True)
        (wiki_root / "ecutwfc.md").write_text("# ecutwfc\n\n默认值: 0\n")

        pdf_file = tmp_path / "pdf.txt"
        pdf_file.write_text("ecutwfc = 50 Ry\n\n平面波基组的精度由 ecutwfc 控制。")

        result = subprocess.run(
            [
                sys.executable,
                "tests/run_code_truth_verification.py",
                "--wiki",
                str(tmp_path / "wiki"),
                "--pdf",
                str(pdf_file),
                "--output",
                str(tmp_path / "reports"),
            ],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "冲突" in result.stdout or "Conflict" in result.stdout

        reports = list((tmp_path / "reports").glob("conflict_report_*.json"))
        assert len(reports) > 0
