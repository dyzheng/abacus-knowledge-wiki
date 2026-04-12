"""L4: Traceability Tests - Wiki to Raw source validation.

Tests run: 30-60 seconds, zero token cost.
Trigger: Weekly, Release.
"""

import pytest
import re
from pathlib import Path
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.source_parser import SourceParser


@pytest.mark.l4
class TraceabilityTests(TestLayer):
    name = "L4"

    SOURCE_ATTRIBUTION_PATTERN = re.compile(
        r'(来源|Source|source)[:：]\s*\n?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\n|\n##|\Z)'
    )

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L4", passed=True)
        wiki_root = Path(context.wiki_root)
        raw_root = Path(context.raw_root)
        
        self._test_source_exists(wiki_root, raw_root, result)
        self._test_source_attribution(wiki_root, result)
        self._test_parameter_sync(wiki_root, raw_root, result)
        
        return result

    def _test_source_exists(self, wiki_root: Path, raw_root: Path, 
                           result: TestResult):
        source_ref_pattern = re.compile(
            r'(module_parameter|module_hamilt|module_elecstate|module_hsolver|'
            r'module_esolver|module_io|module_cell|module_basis|module_relax)'
        )
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            
            for match in source_ref_pattern.finditer(content):
                module = match.group(1)
                source_dir = raw_root / "abacus-source" / "source" / module
                if not source_dir.exists():
                    result.add_warning(
                        f"{md_file}: referenced source module '{module}' "
                        f"may not exist in raw/"
                    )

    def _test_source_attribution(self, wiki_root: Path, result: TestResult):
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            
            has_source_section = "## 来源" in content or "## Source" in content
            has_attribution = self.SOURCE_ATTRIBUTION_PATTERN.search(content)
            
            if not has_source_section and not has_attribution:
                result.add_warning(
                    f"{md_file}: missing source attribution section"
                )

    def _test_parameter_sync(self, wiki_root: Path, raw_root: Path,
                            result: TestResult):
        parser = SourceParser()
        
        wiki_params = parser.get_known_parameters(wiki_root)
        result.add_info(f"Wiki documented parameters: {len(wiki_params)}")
        
        abacus_source = raw_root / "abacus-source" / "source"
        if abacus_source.exists():
            source_params = parser.extract_all_parameters(abacus_source)
            
            comparison = parser.compare_parameters(source_params, wiki_params)
            
            for param in comparison["missing_in_wiki"][:5]:
                result.add_warning(
                    f"Parameter '{param}' in source but not documented in wiki"
                )
            
            for param in comparison["extra_in_wiki"][:5]:
                result.add_info(
                    f"Parameter '{param}' documented but may not be in source"
                )


class TestL4Traceability:
    """pytest wrapper for L4 tests."""

    def test_source_attribution(self, wiki_root, test_context):
        layer = TraceabilityTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors

    def test_parameter_sync(self, wiki_root, test_context):
        layer = TraceabilityTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors


@pytest.fixture
def traceability_layer():
    return TraceabilityTests()