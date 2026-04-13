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
