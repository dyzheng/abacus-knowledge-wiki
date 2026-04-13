"""L2: Consistency Tests - Page relationship validity.

Tests run: <10 seconds, zero token cost.
Trigger: Wiki PR changes.
"""

import pytest
import re
from pathlib import Path
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.wiki_link_parser import WikiLinkParser
from tests.helpers.coupling_checker import CouplingChecker


@pytest.mark.l2
class ConsistencyTests(TestLayer):
    name = "L2"

    VALID_CONFIDENCES = {"EXTRACTED", "INFERRED", "AMBIGUOUS"}

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L2", passed=True)
        wiki_root = Path(context.wiki_root)
        project_root = Path(context.project_root)
        
        self._test_index_completeness(wiki_root, result)
        self._test_confidence_labels(wiki_root, result)
        self._test_cross_ref_validity(wiki_root, result)
        self._test_no_circular_refs(wiki_root, result)
        self._test_knowledge_coupling(wiki_root, project_root, result)
        
        return result

    def _test_index_completeness(self, wiki_root: Path, result: TestResult):
        index_path = wiki_root / "index.md"
        if not index_path.exists():
            result.add_error("wiki/index.md does not exist")
            return
        
        index_content = index_path.read_text(encoding="utf-8")
        
        all_pages = set()
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            rel_path = md_file.relative_to(wiki_root)
            all_pages.add(str(rel_path).replace(".md", ""))
        
        indexed_pattern = re.compile(r'\[\[([^\]|]+)\]\]')
        indexed_pages = set()
        for match in indexed_pattern.finditer(index_content):
            indexed_pages.add(match.group(1))
        
        missing_in_index = all_pages - indexed_pages
        
        for page in sorted(missing_in_index)[:10]:
            result.add_warning(f"Page not indexed in index.md: {page}")
        if len(missing_in_index) > 10:
            result.add_info(f"... and {len(missing_in_index) - 10} more unindexed pages")

    def _test_confidence_labels(self, wiki_root: Path, result: TestResult):
        confidence_pattern = re.compile(
            r'\((EXTRACTED|INFERRED|AMBIGUOUS)(?:,\s*[\d.]+)?\)'
        )
        invalid_pattern = re.compile(
            r'\(([A-Z]+)(?:,\s*[\d.]+)?\)'
        )
        
        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            
            for match in invalid_pattern.finditer(content):
                label = match.group(1)
                if label not in self.VALID_CONFIDENCES:
                    result.add_error(
                        f"{md_file}: invalid confidence label '{label}'"
                    )

    def _test_cross_ref_validity(self, wiki_root: Path, result: TestResult):
        parser = WikiLinkParser()
        
        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            links = parser.extract_links(content, md_file)
            
            for link in links:
                resolved = parser.resolve_link(link, wiki_root)
                if resolved is None:
                    result.add_warning(
                        f"{md_file}:{link.line_number}: "
                        f"cross-reference [[{link.target}]] not found"
                    )

    def _test_no_circular_refs(self, wiki_root: Path, result: TestResult):
        parser = WikiLinkParser()
        
        link_graph = {}
        for md_file in wiki_root.rglob("*.md"):
            name = md_file.stem
            content = md_file.read_text(encoding="utf-8")
            links = parser.extract_links(content, md_file)
            targets = {Path(l.target).stem for l in links}
            link_graph[name] = targets
        
        def find_cycle(start: str, visited: set, path: list) -> list:
            if start in path:
                return path + [start]
            if start in visited:
                return []
            
            visited.add(start)
            path.append(start)
            
            for target in link_graph.get(start, set()):
                cycle = find_cycle(target, visited, path)
                if cycle:
                    return cycle
            
            path.pop()
            return []
        
        for page in link_graph:
            cycle = find_cycle(page, set(), [])
            if cycle:
                result.add_info(f"Circular reference chain: {' -> '.join(cycle)}")

    def _test_knowledge_coupling(self, wiki_root: Path, project_root: Path,
                                 result: TestResult):
        """检查知识点耦合关系"""
        graphify_out = project_root / "graphify-out"
        
        checker = CouplingChecker(wiki_root, graphify_out)
        issues, stats = checker.run_all_checks()
        
        for issue in issues:
            if issue.severity == "ERROR":
                result.add_error(f"[{issue.type}] {issue.message}")
            elif issue.severity == "WARNING":
                result.add_warning(f"[{issue.type}] {issue.message}")
            else:
                result.add_info(f"[{issue.type}] {issue.message}")
        
        result.add_info(
            f"Coupling check: {stats['errors']} errors, "
            f"{stats['warnings']} warnings, {stats['info']} info"
        )


class TestL2Consistency:
    """pytest wrapper for L2 tests."""

    def test_index_completeness(self, wiki_root, test_context):
        layer = ConsistencyTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors

    def test_confidence_labels(self, wiki_root, test_context):
        layer = ConsistencyTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed

    def test_cross_ref_validity(self, wiki_root, test_context):
        layer = ConsistencyTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors


@pytest.fixture
def consistency_layer():
    return ConsistencyTests()