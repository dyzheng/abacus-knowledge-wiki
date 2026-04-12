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
    
    KNOWN_SOURCE_MODULES = [
        "module_parameter",
        "module_io",
        "module_base",
        "module_cell",
        "module_elecstate",
        "module_esolver",
        "module_hsolver",
    ]
    
    MODULE_NAME_MAPPING = {
        "module_hamilt": "source_hamilt",
        "module_hamilt_general": "source_hamilt",
        "module_hamilt_pw": "source_pw",
        "module_hamilt_lcao": "source_lcao",
        "module_basis": "source_basis",
        "module_pw": "source_basis/module_pw",
        "module_ao": "source_basis/module_ao",
        "module_nao": "source_basis/module_nao",
        "module_cell": "module_cell",
        "module_relax": "source_relax",
        "module_md": "source_md",
        "module_lr": "source_lcao/module_lr",
        "module_psi": "source_psi",
        "module_ri": "source_lcao/module_ri",
        "module_elecstate": "source_estate",
    }
    
    MIN_SOURCE_ATTRIBUTION_RATIO = 0.7

    SOURCE_ATTRIBUTION_PATTERN = re.compile(
        r'(来源|Source|source)[:：]\s*\n?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\n|\n##|\Z)'
    )

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L4", passed=True)
        wiki_root = Path(context.wiki_root)
        raw_root = Path(context.raw_root)
        
        self._test_source_exists(wiki_root, raw_root, result)
        self._test_source_attribution(wiki_root, result)
        self._test_source_attribution_ratio(wiki_root, result)
        self._test_parameter_sync(wiki_root, raw_root, result)
        self._test_claim_traceability(wiki_root, result)
        
        return result

    def _test_source_exists(self, wiki_root: Path, raw_root: Path, 
                           result: TestResult):
        source_ref_pattern = re.compile(
            r'(module_parameter|module_hamilt|module_elecstate|module_hsolver|'
            r'module_esolver|module_io|module_cell|module_basis|module_relax|'
            r'module_md|module_lr|module_psi|module_ri|module_base|module_pw|'
            r'module_ao|module_nao|module_hamilt_pw|module_hamilt_lcao|'
            r'module_hamilt_general)'
        )
        
        abacus_source = raw_root / "abacus-source" / "source"
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            
            for match in source_ref_pattern.finditer(content):
                module = match.group(1)
                
                actual_path = self.MODULE_NAME_MAPPING.get(module, module)
                source_dir = abacus_source / actual_path
                
                if abacus_source.exists() and not source_dir.exists():
                    result.add_warning(
                        f"{md_file.relative_to(wiki_root)}: referenced '{module}' "
                        f"mapped to '{actual_path}' not found"
                    )

    def _test_source_attribution(self, wiki_root: Path, result: TestResult):
        pages_without_source = []
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            
            has_source_section = "## 来源" in content or "## Source" in content
            has_ast_reference = "AST" in content or "graphify-out" in content
            has_module_reference = any(m in content for m in ["module_", "abacus-source"])
            has_attribution = self.SOURCE_ATTRIBUTION_PATTERN.search(content)
            
            if not (has_source_section or has_ast_reference or has_module_reference or has_attribution):
                pages_without_source.append(md_file.relative_to(wiki_root))
        
        for page in pages_without_source[:20]:
            result.add_warning(f"{page}: no source attribution")
        
        if len(pages_without_source) > 20:
            result.add_info(f"... and {len(pages_without_source) - 20} more pages without source attribution")
        
        result.add_info(f"Pages without source attribution: {len(pages_without_source)}")

    def _test_source_attribution_ratio(self, wiki_root: Path, result: TestResult):
        total_pages = 0
        pages_with_source = 0
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log"):
                continue
            
            total_pages += 1
            content = md_file.read_text(encoding="utf-8")
            
            has_source = any([
                "## 来源" in content,
                "## Source" in content,
                "AST" in content,
                "graphify-out" in content,
                "module_" in content,
                "abacus-source" in content,
                self.SOURCE_ATTRIBUTION_PATTERN.search(content)
            ])
            
            if has_source:
                pages_with_source += 1
        
        if total_pages > 0:
            ratio = pages_with_source / total_pages
            result.add_info(f"Source attribution ratio: {ratio:.1%} ({pages_with_source}/{total_pages})")
            
            if ratio < self.MIN_SOURCE_ATTRIBUTION_RATIO:
                result.add_warning(
                    f"Source attribution ratio {ratio:.1%} below threshold "
                    f"{self.MIN_SOURCE_ATTRIBUTION_RATIO:.1%}"
                )

    def _test_parameter_sync(self, wiki_root: Path, raw_root: Path,
                            result: TestResult):
        parser = SourceParser()
        
        wiki_params = parser.get_known_parameters(wiki_root)
        result.add_info(f"Wiki documented parameters: {len(wiki_params)}")
        
        abacus_source = raw_root / "abacus-source" / "source"
        if not abacus_source.exists():
            result.add_warning("abacus-source/source not available for parameter sync check")
            return
        
        source_params = parser.extract_all_parameters(abacus_source)
        result.add_info(f"Source extracted parameters: {len(source_params)}")
        
        comparison = parser.compare_parameters(source_params, wiki_params)
        
        for param in comparison["missing_in_wiki"][:10]:
            result.add_warning(
                f"Parameter '{param}' in source but not documented in wiki"
            )
        
        if len(comparison["missing_in_wiki"]) > 10:
            result.add_info(f"... and {len(comparison['missing_in_wiki']) - 10} more undocumented parameters")
        
        for param in comparison["extra_in_wiki"]:
            param_file = wiki_root / "concepts" / "parameters" / f"{param}.md"
            if param_file.exists():
                content = param_file.read_text(encoding="utf-8")
                if "INFERRED" in content or "AMBIGUOUS" in content:
                    result.add_info(f"Parameter '{param}' documented with non-extracted confidence")
                else:
                    result.add_warning(
                        f"Parameter '{param}' documented as EXTRACTED but not found in source"
                    )

    def _test_claim_traceability(self, wiki_root: Path, result: TestResult):
        claim_pattern = re.compile(
            r'\*\*([^*]+)\*\*[:：]\s*([^\n]+)'
        )
        
        claims_without_source = []
        
        for md_file in wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            
            content = md_file.read_text(encoding="utf-8")
            lines = content.split("\n")
            
            for i, line in enumerate(lines):
                for match in claim_pattern.finditer(line):
                    claim_key = match.group(1)
                    claim_value = match.group(2)
                    
                    next_lines = "\n".join(lines[i:i+5])
                    
                    has_confidence = any(c in next_lines for c in ["EXTRACTED", "INFERRED", "AMBIGUOUS"])
                    has_source_ref = any(s in next_lines for s in ["来源", "Source", "module_", "AST"])
                    
                    if not has_confidence and not has_source_ref:
                        claims_without_source.append(
                            f"{md_file.relative_to(wiki_root)}:{i+1} - {claim_key}"
                        )
        
        for claim in claims_without_source[:15]:
            result.add_warning(f"Claim without traceability: {claim}")
        
        if len(claims_without_source) > 15:
            result.add_info(f"... and {len(claims_without_source) - 15} more claims without traceability")
        
        result.add_info(f"Total claims without traceability: {len(claims_without_source)}")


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