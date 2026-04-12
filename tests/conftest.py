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