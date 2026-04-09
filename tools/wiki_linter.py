#!/usr/bin/env python3
"""
ABACUS Knowledge Wiki Linter

检查知识库健康状态：
- Cross-reference 有效性
- 索引完整性
- 页面格式规范
- 内容一致性
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class LintIssue:
    """Lint 问题"""
    level: str  # ERROR, WARNING, INFO
    category: str
    message: str
    location: str
    suggestion: str = ""


@dataclass
class LintReport:
    """Lint 报告"""
    timestamp: str
    issues: List[LintIssue] = field(default_factory=list)
    
    @property
    def error_count(self) -> int:
        return len([i for i in self.issues if i.level == "ERROR"])
    
    @property
    def warning_count(self) -> int:
        return len([i for i in self.issues if i.level == "WARNING"])
    
    @property
    def info_count(self) -> int:
        return len([i for i in self.issues if i.level == "INFO"])


class WikiLinter:
    """Wiki Linter"""
    
    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)
        self.wiki_dir = self.wiki_path / "wiki"
        self.index_path = self.wiki_dir / "index.md"
        self.log_path = self.wiki_dir / "log.md"
        
        self.pages: Dict[str, str] = {}  # path -> content
        self.links: Dict[str, Set[str]] = {}  # page -> linked_pages
        self.backlinks: Dict[str, Set[str]] = {}  # page -> pages linking to it
        
    def lint(self) -> LintReport:
        """执行 Lint 检查"""
        report = LintReport(timestamp=datetime.now().isoformat())
        
        # 1. 加载所有页面
        self._load_pages()
        
        # 2. 解析 Cross-references
        self._parse_links()
        
        # 3. 检查项
        self._check_cross_references(report)
        self._check_index(report)
        self._check_log(report)
        self._check_page_format(report)
        self._check_content_consistency(report)
        
        return report
    
    def _load_pages(self):
        """加载所有 wiki 页面"""
        for md_file in self.wiki_dir.rglob("*.md"):
            rel_path = md_file.relative_to(self.wiki_dir)
            self.pages[str(rel_path)] = md_file.read_text(encoding="utf-8")
    
    def _parse_links(self):
        """解析所有 Cross-references"""
        link_pattern = re.compile(r'\[\[([^\]]+)\]\]')
        
        for page_path, content in self.pages.items():
            links = set()
            for match in link_pattern.finditer(content):
                target = match.group(1)
                links.add(target)
            
            self.links[page_path] = links
            
            # 更新 backlinks
            for target in links:
                if target not in self.backlinks:
                    self.backlinks[target] = set()
                self.backlinks[target].add(page_path)
    
    def _check_cross_references(self, report: LintReport):
        """检查 Cross-reference 有效性"""
        # 收集所有实际页面
        actual_pages = set()
        for page_path in self.pages.keys():
            # 去掉 .md 后缀
            stem = page_path.replace(".md", "")
            actual_pages.add(stem)
            # 也添加不带父目录的版本
            actual_pages.add(Path(page_path).stem)
        
        # 检查每个链接是否指向存在的页面
        for page_path, links in self.links.items():
            for target in links:
                # 尝试多种匹配方式
                target_variants = [
                    target,
                    target + ".md",
                    target.replace("-", "_"),
                ]
                
                found = any(v in actual_pages for v in target_variants)
                
                if not found:
                    report.issues.append(LintIssue(
                        level="WARNING",
                        category="cross-reference",
                        message=f"Broken link: [[{target}]]",
                        location=page_path,
                        suggestion=f"检查 [[{target}]] 是否存在，或更新链接"
                    ))
    
    def _check_index(self, report: LintReport):
        """检查索引完整性"""
        if not self.index_path.exists():
            report.issues.append(LintIssue(
                level="ERROR",
                category="index",
                message="index.md 不存在",
                location="wiki/index.md",
                suggestion="创建 index.md"
            ))
            return
        
        index_content = self.pages.get("index.md", "")
        
        # 检查索引中提到的页面是否存在
        link_pattern = re.compile(r'\[\[([^\]]+)\]\]')
        indexed_pages = set(link_pattern.findall(index_content))
        
        # 检查实际页面是否都在索引中
        for page_path in self.pages.keys():
            if page_path == "index.md" or page_path == "log.md":
                continue
            
            page_stem = page_path.replace(".md", "")
            if page_stem not in indexed_pages and Path(page_path).stem not in indexed_pages:
                report.issues.append(LintIssue(
                    level="INFO",
                    category="index",
                    message=f"页面未在索引中: {page_path}",
                    location="wiki/index.md",
                    suggestion=f"在 index.md 中添加 [[{page_stem}]]"
                ))
    
    def _check_log(self, report: LintReport):
        """检查日志完整性"""
        if not self.log_path.exists():
            report.issues.append(LintIssue(
                level="ERROR",
                category="log",
                message="log.md 不存在",
                location="wiki/log.md",
                suggestion="创建 log.md"
            ))
            return
        
        log_content = self.pages.get("log.md", "")
        
        # 检查是否有操作记录
        if "ingest" not in log_content.lower():
            report.issues.append(LintIssue(
                level="WARNING",
                category="log",
                message="log.md 无 ingest 记录",
                location="wiki/log.md",
                suggestion="记录摄入操作"
            ))
    
    def _check_page_format(self, report: LintReport):
        """检查页面格式"""
        for page_path, content in self.pages.items():
            # 检查标题
            if not content.startswith("# "):
                report.issues.append(LintIssue(
                    level="WARNING",
                    category="format",
                    message="页面缺少一级标题",
                    location=page_path,
                    suggestion="添加 # 标题"
                ))
            
            # 检查创建日期
            if "*Created:" not in content:
                report.issues.append(LintIssue(
                    level="INFO",
                    category="format",
                    message="缺少创建日期",
                    location=page_path,
                    suggestion="添加 *Created: YYYY-MM-DD*"
                ))
            
            # 检查来源
            if "*Sources:" not in content and page_path not in ["index.md", "log.md"]:
                report.issues.append(LintIssue(
                    level="INFO",
                    category="format",
                    message="缺少来源标注",
                    location=page_path,
                    suggestion="添加 *Sources: N*"
                ))
    
    def _check_content_consistency(self, report: LintReport):
        """检查内容一致性"""
        # 检查参数默认值是否一致
        param_pattern = re.compile(r'\*\*默认值\*\*\s*\|\s*([^\|]+)')
        
        param_values = {}  # param -> [(page, value)]
        
        for page_path, content in self.pages.items():
            if "concepts/parameters" in page_path:
                matches = param_pattern.findall(content)
                for match in matches:
                    # 提取参数名
                    title_match = re.search(r'^# (\w+)', content, re.MULTILINE)
                    if title_match:
                        param_name = title_match.group(1)
                        if param_name not in param_values:
                            param_values[param_name] = []
                        param_values[param_name].append((page_path, match.strip()))
        
        # 检查是否有同一参数多个不同值
        for param, locations in param_values.items():
            values = [v for _, v in locations]
            if len(set(values)) > 1:
                report.issues.append(LintIssue(
                    level="WARNING",
                    category="consistency",
                    message=f"参数 {param} 有不同的默认值",
                    location=", ".join(p for p, _ in locations),
                    suggestion="统一参数默认值"
                ))
    
    def generate_report_markdown(self, report: LintReport) -> str:
        """生成 Markdown 格式的报告"""
        lines = [
            f"# Lint Report {report.timestamp}",
            "",
            "## 检查结果",
            "",
            "| 检查项 | 状态 | 问题数 |",
            "|--------|------|--------|",
            f"| 错误 | {'✅' if report.error_count == 0 else '❌'} | {report.error_count} |",
            f"| 警告 | {'✅' if report.warning_count == 0 else '⚠️'} | {report.warning_count} |",
            f"| 信息 | {'✅' if report.info_count == 0 else 'ℹ️'} | {report.info_count} |",
            "",
        ]
        
        if report.issues:
            lines.append("## 问题列表")
            lines.append("")
            
            # 按严重程度分组
            for level in ["ERROR", "WARNING", "INFO"]:
                issues = [i for i in report.issues if i.level == level]
                if issues:
                    lines.append(f"### {level}")
                    lines.append("")
                    for issue in issues:
                        lines.append(f"**{issue.category}**: {issue.message}")
                        lines.append(f"- 位置: {issue.location}")
                        if issue.suggestion:
                            lines.append(f"- 建议: {issue.suggestion}")
                        lines.append("")
        
        else:
            lines.append("✅ 所有检查通过！")
            lines.append("")
        
        lines.append("---")
        lines.append(f"*Generated: {report.timestamp}*")
        
        return "\n".join(lines)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ABACUS Knowledge Wiki Linter")
    parser.add_argument("wiki_path", help="Path to wiki root")
    parser.add_argument("--output", "-o", help="Output report file", default=None)
    parser.add_argument("--fix", action="store_true", help="Attempt to fix issues")
    
    args = parser.parse_args()
    
    linter = WikiLinter(args.wiki_path)
    report = linter.lint()
    
    # 输出报告
    markdown = linter.generate_report_markdown(report)
    
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(markdown, encoding="utf-8")
        print(f"Report saved to {args.output}")
    else:
        print(markdown)
    
    # 返回状态码
    return 0 if report.error_count == 0 else 1


if __name__ == "__main__":
    exit(main())