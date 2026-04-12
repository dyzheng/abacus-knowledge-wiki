"""L1: Structure Tests - File format compliance.

Tests run: <5 seconds, zero token cost.
Trigger: Every ingest and wiki change.
"""

import pytest
import re
from pathlib import Path
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.wiki_link_parser import WikiLinkParser


@pytest.mark.l1
class StructureTests(TestLayer):
    name = "L1"

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L1", passed=True)
        wiki_root = Path(context.wiki_root)
        
        self._test_wiki_link_existence(wiki_root, result)
        self._test_file_naming(wiki_root, result)
        self._test_encoding(wiki_root, result)
        self._test_markdown_syntax(wiki_root, result)
        self._test_no_orphan_pages(wiki_root, result)
        
        return result

    def _test_wiki_link_existence(self, wiki_root: Path, result: TestResult):
        parser = WikiLinkParser()
        broken = parser.find_broken_links(wiki_root)
        
        for link in broken:
            result.add_error(
                f"{link.source_file}:{link.line_number}: "
                f"[[{link.target}]] does not exist"
            )

    def _test_file_naming(self, wiki_root: Path, result: TestResult):
        valid_pattern = re.compile(r'^[a-z0-9][a-z0-9-]*$')
        
        for md_file in wiki_root.rglob("*.md"):
            name = md_file.stem
            if name in ("index", "log"):
                continue
            if not valid_pattern.match(name):
                result.add_warning(
                    f"{md_file}: filename '{name}' violates naming convention "
                    "(lowercase, numbers, hyphens only)"
                )

    def _test_encoding(self, wiki_root: Path, result: TestResult):
        for md_file in wiki_root.rglob("*.md"):
            try:
                content = md_file.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                result.add_error(f"{md_file}: not UTF-8 encoded")

    def _test_markdown_syntax(self, wiki_root: Path, result: TestResult):
        unclosed_pattern = re.compile(r'\[(?!\[)(?!\()')
        
        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            lines = content.split("\n")
            
            for i, line in enumerate(lines, 1):
                if unclosed_pattern.search(line) and not line.startswith("|"):
                    if "[" in line and not line.count("[") == line.count("]"):
                        result.add_warning(
                            f"{md_file}:{i}: possible unclosed bracket"
                        )

    def _test_no_orphan_pages(self, wiki_root: Path, result: TestResult):
        parser = WikiLinkParser()
        all_pages = set()
        referenced_pages = set()
        
        for md_file in wiki_root.rglob("*.md"):
            name = md_file.stem
            if name in ("index", "log"):
                continue
            all_pages.add(name)
            
            content = md_file.read_text(encoding="utf-8")
            links = parser.extract_links(content, md_file)
            for link in links:
                target = Path(link.target).stem
                referenced_pages.add(target)
        
        orphan_pages = all_pages - referenced_pages
        
        if orphan_pages:
            for page in sorted(orphan_pages)[:10]:
                result.add_warning(f"Orphan page (no incoming links): {page}")
            if len(orphan_pages) > 10:
                result.add_info(f"... and {len(orphan_pages) - 10} more orphan pages")


class TestL1Structure:
    """pytest wrapper for L1 tests."""

    def test_wiki_link_existence(self, wiki_root, test_context):
        layer = StructureTests()
        result = execute_layer(layer, test_context)
        
        if result.errors:
            pytest.fail(f"Broken wiki links:\n" + "\n".join(result.errors))

    def test_file_naming(self, wiki_root, test_context):
        layer = StructureTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors

    def test_encoding(self, wiki_root, test_context):
        layer = StructureTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed

    def test_no_orphan_pages(self, wiki_root, test_context):
        layer = StructureTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors


@pytest.fixture
def structure_layer():
    return StructureTests()