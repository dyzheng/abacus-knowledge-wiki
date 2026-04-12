"""L3: Drift Detection Tests - Raw layer change detection.

Tests run: 10-30 seconds, zero token cost.
Trigger: Raw update, weekly check.
"""

import pytest
from pathlib import Path
import json
import hashlib
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.git_utils import GitUtils


@pytest.mark.l3
class DriftTests(TestLayer):
    name = "L3"

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L3", passed=True)
        project_root = Path(context.project_root)
        wiki_root = Path(context.wiki_root)
        raw_root = Path(context.raw_root)
        
        self._test_raw_git_status(project_root, raw_root, result)
        self._test_file_hash_check(project_root, result)
        self._test_compile_state_sync(project_root, result)
        self._test_stale_page_detection(project_root, wiki_root, result)
        
        return result

    def _test_raw_git_status(self, project_root: Path, raw_root: Path, 
                            result: TestResult):
        git_utils = GitUtils(project_root)
        
        abacus_source = raw_root / "abacus-source"
        if not abacus_source.exists():
            result.add_info("raw/abacus-source not found (submodule)")
            return
        
        submodule_status = git_utils.get_submodule_status("raw/abacus-source")
        if submodule_status:
            result.add_info(
                f"abacus-source HEAD: {submodule_status.head_short}"
            )
            
            state_path = project_root / ".compile_state.json"
            if state_path.exists():
                state = json.loads(state_path.read_text())
                recorded_head = state.get("abacus_source_head", "")
                
                if recorded_head and submodule_status.head_commit != recorded_head:
                    result.add_warning(
                        f"abacus-source has new commits: "
                        f"recorded={recorded_head[:8]}, "
                        f"current={submodule_status.head_short}"
                    )

    def _test_file_hash_check(self, project_root: Path, result: TestResult):
        state_path = project_root / ".compile_state.json"
        if not state_path.exists():
            result.add_info(".compile_state.json not found")
            return
        
        state = json.loads(state_path.read_text())
        recorded_hashes = state.get("file_hashes", {})
        
        git_utils = GitUtils(project_root)
        
        changed = []
        for file_path, recorded_hash in recorded_hashes.items():
            full_path = project_root / file_path
            if full_path.exists():
                current_hash = git_utils.get_file_hash(full_path)
                if current_hash != recorded_hash:
                    changed.append(file_path)
        
        for file in changed:
            result.add_warning(f"File hash changed: {file}")

    def _test_compile_state_sync(self, project_root: Path, result: TestResult):
        state_path = project_root / ".compile_state.json"
        
        if not state_path.exists():
            result.add_error(".compile_state.json missing")
            return
        
        try:
            state = json.loads(state_path.read_text())
            
            required_fields = ["last_compile"]
            for field in required_fields:
                if field not in state:
                    result.add_warning(f".compile_state.json missing field: {field}")
        except json.JSONDecodeError:
            result.add_error(".compile_state.json is invalid JSON")

    def _test_stale_page_detection(self, project_root: Path, wiki_root: Path,
                                   result: TestResult):
        state_path = project_root / ".compile_state.json"
        if not state_path.exists():
            return
        
        state = json.loads(state_path.read_text())
        pages_by_file = state.get("pages_by_file", {})
        file_hashes = state.get("file_hashes", {})
        
        git_utils = GitUtils(project_root)
        
        stale_pages = []
        for raw_file, wiki_pages in pages_by_file.items():
            full_path = project_root / raw_file
            if full_path.exists():
                current_hash = git_utils.get_file_hash(full_path)
                recorded_hash = file_hashes.get(raw_file, "")
                
                if current_hash != recorded_hash:
                    for page in wiki_pages:
                        stale_pages.append(page)
        
        for page in stale_pages[:10]:
            result.add_warning(f"Potentially stale page: {page}")
        if len(stale_pages) > 10:
            result.add_info(f"... and {len(stale_pages) - 10} more stale pages")


class TestL3Drift:
    """pytest wrapper for L3 tests."""

    def test_compile_state_sync(self, test_context):
        layer = DriftTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors

    def test_file_hash_check(self, test_context):
        layer = DriftTests()
        result = execute_layer(layer, test_context)
        
        assert result.passed or not result.errors


@pytest.fixture
def drift_layer():
    return DriftTests()