#!/usr/bin/env python3
"""
ABACUS Knowledge Wiki Index Builder

生成预编译索引，加速 Agent 加载：
- pages.json: 页面元数据
- keywords.json: 关键词索引
- cross_refs.json: Cross-reference 图
- embeddings.npy: 页面嵌入向量（可选）
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set
from datetime import datetime
from dataclasses import dataclass, asdict


@dataclass
class PageMetadata:
    """页面元数据"""
    path: str
    title: str
    page_type: str
    created: str
    keywords: List[str]
    summary: str
    word_count: int


class IndexBuilder:
    """索引构建器"""
    
    # 页面类型映射
    TYPE_MAPPING = {
        "concepts/parameters": "parameter",
        "concepts/convergence": "convergence",
        "concepts/physical-checks": "check",
        "entities/elements": "element",
        "entities/pseudopotentials": "pseudopotential",
        "entities/calculation-types": "calculation_type",
        "synthesis": "best_practice",
        "failures": "failure",
        "sources": "source",
        "debugging": "debug_guide",
        "validation": "validation",
        "development": "development",
    }
    
    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)
        self.wiki_dir = self.wiki_path / "wiki"
        self.index_dir = self.wiki_path / ".index"
        
        self.pages: Dict[str, PageMetadata] = {}
        self.keywords: Dict[str, List[str]] = {}
        self.cross_refs: Dict[str, List[str]] = {}
    
    def build(self):
        """构建索引"""
        print("Building index...")
        
        # 1. 扫描所有页面
        self._scan_pages()
        
        # 2. 提取关键词
        self._extract_keywords()
        
        # 3. 解析 Cross-references
        self._parse_cross_refs()
        
        # 4. 生成索引文件
        self._generate_index_files()
        
        print(f"Index built: {len(self.pages)} pages, {len(self.keywords)} keywords")
    
    def _scan_pages(self):
        """扫描所有页面"""
        for md_file in self.wiki_dir.rglob("*.md"):
            rel_path = md_file.relative_to(self.wiki_dir)
            
            # 跳过特殊文件
            if rel_path.name in ["index.md", "log.md"]:
                continue
            
            content = md_file.read_text(encoding="utf-8")
            
            # 提取元数据
            metadata = self._extract_metadata(str(rel_path), content)
            self.pages[str(rel_path)] = metadata
    
    def _extract_metadata(self, path: str, content: str) -> PageMetadata:
        """提取页面元数据"""
        # 提取标题
        title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else Path(path).stem
        
        # 确定页面类型
        page_type = "unknown"
        for path_prefix, type_name in self.TYPE_MAPPING.items():
            if path.startswith(path_prefix):
                page_type = type_name
                break
        
        # 提取创建日期
        created_match = re.search(r'\*Created: ([\d-]+)\*', content)
        created = created_match.group(1) if created_match else ""
        
        # 提取摘要（第一段非标题内容）
        lines = content.split('\n')
        summary_lines = []
        in_summary = False
        for line in lines:
            if line.startswith('#'):
                if in_summary:
                    break
                continue
            if line.startswith('---'):
                continue
            if line.strip():
                in_summary = True
                summary_lines.append(line.strip())
        summary = ' '.join(summary_lines[:3])[:200]  # 取前3行，最多200字符
        
        # 计算词数
        word_count = len(content.split())
        
        return PageMetadata(
            path=path,
            title=title,
            page_type=page_type,
            created=created,
            keywords=[],  # 后续填充
            summary=summary,
            word_count=word_count
        )
    
    def _extract_keywords(self):
        """提取关键词"""
        # 关键词来源：
        # 1. 页面标题
        # 2. [[]] 链接
        # 3. 加粗文本
        
        for path, metadata in self.pages.items():
            content = (self.wiki_dir / path).read_text(encoding="utf-8")
            keywords = set()
            
            # 从标题提取
            title_words = re.findall(r'\w+', metadata.title.lower())
            keywords.update(title_words)
            
            # 从 [[]] 链接提取
            links = re.findall(r'\[\[([^\]]+)\]\]', content)
            keywords.update(link.lower() for link in links)
            
            # 从加粗文本提取
            bold = re.findall(r'\*\*([^*]+)\*\*', content)
            for text in bold:
                words = re.findall(r'\w+', text.lower())
                keywords.update(words)
            
            # 过滤短词
            keywords = {kw for kw in keywords if len(kw) > 2}
            
            metadata.keywords = sorted(list(keywords))
            
            # 更新关键词索引
            for kw in keywords:
                if kw not in self.keywords:
                    self.keywords[kw] = []
                self.keywords[kw].append(path)
    
    def _parse_cross_refs(self):
        """解析 Cross-references"""
        for path, metadata in self.pages.items():
            content = (self.wiki_dir / path).read_text(encoding="utf-8")
            
            # 提取链接
            links = re.findall(r'\[\[([^\]]+)\]\]', content)
            
            # 标准化链接（去掉 .md 后缀）
            normalized_links = []
            for link in links:
                link = link.replace('.md', '')
                normalized_links.append(link)
            
            # 存储正向链接
            page_stem = path.replace('.md', '')
            self.cross_refs[page_stem] = normalized_links
    
    def _generate_index_files(self):
        """生成索引文件"""
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. pages.json
        pages_data = {
            "pages": [asdict(p) for p in self.pages.values()],
            "stats": {
                "total_pages": len(self.pages),
                "by_type": self._count_by_type(),
                "last_updated": datetime.now().isoformat()
            }
        }
        
        with open(self.index_dir / "pages.json", 'w', encoding="utf-8") as f:
            json.dump(pages_data, f, indent=2, ensure_ascii=False)
        
        # 2. keywords.json
        with open(self.index_dir / "keywords.json", 'w', encoding="utf-8") as f:
            json.dump(self.keywords, f, indent=2, ensure_ascii=False)
        
        # 3. cross_refs.json
        with open(self.index_dir / "cross_refs.json", 'w', encoding="utf-8") as f:
            json.dump(self.cross_refs, f, indent=2, ensure_ascii=False)
        
        print(f"Index files generated in {self.index_dir}")
    
    def _count_by_type(self) -> Dict[str, int]:
        """按类型统计"""
        counts = {}
        for metadata in self.pages.values():
            page_type = metadata.page_type
            counts[page_type] = counts.get(page_type, 0) + 1
        return counts


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ABACUS Knowledge Wiki Index Builder")
    parser.add_argument("wiki_path", help="Path to wiki root")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    builder = IndexBuilder(args.wiki_path)
    builder.build()
    
    if args.verbose:
        print("\nPages by type:")
        for page_type, count in builder._count_by_type().items():
            print(f"  {page_type}: {count}")
        
        print(f"\nTop keywords:")
        sorted_kw = sorted(builder.keywords.items(), key=lambda x: len(x[1]), reverse=True)
        for kw, pages in sorted_kw[:20]:
            print(f"  {kw}: {len(pages)} pages")


if __name__ == "__main__":
    main()