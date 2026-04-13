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
