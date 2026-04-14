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
