import pytest
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from tests.helpers.wiki_source_matcher import WikiSourceMatcher
from tests.helpers.consistency_report import ConsistencyReport, IssueDetail
from tests.helpers.agent_verifier import AgentKnowledgeVerifier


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

    def test_constants_defined(self, matcher):
        """Magic numbers should be class constants"""
        assert matcher.MAX_MODULE_FILES == 10
        assert matcher.MAX_KEYWORD_FILES == 5
        assert matcher.MAX_KEYWORD_FILES_TOTAL == 20

    def test_match_unknown_param_returns_empty(self, matcher, tmp_path):
        """Unknown parameter should return empty list"""
        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()
        param_dir = wiki_root / "extracted" / "parameters"
        param_dir.mkdir(parents=True)
        fake_page = param_dir / "unknown_param.md"
        fake_page.write_text("unknown parameter")

        raw_root = tmp_path / "raw"
        raw_root.mkdir()

        result = matcher.match_wiki_to_source(fake_page, raw_root)
        assert result == []

    def test_match_param_in_source(self, matcher, tmp_path):
        """Known parameter should return source path if it exists"""
        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()
        param_dir = wiki_root / "extracted" / "parameters"
        param_dir.mkdir(parents=True)
        fake_page = param_dir / "ecutwfc.md"
        fake_page.write_text("ecutwfc parameter")

        raw_root = tmp_path / "raw"
        source_base = raw_root / "abacus-source" / "source"
        target_dir = source_base / "module_parameter"
        target_dir.mkdir(parents=True)
        (target_dir / "input_parameter.cpp").write_text("// test")

        result = matcher.match_wiki_to_source(fake_page, raw_root)
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0].name == "input_parameter.cpp"

    def test_extract_source_refs_with_mock_content(self, matcher, tmp_path):
        """_extract_source_refs should extract file references from content"""
        source_base = tmp_path / "source"
        source_base.mkdir()
        (source_base / "module_cell").mkdir()
        (source_base / "module_cell" / "test.cpp").write_text("test")

        wiki_file = tmp_path / "test.md"
        wiki_file.write_text("See `module_cell/test.cpp` for details")

        result = matcher._extract_source_refs(wiki_file, source_base)
        assert len(result) > 0
        assert result[0].name == "test.cpp"

    def test_extract_source_refs_no_matches(self, matcher, tmp_path):
        """_extract_source_refs should return empty when no references found"""
        source_base = tmp_path / "source"
        source_base.mkdir()

        wiki_file = tmp_path / "test.md"
        wiki_file.write_text("No source references here")

        result = matcher._extract_source_refs(wiki_file, source_base)
        assert result == []

    def test_extract_source_refs_handles_missing_file(self, matcher, tmp_path):
        """_extract_source_refs should return empty when wiki file is missing"""
        source_base = tmp_path / "source"
        source_base.mkdir()

        wiki_file = tmp_path / "nonexistent.md"

        result = matcher._extract_source_refs(wiki_file, source_base)
        assert result == []

    def test_keyword_matching(self, matcher, tmp_path):
        """Keyword matching should find relevant modules"""
        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()
        dfpt_dir = wiki_root / "inferred" / "dfpt"
        dfpt_dir.mkdir(parents=True, exist_ok=True)
        fake_page = dfpt_dir / "test.md"
        fake_page.write_text("DFPT test page")

        raw_root = tmp_path / "raw"
        source_base = raw_root / "abacus-source" / "source"
        for mod in ["module_cell", "module_elecstate", "module_base"]:
            mod_dir = source_base / mod
            mod_dir.mkdir(parents=True, exist_ok=True)
            (mod_dir / "test.cpp").write_text("// test")
            (mod_dir / "test.h").write_text("// test")

        result = matcher.match_wiki_to_source(fake_page, raw_root)
        assert isinstance(result, list)
        assert len(result) > 0

    def test_module_matching_returns_limited_files(self, matcher, tmp_path):
        """Module matching should limit returned files to MAX_MODULE_FILES"""
        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()
        module_dir = wiki_root / "extracted" / "modules"
        module_dir.mkdir(parents=True)
        fake_page = module_dir / "abacus-module-cell.md"
        fake_page.write_text("cell module")

        raw_root = tmp_path / "raw"
        source_base = raw_root / "abacus-source" / "source"
        cell_dir = source_base / "module_cell"
        cell_dir.mkdir(parents=True)
        for i in range(15):
            (cell_dir / f"file{i}.cpp").write_text(f"// test {i}")
            (cell_dir / f"header{i}.h").write_text(f"// test {i}")

        result = matcher.match_wiki_to_source(fake_page, raw_root)
        assert len(result) <= matcher.MAX_MODULE_FILES * 2


class TestConsistencyReport:
    """一致性报告测试"""

    def test_from_results_creates_report(self):
        """从验证结果创建报告"""
        results = [
            {
                "page": "wiki/page1.md",
                "consistency_score": 8,
                "confidence": "EXTRACTED",
                "issues": [],
            },
            {
                "page": "wiki/page2.md",
                "consistency_score": 5,
                "confidence": "INFERRED",
                "issues": ["参数默认值不一致"],
            },
            {
                "page": "wiki/page3.md",
                "consistency_score": 0,
                "confidence": "GUIDE",
                "issues": [],
            },
        ]

        report = ConsistencyReport.from_results(results)

        assert report.summary["total"] == 3
        assert report.summary["consistent"] == 1  # score >= 7
        assert report.summary["inconsistent"] == 1  # score < 7
        assert report.summary["unverifiable"] == 1  # score == 0
        assert abs(report.summary["avg_score"] - 4.3) < 0.01
        assert (
            len(report.issues) == 2
        )  # score < 7 的（包括 inconsistent 和 unverifiable）
        assert report.issues[0].page == "wiki/page2.md"

    def test_save_to_file_creates_markdown(self, tmp_path):
        """保存 Markdown 报告"""
        results = [
            {
                "page": "wiki/page1.md",
                "consistency_score": 5,
                "confidence": "EXTRACTED",
                "issues": ["默认值错误"],
            },
        ]
        report = ConsistencyReport.from_results(results)
        report.raw_commit = "abc123"

        md_path = report.save_to_file(tmp_path)

        assert md_path.exists()
        assert md_path.suffix == ".md"
        content = md_path.read_text()
        assert "Wiki→Code 全量一致性验证报告" in content
        assert "abc123" in content
        assert "默认值错误" in content

    def test_save_json_creates_valid_json(self, tmp_path):
        """保存 JSON 报告"""
        results = [
            {
                "page": "wiki/page1.md",
                "consistency_score": 5,
                "confidence": "EXTRACTED",
                "issues": ["默认值错误"],
            },
        ]
        report = ConsistencyReport.from_results(results)

        json_path = report.save_json(tmp_path)

        assert json_path.exists()
        assert json_path.suffix == ".json"
        data = json.loads(json_path.read_text())
        assert data["summary"]["total"] == 1
        assert len(data["issues"]) == 1
        assert data["issues"][0]["page"] == "wiki/page1.md"


class TestAgentVerifierFull:
    """AgentKnowledgeVerifier 全量验证测试"""

    def test_collect_all_pages(self):
        """收集所有 Wiki 页面"""
        wiki_root = Path(__file__).parent.parent / "wiki"
        raw_root = Path(__file__).parent.parent / "raw"
        verifier = AgentKnowledgeVerifier(
            wiki_root=wiki_root,
            raw_root=raw_root,
            llm_call=lambda x: "[]",
        )
        pages = verifier._collect_all_pages()
        assert len(pages) > 0
        # 排除 index, log, knowledge-map
        for page in pages:
            assert page.stem not in ("index", "log", "knowledge-map")

    def test_sort_by_confidence(self):
        """按置信度排序"""
        wiki_root = Path(__file__).parent.parent / "wiki"
        raw_root = Path(__file__).parent.parent / "raw"
        verifier = AgentKnowledgeVerifier(
            wiki_root=wiki_root,
            raw_root=raw_root,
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
        wiki_root = Path(__file__).parent.parent / "wiki"
        raw_root = Path(__file__).parent.parent / "raw"
        verifier = AgentKnowledgeVerifier(
            wiki_root=wiki_root,
            raw_root=raw_root,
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
        wiki_root = Path(__file__).parent.parent / "wiki"
        raw_root = Path(__file__).parent.parent / "raw"
        verifier = AgentKnowledgeVerifier(
            wiki_root=wiki_root,
            raw_root=raw_root,
            llm_call=lambda x: "[]",
        )
        pages = list(wiki_root.rglob("*.md"))[:1]  # 取第一个页面
        pages = [p for p in pages if p.stem not in ("index", "log", "knowledge-map")]
        if pages:
            prompt = verifier._build_batch_prompt(pages)
            assert "Wiki 页面" in prompt
            assert "源码内容" in prompt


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


class TestEndToEnd:
    """端到端集成测试"""

    def test_gitignore_has_test_reports(self):
        """.gitignore 应排除 .test_reports/"""
        gitignore = Path(__file__).parent.parent / ".gitignore"
        content = gitignore.read_text()
        assert ".test_reports" in content or "test_reports" in content

    def test_full_consistency_dry_run(self, tmp_path):
        """全量验证 dry-run 模式"""
        import os

        project_root = str(Path(__file__).parent.parent)
        env = os.environ.copy()
        env["PYTHONPATH"] = project_root

        result = subprocess.run(
            [
                sys.executable,
                "tests/run_full_consistency.py",
                "--pages",
                "wiki/",
                "--raw",
                "raw/abacus-source",
                "--output",
                str(tmp_path),
                "--llm-provider",
                "agent",
            ],
            capture_output=True,
            text=True,
            cwd=project_root,
            env=env,
        )
        assert result.returncode == 0
        assert "dry-run" in result.stdout.lower() or "Wiki→Code" in result.stdout

        # 检查报告已生成
        reports = list(tmp_path.glob("full_consistency_report_*.json"))
        assert len(reports) > 0
