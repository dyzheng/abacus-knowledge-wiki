"""L5: Knowledge Quality Tests - Knowledge coverage and readability.

Tests run: 1-5 minutes.
Trigger: Weekly, Release.
Note: LLM-assisted tests (fact-check, contradiction) deferred.
"""

import pytest
import json
import re
from pathlib import Path
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer


@pytest.mark.l5
class QualityTests(TestLayer):
    name = "L5"

    EXPECTED_CATEGORIES = [
        "concepts/parameters",
        "entities/elements",
        "failures",
        "sources",
    ]

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L5", passed=True)
        wiki_root = Path(context.wiki_root)
        project_root = Path(context.project_root)
        
        self._test_completeness_check(wiki_root, result)
        self._test_readability_score(wiki_root, result)
        self._test_golden_qa_structure(project_root, result)
        
        return result

    def _test_completeness_check(self, wiki_root: Path, result: TestResult):
        for category in self.EXPECTED_CATEGORIES:
            category_path = wiki_root / category
            if not category_path.exists():
                result.add_warning(f"Missing expected category: {category}")
                continue
            
            md_files = list(category_path.rglob("*.md"))
            md_count = len([f for f in md_files if f.stem not in ("index", "log")])
            
            if md_count == 0:
                result.add_warning(f"Category {category} has no content pages")
            else:
                result.add_info(f"Category {category}: {md_count} pages")

    def _test_readability_score(self, wiki_root: Path, result: TestResult):
        long_line_threshold = 120
        
        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            lines = content.split("\n")
            
            long_lines = [i+1 for i, line in enumerate(lines) 
                         if len(line) > long_line_threshold and not line.startswith("|")]
            
            if len(long_lines) > 3:
                result.add_info(
                    f"{md_file}: {len(long_lines)} lines > {long_line_threshold} chars"
                )

    def _test_golden_qa_structure(self, project_root: Path, result: TestResult):
        golden_path = project_root / "tests" / "data" / "golden-qa.json"
        
        if not golden_path.exists():
            result.add_error("tests/data/golden-qa.json missing")
            return
        
        try:
            golden = json.loads(golden_path.read_text())
            
            required_fields = ["question", "expected_answer", "category"]
            
            for i, qa in enumerate(golden):
                for field in required_fields:
                    if field not in qa:
                        result.add_warning(
                            f"Golden QA entry {i} missing field: {field}"
                        )
            
            result.add_info(f"Golden QA dataset: {len(golden)} entries")
            
        except json.JSONDecodeError:
            result.add_error("golden-qa.json is invalid JSON")


class TestL5Quality:
    """pytest wrapper for L5 tests."""

    def test_completeness(self, wiki_root, test_context):
        layer = QualityTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors

    def test_golden_qa_structure(self, test_context):
        layer = QualityTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed

    def test_readability(self, wiki_root, test_context):
        layer = QualityTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors


@pytest.fixture
def quality_layer():
    return QualityTests()