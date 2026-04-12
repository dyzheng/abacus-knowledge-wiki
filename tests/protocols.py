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