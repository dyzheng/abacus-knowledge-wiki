"""Wiki link parser for [[link]] format.

改进版：使用文件索引表解析链接，更 robust。

链接解析策略：
1. 查索引表：直接匹配代号
2. 目录链接：`[[path/]]` → 检查目录或 index.md
3. 短链接：`[[name]]` → 查索引表获取完整路径
"""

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
    """Parse Obsidian-style wiki links.

    使用 WikiIndex 索引表解析链接，避免复杂的路径推断。
    """

    LINK_PATTERN = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")

    EXCLUDE_PATTERNS = [
        re.compile(r"^\s*#"),
        re.compile(r'^["\$]'),
        re.compile(r"^-"),
        re.compile(r"^\s*[=~]"),
        re.compile(r"^\s*\$\(\("),
        re.compile(r"[\u4e00-\u9fff]"),
    ]

    FIX_PATTERNS = [
        (re.compile(r"\.md$"), ""),
    ]

    def __init__(self, wiki_root: Path = None):
        """初始化解析器

        Args:
            wiki_root: Wiki 根目录，用于加载索引
        """
        self.wiki_root = wiki_root
        self._index = None

        if wiki_root:
            from tests.helpers.wiki_index import WikiIndex

            self._index = WikiIndex(wiki_root)

    def extract_links(self, content: str, source_file: Path) -> List[WikiLink]:
        """Extract all wiki links from content.

        过滤掉明显的非链接模式（如 shell 语法）。
        """
        links = []
        lines = content.split("\n")

        for i, line in enumerate(lines, 1):
            for match in self.LINK_PATTERN.finditer(line):
                target = match.group(1).strip()
                display = match.group(2) if match.group(2) else None

                # 排除非链接模式
                if any(p.match(target) for p in self.EXCLUDE_PATTERNS):
                    continue

                # 修正链接（如移除 .md 后缀）
                for pattern, replacement in self.FIX_PATTERNS:
                    target = pattern.sub(replacement, target)

                links.append(
                    WikiLink(
                        raw=match.group(0),
                        target=target,
                        display=display,
                        source_file=source_file,
                        line_number=i,
                    )
                )

        return links

    def resolve_link(self, link: WikiLink, wiki_root: Path = None) -> Optional[Path]:
        """Resolve wiki link to actual file path.

        使用索引表解析，优先查表，避免路径推断。
        """
        if wiki_root is None:
            wiki_root = self.wiki_root

        if wiki_root is None:
            return None

        target = link.target

        # 使用索引表解析
        if self._index:
            path = self._index.resolve(target)
            if path:
                # 目录链接
                if path.endswith("/"):
                    index_file = wiki_root / path / "index.md"
                    if index_file.exists():
                        return index_file
                    return wiki_root / path
                # 文件链接
                return wiki_root / path

        # 备用：直接路径检查（兼容旧逻辑）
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
        """Find all broken wiki links.

        使用索引表验证链接有效性。
        """
        # 确保索引已加载
        if self._index is None or self.wiki_root != wiki_root:
            from tests.helpers.wiki_index import WikiIndex

            self.wiki_root = wiki_root
            self._index = WikiIndex(wiki_root)

        broken = []

        for md_file in wiki_root.rglob("*.md"):
            content = md_file.read_text(encoding="utf-8")
            links = self.extract_links(content, md_file)

            for link in links:
                # 使用索引表检查
                if not self._index.exists(link.target):
                    broken.append(link)

        return broken
