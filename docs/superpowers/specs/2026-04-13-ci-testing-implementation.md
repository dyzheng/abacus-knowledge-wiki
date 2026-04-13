# ABACUS Knowledge Wiki CI Testing Implementation Spec

> Version: v1.0
> Date: 2026-04-13
> Status: Approved, Ready for Implementation

---

## Overview

Implement a five-layer CI testing system for the ABACUS Knowledge Wiki based on the design document `docs/ci-testing-design.md`.

---

## Implementation Decisions

| Decision | Choice | Reason |
|----------|--------|--------|
| L4 AST Extraction | Regex-based (simplified) | Quick implementation, upgrade to tree-sitter later |
| L5 LLM Evaluation | Skip LLM part initially | Only implement golden QA structure, add LLM later |
| Test Framework | pytest | As specified in design doc |
| CI Platform | GitHub Actions | As specified in design doc |

---

## File Structure

```
tests/
├── __init__.py
├── protocols.py              # Unified interface (TestLayer, TestContext, TestResult)
├── conftest.py               # pytest fixtures and configuration
├── test_structure.py         # L1: Structure Tests
├── test_consistency.py       # L2: Consistency Tests
├── test_drift.py             # L3: Drift Detection
├── test_traceability.py      # L4: Traceability Tests
├── test_quality.py           # L5: Knowledge Quality Tests
├── helpers/
│   ├── __init__.py
│   ├── wiki_link_parser.py   # Parse [[wiki-links]]
│   ├── git_utils.py          # Git operations wrapper
│   └── source_parser.py      # Regex-based C++ parameter extraction
└── data/
    └── golden-qa.json        # Golden QA dataset (placeholder)

.github/workflows/wiki-ci.yml  # GitHub Actions workflow
```

---

## Layer Specifications

### L1: Structure Tests

Tests run: < 5 seconds, zero token cost

| Test ID | Name | Severity | Implementation |
|---------|------|----------|----------------|
| 1.1 | markdown-syntax | ERROR | Regex + markdown ast |
| 1.2 | wiki-link-existence | ERROR | File system scan |
| 1.3 | wiki-link-format | WARNING | Regex |
| 1.4 | file-naming | WARNING | Regex: `[a-z0-9][a-z0-9-]*` |
| 1.5 | template-compliance | INFO | Template matching |
| 1.6 | yaml-frontmatter | ERROR | YAML parser |
| 1.7 | no-orphan-pages | WARNING | Link graph analysis |
| 1.8 | encoding-check | ERROR | UTF-8 encoding check |

### L2: Consistency Tests

Tests run: < 10 seconds, zero token cost

| Test ID | Name | Severity | Implementation |
|---------|------|----------|----------------|
| 2.1 | cross-ref-validity | ERROR | Bidirectional link scan |
| 2.2 | confidence-labels | WARNING | Regex: `(EXTRACTED|INFERRED|AMBIGUOUS)` |
| 2.3 | index-completeness | ERROR | Directory traversal vs index.md |
| 2.4 | log-integrity | WARNING | Parse wiki/log.md |
| 2.5 | no-circular-refs | INFO | Graph traversal |
| 2.6 | source-attribution | WARNING | Pattern matching |
| 2.7 | confidence-range | ERROR | Range check |

### L3: Drift Detection

Tests run: 10-30 seconds, zero token cost

| Test ID | Name | Severity | Implementation |
|---------|------|----------|----------------|
| 3.1 | raw-git-status | WARNING | git submodule status |
| 3.2 | file-hash-check | ERROR | SHA256 comparison |
| 3.3 | stale-page-detection | WARNING | Timestamp comparison |
| 3.4 | new-module-scan | INFO | Directory scan |
| 3.5 | api-change-scan | WARNING | Skip (defer to tree-sitter) |
| 3.6 | compile-state-sync | ERROR | State file validation |

### L4: Traceability Tests

Tests run: 30-60 seconds, zero token cost

| Test ID | Name | Severity | Implementation |
|---------|------|----------|----------------|
| 4.1 | source-exists | ERROR | Path validation |
| 4.2 | parameter-definition-sync | ERROR | Regex extraction + comparison |
| 4.3 | claim-attribution | WARNING | Source annotation check |
| 4.4 | code-signature-match | ERROR | Skip (defer to tree-sitter) |
| 4.5 | orphan-source-pages | INFO | Reverse scan |

**Note**: Using regex for parameter extraction from C++ source instead of tree-sitter. Pattern: `Input::create_parameter\("(\w+)"\)` and similar.

### L5: Knowledge Quality Tests

Tests run: 1-5 minutes, token cost depends on LLM

| Test ID | Name | Severity | Implementation |
|---------|------|----------|----------------|
| 5.1 | fact-check | ERROR | Skip (no LLM) |
| 5.2 | contradiction-detect | ERROR | Skip (no LLM) |
| 5.3 | golden-qa | ERROR | Structure only, no LLM evaluation |
| 5.4 | completeness-check | WARNING | Coverage analysis |
| 5.5 | readability-score | INFO | Text analysis |

**Note**: LLM-assisted tests (5.1, 5.2, 5.3) will be implemented later. Only golden QA dataset structure and completeness check will be implemented now.

---

## CI Trigger Matrix

| Event | Layers | Time | Blocking |
|-------|--------|------|----------|
| ingest | L1 | <5s | No |
| Wiki PR | L1+L2 | <15s | Yes |
| Raw update | L1+L3 | <30s | Yes |
| Weekly | L1-L4 | <2min | No |
| Release | L1-L5 | <5min | Yes |

---

## Integration with Existing Code

| Existing File | Integration |
|---------------|-------------|
| `tools/wiki_linter_v2.py` | Keep as L2 supplemental check |
| `.compile_state.json` | Enhance with L3 fields (abacus_source_head, file_hashes) |
| `wiki/index.md` | Use as L2 index completeness baseline |
| `graphify-out/` | Use state_graph.json for L2 checks |

---

## Golden QA Dataset Format

```json
[
  {
    "question": "Fe 的 ecutwfc 推荐值是多少？",
    "expected_answer": "推荐 80-100 Ry",
    "category": "parameter",
    "source_file": "wiki/entities/elements/Fe.md",
    "confidence": "EXTRACTED"
  }
]
```

Initial dataset: 20-30 QA pairs covering parameters, failures, best practices.

---

## Test Report Format

```json
{
  "layer": "L1",
  "passed": false,
  "errors": ["wiki/broken-link.md: [[target]] does not exist"],
  "warnings": ["wiki/old-page.md: naming convention violation"],
  "info": ["5 new wiki pages found"],
  "duration_ms": 423
}
```

---

## Success Criteria

1. All L1 tests pass on current wiki content
2. L2 catches missing index entries
3. L3 detects raw layer changes
4. L4 validates parameter definitions match source
5. L5 golden QA dataset structure ready
6. CI workflow runs successfully on GitHub Actions
7. Local execution: `pytest tests/` works

---

## Dependencies

- Python 3.8+
- pytest
- pytest-cov (optional, for coverage)
- PyYAML (for frontmatter parsing)
- No external tree-sitter or LLM dependencies

---

## Risks

| Risk | Mitigation |
|------|------------|
| Regex extraction inaccurate | Manual review first results |
| Git submodule slow | Shallow clone |
| Golden QA maintenance | Link with ingest operations |

---

## Next Steps

After this spec is approved, invoke writing-plans skill to create detailed implementation plan with task breakdown.

---

*Spec Version: v1.0*
*Approval Date: 2026-04-13*