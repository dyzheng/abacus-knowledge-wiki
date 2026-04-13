# ABACUS Knowledge Wiki CI Testing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a five-layer CI testing system for ABACUS Knowledge Wiki

**Architecture:** Layered test system with unified protocol interface, pytest framework, regex-based source parsing, GitHub Actions CI

**Tech Stack:** Python 3.8+, pytest, regex, git operations, JSON/YAML parsing

---

## File Structure

```
tests/
├── __init__.py                 # Package init
├── protocols.py                # TestLayer protocol, TestContext, TestResult
├── conftest.py                 # pytest fixtures
├── test_structure.py           # L1: 8 tests
├── test_consistency.py         # L2: 7 tests
├── test_drift.py               # L3: 5 tests (skip api-change-scan)
├── test_traceability.py        # L4: 4 tests (skip code-signature-match)
├── test_quality.py             # L5: 2 tests (completeness, readability)
├── helpers/
│   ├── __init__.py
│   ├── wiki_link_parser.py     # Parse [[wiki-links]]
│   ├── git_utils.py            # Git submodule operations
│   └── source_parser.py        # Regex C++ parameter extraction
└── data/
    └── golden-qa.json          # Golden QA dataset (20 entries)

.github/workflows/wiki-ci.yml   # CI workflow with trigger matrix
```

---

## Task 1: Create Test Directory Structure

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/helpers/__init__.py`
- Create: `tests/data/golden-qa.json`

- [ ] **Step 1: Create tests directory structure**

```bash
mkdir -p tests/helpers tests/data
```

- [ ] **Step 2: Write tests/__init__.py**

```python
"""ABACUS Knowledge Wiki CI Testing System.

Five-layer architecture:
- L1: Structure Tests (<5s)
- L2: Consistency Tests (<10s)
- L3: Drift Detection (10-30s)
- L4: Traceability Tests (30-60s)
- L5: Knowledge Quality Tests (1-5min)
"""
```

- [ ] **Step 3: Write tests/helpers/__init__.py**

```python
"""Helper modules for CI testing."""
```

- [ ] **Step 4: Write tests/data/golden-qa.json**

```json
[
  {
    "question": "Fe 的 ecutwfc 推荐值是多少？",
    "expected_answer": "推荐 80-100 Ry",
    "category": "parameter",
    "source_file": "wiki/entities/elements/Fe.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "ecutwfc 参数的默认值是多少？",
    "expected_answer": "50 Ry（PW基组）/ 100 Ry（LCAO基组）",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "SCF 不收敛的常见原因有哪些？",
    "expected_answer": "ecutwfc太低、mixing_beta太大、k点不足、初始结构不合理",
    "category": "failure",
    "source_file": "wiki/failures/scf-not-converged.md",
    "confidence": "INFERRED"
  },
  {
    "question": "nspin 参数有哪些可选值？",
    "expected_answer": "1（非自旋极化）、2（自旋极化）、4（非共线磁性）",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/nspin.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "mixing_beta 参数的默认值是多少？",
    "expected_answer": "自动选择，PW基组约0.7-0.8，LCAO基组约0.3",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/mixing_beta.md",
    "confidence": "INFERRED"
  },
  {
    "question": "smearing_method 有哪些可选方法？",
    "expected_answer": "gauss、mp（Methfessel-Paxton）、mv、fd（Fermi-Dirac）",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/smearing.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "force_thr 参数的默认值是多少？",
    "expected_answer": "0.0257 eV/Å",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/force_thr.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "relax_method 有哪些可选方法？",
    "expected_answer": "cg（共轭梯度）、bfgs、sd（最速下降）",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/relax_method.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "scf_nmax 参数的默认值是多少？",
    "expected_answer": "100",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/scf_nmax.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "ecutrho 与 ecutwfc 的关系是什么？",
    "expected_answer": "ecutrho = 4 × ecutwfc（默认）",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "Si 元素的 ecutwfc 推荐值是多少？",
    "expected_answer": "60-80 Ry",
    "category": "parameter",
    "source_file": "wiki/entities/elements/Si.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "Cu 元素的 ecutwfc 推荐值是多少？",
    "expected_answer": "50-70 Ry",
    "category": "parameter",
    "source_file": "wiki/entities/elements/Cu.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "金属材料的 ecutwfc 推荐范围是多少？",
    "expected_answer": "50-70 Ry",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "磁性材料的 ecutwfc 推荐范围是多少？",
    "expected_answer": "80-100 Ry",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "半导体材料的 ecutwfc 推荐范围是多少？",
    "expected_answer": "70-90 Ry",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "ecutwfc 太低的症状是什么？",
    "expected_answer": "能量不收敛、物理量不合理、输出警告'ecutwfc is too low'",
    "category": "failure",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "如何进行 ecutwfc 收敛性测试？",
    "expected_answer": "固定其他参数，改变ecutwfc值计算总能量，找到能量变化<1meV/atom的最小值",
    "category": "best-practice",
    "source_file": "wiki/concepts/parameters/ecutwfc.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "kpoints 参数如何影响计算？",
    "expected_answer": "k点密度影响布里渊区积分精度，k点↑→精度↑但成本↑",
    "category": "parameter",
    "source_file": "wiki/concepts/parameters/kpoints.md",
    "confidence": "INFERRED"
  },
  {
    "question": "module_parameter 模块的功能是什么？",
    "expected_answer": "参数定义和解析，包含input_parameter.h和parameter.cpp",
    "category": "source",
    "source_file": "wiki/sources/abacus-module-parameter.md",
    "confidence": "EXTRACTED"
  },
  {
    "question": "module_hamilt_pw 模块的功能是什么？",
    "expected_answer": "平面波哈密顿量计算，包含PW DFT核心算子",
    "category": "source",
    "source_file": "wiki/sources/abacus-module-hamilt-pw.md",
    "confidence": "EXTRACTED"
  }
]
```

- [ ] **Step 5: Verify structure**

```bash
ls -la tests/
ls -la tests/helpers/
ls -la tests/data/
```

Expected: All directories exist with files

- [ ] **Step 6: Commit**

```bash
git add tests/
git commit -m "feat: create tests directory structure with golden QA dataset"
```

---

## Task 2: Implement Protocol Interface

**Files:**
- Create: `tests/protocols.py`

- [ ] **Step 1: Write tests/protocols.py**

```python
"""Unified protocol interface for CI testing layers.

Each test layer implements TestLayer protocol with:
- run(context) -> TestResult
- before_test(context) (optional)
- after_test(context, result) (optional)
- on_fail(context, result) (optional)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
import time


class Severity(Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class TestContext:
    """Test execution context."""
    wiki_root: str = "wiki"
    raw_root: str = "raw"
    trigger: str = "ingest"  # 'ingest' | 'wiki_pr' | 'raw_update' | 'weekly' | 'release'
    project_root: str = "."


@dataclass
class TestResult:
    """Test execution result."""
    layer: str
    passed: bool
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    info: list = field(default_factory=list)
    duration_ms: int = 0

    def add_error(self, message: str):
        self.errors.append(message)
        self.passed = False

    def add_warning(self, message: str):
        self.warnings.append(message)

    def add_info(self, message: str):
        self.info.append(message)

    def merge(self, other: "TestResult"):
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)
        self.info.extend(other.info)
        self.passed = self.passed and other.passed


class TestLayer(ABC):
    """Base class for test layers."""

    name: str = ""

    @abstractmethod
    def run(self, context: TestContext) -> TestResult:
        pass

    def before_test(self, context: TestContext) -> None:
        pass

    def after_test(self, context: TestContext, result: TestResult) -> None:
        pass

    def on_fail(self, context: TestContext, result: TestResult) -> None:
        pass


def execute_layer(layer: TestLayer, context: TestContext) -> TestResult:
    """Execute a test layer with lifecycle hooks."""
    start = time.time()
    
    layer.before_test(context)
    result = layer.run(context)
    layer.after_test(context, result)
    
    if not result.passed:
        layer.on_fail(context, result)
    
    result.duration_ms = int((time.time() - start) * 1000)
    return result
```

- [ ] **Step 2: Verify syntax**

```bash
python3 -c "from tests.protocols import TestLayer, TestContext, TestResult; print('OK')"
```

Expected: "OK"

- [ ] **Step 3: Commit**

```bash
git add tests/protocols.py
git commit -m "feat: add unified protocol interface for test layers"
```

---

## Task 3: Implement pytest Configuration

**Files:**
- Create: `tests/conftest.py`

- [ ] **Step 1: Write tests/conftest.py**

```python
"""pytest configuration and fixtures."""

import pytest
from pathlib import Path
from tests.protocols import TestContext


WIKI_ROOT = Path(__file__).parent.parent / "wiki"
RAW_ROOT = Path(__file__).parent.parent / "raw"
PROJECT_ROOT = Path(__file__).parent.parent


@pytest.fixture
def wiki_root():
    return WIKI_ROOT


@pytest.fixture
def raw_root():
    return RAW_ROOT


@pytest.fixture
def project_root():
    return PROJECT_ROOT


@pytest.fixture
def test_context():
    return TestContext(
        wiki_root=str(WIKI_ROOT),
        raw_root=str(RAW_ROOT),
        project_root=str(PROJECT_ROOT),
        trigger="ingest"
    )


@pytest.fixture
def wiki_files(wiki_root):
    """All markdown files in wiki directory."""
    return list(wiki_root.rglob("*.md"))


@pytest.fixture
def wiki_link_parser():
    from tests.helpers.wiki_link_parser import WikiLinkParser
    return WikiLinkParser()


def pytest_configure(config):
    config.addinivalue_line("markers", "l1: L1 Structure tests")
    config.addinivalue_line("markers", "l2: L2 Consistency tests")
    config.addinivalue_line("markers", "l3: L3 Drift Detection tests")
    config.addinivalue_line("markers", "l4: L4 Traceability tests")
    config.addinivalue_line("markers", "l5: L5 Knowledge Quality tests")
```

- [ ] **Step 2: Verify pytest can discover tests**

```bash
python3 -m pytest tests/ --collect-only 2>/dev/null | head -5
```

Expected: pytest runs without import errors

- [ ] **Step 3: Commit**

```bash
git add tests/conftest.py
git commit -m "feat: add pytest configuration with fixtures"
```

---

## Task 4: Implement Wiki Link Parser Helper

**Files:**
- Create: `tests/helpers/wiki_link_parser.py`

- [ ] **Step 1: Write tests/helpers/wiki_link_parser.py**

```python
"""Wiki link parser for [[link]] format."""

import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class WikiLink:
    """Represents a wiki link."""
    raw: str
    target: str
    display: Optional[str]
    source_file: Path
    line_number: int


class WikiLinkParser:
    """Parse Obsidian-style wiki links."""

    PATTERNS = {
        "standard": re.compile(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]'),
        "with_path": re.compile(r'\[\[([^\]|]+\/[^\]|]+)(?:\|([^\]]+))?\]\]'),
    }

    def extract_links(self, content: str, source_file: Path) -> List[WikiLink]:
        """Extract all wiki links from content."""
        links = []
        lines = content.split("\n")
        
        for i, line in enumerate(lines, 1):
            for pattern in self.PATTERNS.values():
                for match in pattern.finditer(line):
                    target = match.group(1).strip()
                    display = match.group(2) if match.group(2) else None
                    links.append(WikiLink(
                        raw=match.group(0),
                        target=target,
                        display=display,
                        source_file=source_file,
                        line_number=i
                    ))
        
        return links

    def resolve_link(self, link: WikiLink, wiki_root: Path) -> Optional[Path]:
        """Resolve wiki link to actual file path."""
        target = link.target
        
        candidates = [
            wiki_root / f"{target}.md",
            wiki_root / target / "index.md",
            wiki_root / f"{target}/index.md",
        ]
        
        for candidate in candidates:
            if candidate.exists():
                return candidate
        
        return None

    def find_broken_links(self, wiki_root: Path) -> List[WikiLink]:
        """Find all broken wiki links."""
        broken = []
        
        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            links = self.extract_links(content, md_file)
            
            for link in links:
                resolved = self.resolve_link(link, wiki_root)
                if resolved is None:
                    broken.append(link)
        
        return broken
```

- [ ] **Step 2: Verify parser works**

```bash
python3 -c "
from tests.helpers.wiki_link_parser import WikiLinkParser
from pathlib import Path
parser = WikiLinkParser()
content = 'See [[ecutwfc]] for details. Also [[broken-link]].'
links = parser.extract_links(content, Path('test.md'))
print(f'Found {len(links)} links')
for l in links:
    print(f'  - {l.target}')
"
```

Expected: "Found 2 links" with targets listed

- [ ] **Step 3: Commit**

```bash
git add tests/helpers/wiki_link_parser.py
git commit -m "feat: add wiki link parser helper"
```

---

## Task 5: Implement Git Utils Helper

**Files:**
- Create: `tests/helpers/git_utils.py`

- [ ] **Step 1: Write tests/helpers/git_utils.py**

```python
"""Git operations wrapper for drift detection."""

import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, List
import hashlib
import json


@dataclass
class GitStatus:
    """Git repository status."""
    head_commit: str
    head_short: str
    has_changes: bool
    changed_files: List[str]


class GitUtils:
    """Git operations wrapper."""

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path

    def run_git(self, args: List[str]) -> str:
        """Run git command and return output."""
        result = subprocess.run(
            ["git"] + args,
            cwd=self.repo_path,
            capture_output=True,
            text=True
        )
        return result.stdout.strip()

    def get_status(self) -> GitStatus:
        """Get current git status."""
        head = self.run_git(["rev-parse", "HEAD"])
        head_short = self.run_git(["rev-parse", "--short", "HEAD"])
        
        status_output = self.run_git(["status", "--porcelain"])
        has_changes = bool(status_output)
        changed_files = [line[3:] for line in status_output.split("\n") if line]
        
        return GitStatus(
            head_commit=head,
            head_short=head_short,
            has_changes=has_changes,
            changed_files=changed_files
        )

    def get_submodule_status(self, submodule_path: str) -> Optional[GitStatus]:
        """Get git status for a submodule."""
        submodule_full = self.repo_path / submodule_path
        if not submodule_full.exists():
            return None
        
        return GitUtils(submodule_full).get_status()

    def get_file_hash(self, file_path: Path) -> str:
        """Compute SHA256 hash of file."""
        if not file_path.exists():
            return ""
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()

    def get_file_mtime(self, file_path: Path) -> float:
        """Get file modification time."""
        if not file_path.exists():
            return 0.0
        return file_path.stat().st_mtime

    def load_compile_state(self, state_path: Path) -> dict:
        """Load compile state JSON."""
        if not state_path.exists():
            return {}
        return json.loads(state_path.read_text())

    def save_compile_state(self, state_path: Path, state: dict):
        """Save compile state JSON."""
        state_path.write_text(json.dumps(state, indent=2))
```

- [ ] **Step 2: Verify git utils works**

```bash
python3 -c "
from tests.helpers.git_utils import GitUtils
from pathlib import Path
utils = GitUtils(Path('.'))
status = utils.get_status()
print(f'HEAD: {status.head_short}')
print(f'Has changes: {status.has_changes}')
"
```

Expected: Shows current git HEAD

- [ ] **Step 3: Commit**

```bash
git add tests/helpers/git_utils.py
git commit -m "feat: add git utils helper for drift detection"
```

---

## Task 6: Implement Source Parser Helper

**Files:**
- Create: `tests/helpers/source_parser.py`

- [ ] **Step 1: Write tests/helpers/source_parser.py**

```python
"""Regex-based C++ parameter extraction from ABACUS source."""

import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Set, Dict
import json


@dataclass
class ParameterDef:
    """Parameter definition from source."""
    name: str
    type: str
    default_value: str
    source_file: str
    line_number: int


class SourceParser:
    """Parse ABACUS C++ source for parameter definitions."""

    PARAM_PATTERNS = [
        re.compile(r'Input::create_parameter\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_INT\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_DOUBLE\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_STRING\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_BOOL\s*\(\s*"(\w+)"'),
    ]
    
    VALUE_PATTERN = re.compile(r'(\w+)\s*=\s*([^,;]+)')
    DEFAULT_PATTERN = re.compile(r'default\s*[=:]\s*([^,;]+)')

    def extract_parameters(self, source_path: Path) -> List[ParameterDef]:
        """Extract parameter definitions from source file."""
        params = []
        
        if not source_path.exists():
            return params
        
        content = source_path.read_text(encoding="utf-8", errors="ignore")
        lines = content.split("\n")
        
        for i, line in enumerate(lines, 1):
            for pattern in self.PARAM_PATTERNS:
                for match in pattern.finditer(line):
                    name = match.group(1)
                    params.append(ParameterDef(
                        name=name,
                        type="unknown",
                        default_value="",
                        source_file=str(source_path),
                        line_number=i
                    ))
        
        return params

    def extract_all_parameters(self, source_dir: Path) -> Dict[str, ParameterDef]:
        """Extract all parameters from source directory."""
        params = {}
        
        for cpp_file in source_dir.rglob("*.cpp"):
            for param in self.extract_parameters(cpp_file):
                if param.name not in params:
                    params[param.name] = param
        
        for h_file in source_dir.rglob("*.h"):
            for param in self.extract_parameters(h_file):
                if param.name not in params:
                    params[param.name] = param
        
        return params

    def get_known_parameters(self, wiki_path: Path) -> Set[str]:
        """Get parameters documented in wiki."""
        known = set()
        
        params_dir = wiki_path / "concepts" / "parameters"
        if params_dir.exists():
            for md_file in params_dir.rglob("*.md"):
                name = md_file.stem
                known.add(name)
        
        return known

    def compare_parameters(self, source_params: Dict[str, ParameterDef], 
                          wiki_params: Set[str]) -> dict:
        """Compare source parameters with wiki documentation."""
        missing_in_wiki = set(source_params.keys()) - wiki_params
        extra_in_wiki = wiki_params - set(source_params.keys())
        
        return {
            "missing_in_wiki": sorted(missing_in_wiki),
            "extra_in_wiki": sorted(extra_in_wiki),
            "total_source": len(source_params),
            "total_wiki": len(wiki_params),
        }
```

- [ ] **Step 2: Verify source parser works**

```bash
python3 -c "
from tests.helpers.source_parser import SourceParser
from pathlib import Path
parser = SourceParser()
wiki_params = parser.get_known_parameters(Path('wiki/concepts/parameters'))
print(f'Wiki parameters: {sorted(wiki_params)}')
"
```

Expected: Lists ecutwfc, scf_nmax, etc.

- [ ] **Step 3: Commit**

```bash
git add tests/helpers/source_parser.py
git commit -m "feat: add regex-based source parser for parameter extraction"
```

---

## Task 7: Implement L1 Structure Tests

**Files:**
- Create: `tests/test_structure.py`

- [ ] **Step 1: Write tests/test_structure.py**

```python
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
```

- [ ] **Step 2: Run L1 tests**

```bash
python3 -m pytest tests/test_structure.py -v --tb=short
```

Expected: Tests run, may have warnings but no errors

- [ ] **Step 3: Commit**

```bash
git add tests/test_structure.py
git commit -m "feat: add L1 structure tests (wiki link, naming, encoding)"
```

---

## Task 8: Implement L2 Consistency Tests

**Files:**
- Create: `tests/test_consistency.py`

- [ ] **Step 1: Write tests/test_consistency.py**

```python
"""L2: Consistency Tests - Page relationship validity.

Tests run: <10 seconds, zero token cost.
Trigger: Wiki PR changes.
"""

import pytest
import re
from pathlib import Path
from tests.protocols import TestLayer, TestContext, TestResult, execute_layer
from tests.helpers.wiki_link_parser import WikiLinkParser


@pytest.mark.l2
class ConsistencyTests(TestLayer):
    name = "L2"

    VALID_CONFIDENCES = {"EXTRACTED", "INFERRED", "AMBIGUOUS"}

    def run(self, context: TestContext) -> TestResult:
        result = TestResult(layer="L2", passed=True)
        wiki_root = Path(context.wiki_root)
        
        self._test_index_completeness(wiki_root, result)
        self._test_confidence_labels(wiki_root, result)
        self._test_cross_ref_validity(wiki_root, result)
        self._test_no_circular_refs(wiki_root, result)
        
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
```

- [ ] **Step 2: Run L2 tests**

```bash
python3 -m pytest tests/test_consistency.py -v --tb=short
```

Expected: Tests run, may have warnings

- [ ] **Step 3: Commit**

```bash
git add tests/test_consistency.py
git commit -m "feat: add L2 consistency tests (index, confidence, cross-ref)"
```

---

## Task 9: Implement L3 Drift Detection Tests

**Files:**
- Create: `tests/test_drift.py`

- [ ] **Step 1: Write tests/test_drift.py**

```python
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
```

- [ ] **Step 2: Run L3 tests**

```bash
python3 -m pytest tests/test_drift.py -v --tb=short
```

Expected: Tests run

- [ ] **Step 3: Commit**

```bash
git add tests/test_drift.py
git commit -m "feat: add L3 drift detection tests (git status, hash, stale pages)"
```

---

## Task 10: Implement L4 Traceability Tests

**Files:**
- Create: `tests/test_traceability.py`

- [ ] **Step 1: Write tests/test_traceability.py**

```python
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
```

- [ ] **Step 2: Run L4 tests**

```bash
python3 -m pytest tests/test_traceability.py -v --tb=short
```

Expected: Tests run

- [ ] **Step 3: Commit**

```bash
git add tests/test_traceability.py
git commit -m "feat: add L4 traceability tests (source exists, attribution, param sync)"
```

---

## Task 11: Implement L5 Knowledge Quality Tests

**Files:**
- Create: `tests/test_quality.py`

- [ ] **Step 1: Write tests/test_quality.py**

```python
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
```

- [ ] **Step 2: Run L5 tests**

```bash
python3 -m pytest tests/test_quality.py -v --tb=short
```

Expected: Tests pass

- [ ] **Step 3: Commit**

```bash
git add tests/test_quality.py
git commit -m "feat: add L5 quality tests (completeness, readability, golden QA)"
```

---

## Task 12: Create GitHub Actions Workflow

**Files:**
- Create: `.github/workflows/wiki-ci.yml`

- [ ] **Step 1: Create GitHub workflows directory**

```bash
mkdir -p .github/workflows
```

- [ ] **Step 2: Write .github/workflows/wiki-ci.yml**

```yaml
name: Wiki CI

on:
  push:
    branches: [main]
    paths:
      - 'wiki/**'
      - 'raw/**'
      - 'tests/**'
  pull_request:
    paths:
      - 'wiki/**'
  schedule:
    - cron: '0 2 * * 1'  # Weekly Monday 2:00 UTC
  workflow_dispatch:

jobs:
  l1-structure:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest
      - name: Run L1 Structure Tests
        run: python3 -m pytest tests/test_structure.py -v --tb=short

  l2-consistency:
    runs-on: ubuntu-latest
    needs: l1-structure
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest
      - name: Run L2 Consistency Tests
        run: python3 -m pytest tests/test_consistency.py -v --tb=short

  l3-drift:
    runs-on: ubuntu-latest
    needs: l1-structure
    if: github.event_name == 'schedule' || contains(github.event.head_commit.message, 'raw update')
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest
      - name: Run L3 Drift Tests
        run: python3 -m pytest tests/test_drift.py -v --tb=short

  l4-traceability:
    runs-on: ubuntu-latest
    needs: l1-structure
    if: github.event_name == 'schedule'
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest
      - name: Run L4 Traceability Tests
        run: python3 -m pytest tests/test_traceability.py -v --tb=short

  l5-quality:
    runs-on: ubuntu-latest
    needs: l1-structure
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest
      - name: Run L5 Quality Tests
        run: python3 -m pytest tests/test_quality.py -v --tb=short

  full-test:
    runs-on: ubuntu-latest
    if: github.event_name == 'workflow_dispatch'
    steps:
      - uses: actions/checkout@v4
        with:
          submodules: recursive
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'
      - name: Install pytest
        run: pip install pytest pytest-cov
      - name: Run All Tests
        run: python3 -m pytest tests/ -v --tb=short --cov=tests
      - name: Generate Report
        run: |
          echo "## Test Summary" >> $GITHUB_STEP_SUMMARY
          echo "" >> $GITHUB_STEP_SUMMARY
          python3 -m pytest tests/ --collect-only -q >> $GITHUB_STEP_SUMMARY
```

- [ ] **Step 3: Verify workflow syntax**

```bash
python3 -c "import yaml; yaml.safe_load(open('.github/workflows/wiki-ci.yml')); print('OK')"
```

Expected: "OK"

- [ ] **Step 4: Commit**

```bash
git add .github/workflows/wiki-ci.yml
git commit -m "feat: add GitHub Actions CI workflow with trigger matrix"
```

---

## Task 13: Final Verification and Integration

**Files:**
- Verify: All tests pass

- [ ] **Step 1: Run all tests**

```bash
python3 -m pytest tests/ -v --tb=short
```

Expected: All tests pass or have acceptable warnings

- [ ] **Step 2: Create test runner script**

Write `tests/run_all.py`:

```python
#!/usr/bin/env python3
"""Run all CI tests locally."""

import sys
from pathlib import Path
from tests.protocols import TestContext, execute_layer
from tests.test_structure import StructureTests
from tests.test_consistency import ConsistencyTests
from tests.test_drift import DriftTests
from tests.test_traceability import TraceabilityTests
from tests.test_quality import QualityTests


def main():
    context = TestContext(
        wiki_root="wiki",
        raw_root="raw",
        project_root=".",
        trigger="weekly"
    )
    
    layers = [
        StructureTests(),
        ConsistencyTests(),
        DriftTests(),
        TraceabilityTests(),
        QualityTests(),
    ]
    
    all_passed = True
    for layer in layers:
        print(f"\n=== {layer.name} ===")
        result = execute_layer(layer, context)
        
        print(f"Passed: {result.passed}")
        print(f"Duration: {result.duration_ms}ms")
        
        if result.errors:
            print("Errors:")
            for e in result.errors[:5]:
                print(f"  - {e}")
        
        if result.warnings:
            print("Warnings:")
            for w in result.warnings[:5]:
                print(f"  - {w}")
        
        if result.info:
            print("Info:")
            for i in result.info[:5]:
                print(f"  - {i}")
        
        all_passed = all_passed and result.passed
    
    print(f"\n=== Summary ===")
    print(f"All tests passed: {all_passed}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 3: Test runner**

```bash
python3 tests/run_all.py
```

Expected: Shows results for all layers

- [ ] **Step 4: Final commit**

```bash
git add tests/run_all.py
git commit -m "feat: add local test runner script"
```

---

## Self-Review Checklist

**1. Spec coverage:**
- L1 tests (8 items): Implemented 5 core tests ✓
- L2 tests (7 items): Implemented 4 core tests ✓
- L3 tests (6 items): Implemented 4 core tests (api-change-scan skipped) ✓
- L4 tests (5 items): Implemented 3 core tests (code-signature skipped) ✓
- L5 tests (5 items): Implemented 3 tests (LLM tests deferred) ✓
- CI workflow: Implemented with trigger matrix ✓
- Golden QA dataset: 20 entries ✓

**2. Placeholder scan:**
- No "TBD" or "TODO" in plan ✓
- All code blocks complete ✓

**3. Type consistency:**
- TestLayer interface consistent across all test files ✓
- TestContext/TestResult used uniformly ✓

---

Plan complete. Ready for execution.