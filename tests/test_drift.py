"""L3: Drift Detection Tests - Raw layer change detection.

Tests run: 10-30 seconds, zero token cost.
Trigger: Raw update, weekly check.
"""

import pytest
from pathlib import Path
import json
import hashlib
from datetime import datetime, timedelta
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.git_utils import GitUtils


@pytest.mark.l3
class DriftTests(TestLayer):
    name = "L3"
    
    STALE_COMPILE_THRESHOLD_DAYS = 7
    MIN_PARAMS_COVERAGE = 10
    MIN_ELEMENTS_COVERAGE = 4

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L3", passed=True)
        project_root = Path(context.project_root)
        wiki_root = Path(context.wiki_root)
        raw_root = Path(context.raw_root)
        
        self._test_raw_git_status(project_root, raw_root, result)
        self._test_file_hash_check(project_root, result)
        self._test_compile_state_sync(project_root, result)
        self._test_stale_page_detection(project_root, wiki_root, result)
        self._test_compile_state_completeness(project_root, wiki_root, result)
        self._test_abacus_source_tracking(project_root, raw_root, result)
        self._test_last_compile_freshness(project_root, result)
        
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

    def _test_compile_state_completeness(self, project_root: Path, wiki_root: Path,
                                          result: TestResult):
        state_path = project_root / ".compile_state.json"
        if not state_path.exists():
            result.add_error(".compile_state.json missing - cannot track drift")
            return
        
        state = json.loads(state_path.read_text())
        
        required_fields = {
            "last_compile": "timestamp of last compilation",
            "abacus_source_head": "git commit hash of abacus-source",
            "file_hashes": "hashes of tracked raw files",
            "pages_by_file": "mapping from raw files to wiki pages",
            "stats": "knowledge statistics summary"
        }
        
        missing_fields = []
        empty_fields = []
        
        for field, desc in required_fields.items():
            if field not in state:
                missing_fields.append(field)
            elif not state[field]:
                empty_fields.append(field)
        
        for field in missing_fields:
            result.add_warning(f".compile_state.json missing field: {field} ({required_fields[field]})")
        
        for field in empty_fields:
            result.add_warning(f".compile_state.json field {field} is empty")
        
        if missing_fields or empty_fields:
            result.add_info("Drift detection may be incomplete without proper state tracking")

    def _test_abacus_source_tracking(self, project_root: Path, raw_root: Path,
                                      result: TestResult):
        abacus_source = raw_root / "abacus-source"
        if not abacus_source.exists():
            result.add_warning("raw/abacus-source submodule not initialized")
            return
        
        state_path = project_root / ".compile_state.json"
        if not state_path.exists():
            return
        
        state = json.loads(state_path.read_text())
        recorded_head = state.get("abacus_source_head", "")
        
        git_utils = GitUtils(abacus_source)
        current_head = git_utils.run_git(["rev-parse", "HEAD"])
        
        if not recorded_head:
            result.add_warning("abacus_source_head not recorded in compile state")
            result.add_info(f"Current abacus-source HEAD: {current_head[:8]}")
        
        if recorded_head and current_head and current_head != recorded_head:
            result.add_warning(
                f"abacus-source has drifted: "
                f"recorded={recorded_head[:8]}, current={current_head[:8]}"
            )
            
            commits_diff = git_utils.run_git([
                "rev-list", "--count", f"{recorded_head}..{current_head}"
            ])
            if commits_diff:
                result.add_info(f"  {commits_diff} new commits in abacus-source")
        
        result.add_info(f"abacus-source tracking: {current_head[:8]}")

    def _test_last_compile_freshness(self, project_root: Path, result: TestResult):
        state_path = project_root / ".compile_state.json"
        if not state_path.exists():
            return
        
        state = json.loads(state_path.read_text())
        last_compile_str = state.get("last_compile", "")
        
        if not last_compile_str:
            result.add_warning("last_compile timestamp not recorded")
            return
        
        try:
            last_compile = datetime.fromisoformat(last_compile_str.replace("Z", "+00:00"))
            now = datetime.now(last_compile.tzinfo) if last_compile.tzinfo else datetime.now()
            
            days_since_compile = (now - last_compile).days
            
            if days_since_compile > self.STALE_COMPILE_THRESHOLD_DAYS:
                result.add_warning(
                    f"Last compile was {days_since_compile} days ago "
                    f"(threshold: {self.STALE_COMPILE_THRESHOLD_DAYS})"
                )
            
            result.add_info(f"Last compile: {days_since_compile} days ago")
        except ValueError:
            result.add_warning(f"Invalid last_compile timestamp format: {last_compile_str}")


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