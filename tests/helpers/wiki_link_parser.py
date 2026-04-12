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