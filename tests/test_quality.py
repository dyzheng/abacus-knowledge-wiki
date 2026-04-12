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

    EXPECTED_CATEGORIES = {
        "concepts/parameters": {"min_pages": 10, "description": "INPUT parameter definitions"},
        "entities/elements": {"min_pages": 4, "description": "Element parameter recommendations"},
        "failures": {"min_pages": 2, "description": "Failure mode documentation"},
        "sources": {"min_pages": 15, "description": "Source module summaries"},
    }
    
    MIN_GOLDEN_QA_ENTRIES = 15
    MAX_LONG_LINE_RATIO = 0.3
    MIN_AVG_PAGE_LENGTH = 50

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L5", passed=True)
        wiki_root = Path(context.wiki_root)
        project_root = Path(context.project_root)
        
        self._test_completeness_check(wiki_root, result)
        self._test_coverage_requirements(wiki_root, result)
        self._test_readability_score(wiki_root, result)
        self._test_page_depth(wiki_root, result)
        self._test_golden_qa_structure(project_root, result)
        self._test_golden_qa_answerable(project_root, wiki_root, result)
        
        return result

    def _test_completeness_check(self, wiki_root: Path, result: TestResult):
        for category, config in self.EXPECTED_CATEGORIES.items():
            category_path = wiki_root / category
            if not category_path.exists():
                result.add_warning(f"Missing expected category: {category} ({config['description']})")
                continue
            
            md_files = list(category_path.rglob("*.md"))
            md_count = len([f for f in md_files if f.stem not in ("index", "log")])
            
            if md_count == 0:
                result.add_warning(f"Category {category} has no content pages")
            else:
                result.add_info(f"Category {category}: {md_count} pages")

    def _test_coverage_requirements(self, wiki_root: Path, result: TestResult):
        for category, config in self.EXPECTED_CATEGORIES.items():
            category_path = wiki_root / category
            if not category_path.exists():
                continue
            
            md_files = list(category_path.rglob("*.md"))
            md_count = len([f for f in md_files if f.stem not in ("index", "log")])
            
            min_pages = config["min_pages"]
            
            if md_count < min_pages:
                result.add_warning(
                    f"Category {category}: only {md_count} pages, "
                    f"minimum required is {min_pages} ({config['description']})"
                )
            else:
                result.add_info(f"Category {category}: coverage OK ({md_count} >= {min_pages})")

    def _test_readability_score(self, wiki_root: Path, result: TestResult):
        long_line_threshold = 120
        
        pages_with_long_lines = []
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            lines = content.split("\n")
            
            total_lines = len(lines)
            long_lines = [line for line in lines 
                         if len(line) > long_line_threshold and not line.startswith("|")]
            
            if total_lines > 0:
                long_line_ratio = len(long_lines) / total_lines
                
                if long_line_ratio > self.MAX_LONG_LINE_RATIO:
                    pages_with_long_lines.append(
                        f"{md_file.relative_to(wiki_root)}: {long_line_ratio:.1%}"
                    )
        
        for page in pages_with_long_lines[:10]:
            result.add_warning(f"High long-line ratio: {page}")
        
        if len(pages_with_long_lines) > 10:
            result.add_info(f"... and {len(pages_with_long_lines) - 10} more pages with long lines")

    def _test_page_depth(self, wiki_root: Path, result: TestResult):
        shallow_pages = []
        deep_pages = 0
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            lines = content.split("\n")
            
            line_count = len([l for l in lines if l.strip()])
            
            if line_count < self.MIN_AVG_PAGE_LENGTH:
                shallow_pages.append(f"{md_file.relative_to(wiki_root)}: {line_count} lines")
            else:
                deep_pages += 1
        
        for page in shallow_pages[:10]:
            result.add_warning(f"Shallow page (insufficient content): {page}")
        
        if len(shallow_pages) > 10:
            result.add_info(f"... and {len(shallow_pages) - 10} more shallow pages")
        
        total_content_pages = len(list(wiki_root.rglob("*.md"))) - len(shallow_pages)
        result.add_info(f"Pages with sufficient depth: {deep_pages}/{total_content_pages}")

    def _test_golden_qa_structure(self, project_root: Path, result: TestResult):
        golden_path = project_root / "tests" / "data" / "golden-qa.json"
        
        if not golden_path.exists():
            result.add_error("tests/data/golden-qa.json missing")
            return
        
        try:
            golden = json.loads(golden_path.read_text())
            
            required_fields = ["question", "expected_answer", "category"]
            
            entries_with_issues = []
            
            for i, qa in enumerate(golden):
                missing_fields = [f for f in required_fields if f not in qa]
                if missing_fields:
                    entries_with_issues.append(f"Entry {i}: missing {missing_fields}")
                
                if "source_file" not in qa:
                    entries_with_issues.append(f"Entry {i}: missing source_file")
                
                if "confidence" not in qa:
                    entries_with_issues.append(f"Entry {i}: missing confidence")
            
            for issue in entries_with_issues[:10]:
                result.add_warning(f"Golden QA: {issue}")
            
            result.add_info(f"Golden QA dataset: {len(golden)} entries")
            
            if len(golden) < self.MIN_GOLDEN_QA_ENTRIES:
                result.add_warning(
                    f"Golden QA has only {len(golden)} entries, "
                    f"minimum required is {self.MIN_GOLDEN_QA_ENTRIES}"
                )
            
        except json.JSONDecodeError:
            result.add_error("golden-qa.json is invalid JSON")

    def _test_golden_qa_answerable(self, project_root: Path, wiki_root: Path,
                                   result: TestResult):
        golden_path = project_root / "tests" / "data" / "golden-qa.json"
        
        if not golden_path.exists():
            return
        
        golden = json.loads(golden_path.read_text())
        
        unanswerable = []
        
        for qa in golden:
            source_file = qa.get("source_file", "")
            
            if source_file:
                source_path = wiki_root / source_file.lstrip("wiki/")
                if not source_path.exists():
                    unanswerable.append(
                        f"Question '{qa['question'][:30]}...' - source {source_file} not found"
                    )
        
        for issue in unanswerable[:5]:
            result.add_warning(f"Golden QA unanswerable: {issue}")
        
        if len(unanswerable) > 5:
            result.add_info(f"... and {len(unanswerable) - 5} more unanswerable questions")
        
        result.add_info(f"Golden QA answerable: {len(golden) - len(unanswerable)}/{len(golden)}")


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