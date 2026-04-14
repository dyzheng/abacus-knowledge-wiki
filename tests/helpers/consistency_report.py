"""全量一致性报告结构

生成 Markdown 和 JSON 格式的一致性验证报告。
输出目录: `.test_reports/`（不加入 git）
"""

from dataclasses import dataclass, field
from typing import List, Dict
from pathlib import Path
import json
from datetime import datetime


@dataclass
class IssueDetail:
    """不一致问题详情"""

    page: str
    confidence: str
    score: int
    issues: List[str]
    source_ref: str = ""
    suggestion: str = "需人工检查"


@dataclass
class ConsistencyReport:
    """全量一致性验证报告"""

    timestamp: str
    raw_commit: str
    summary: Dict
    issues: List[IssueDetail] = field(default_factory=list)

    @classmethod
    def from_results(cls, results: List[Dict]) -> "ConsistencyReport":
        """从验证结果生成报告

        Args:
            results: 验证结果列表，每项包含:
                - page: Wiki 页面路径
                - consistency_score: 一致性评分 (0-10)
                - confidence: 置信度 (EXTRACTED/INFERRED/GUIDE)
                - issues: 问题列表
                - source_ref: 源码引用（可选）

        Returns:
            ConsistencyReport 实例
        """
        total = len(results)
        consistent = sum(1 for r in results if r.get("consistency_score", 0) >= 7)
        inconsistent = sum(1 for r in results if 0 < r.get("consistency_score", 0) < 7)
        unverifiable = sum(1 for r in results if r.get("consistency_score", 0) == 0)
        avg_score = (
            sum(r.get("consistency_score", 0) for r in results) / total
            if total > 0
            else 0.0
        )

        issues = [
            IssueDetail(
                page=r.get("page", ""),
                confidence=r.get("confidence", "UNKNOWN"),
                score=r.get("consistency_score", 0),
                issues=r.get("issues", []),
                source_ref=r.get("source_ref", ""),
                suggestion=r.get("suggestion", "需人工检查"),
            )
            for r in results
            if r.get("consistency_score", 0) < 7
        ]

        return cls(
            timestamp=datetime.now().isoformat(),
            raw_commit="",
            summary={
                "total": total,
                "consistent": consistent,
                "inconsistent": inconsistent,
                "unverifiable": unverifiable,
                "avg_score": round(avg_score, 1),
            },
            issues=issues,
        )

    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告

        Args:
            output_dir: 输出目录

        Returns:
            保存的文件路径
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"full_consistency_report_{ts}.md").resolve()

        content = self._generate_markdown()
        output_path.write_text(content, encoding="utf-8")

        return output_path

    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告

        Args:
            output_dir: 输出目录

        Returns:
            保存的文件路径
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"full_consistency_report_{ts}.json").resolve()

        data = {
            "timestamp": self.timestamp,
            "raw_commit": self.raw_commit,
            "summary": self.summary,
            "issues": [
                {
                    "page": i.page,
                    "confidence": i.confidence,
                    "score": i.score,
                    "issues": i.issues,
                    "source_ref": i.source_ref,
                    "suggestion": i.suggestion,
                }
                for i in self.issues
            ],
        }

        output_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        return output_path

    def _generate_markdown(self) -> str:
        """生成 Markdown 格式报告"""
        lines = [
            "# Wiki→Code 全量一致性验证报告",
            "",
            f"> 时间: {self.timestamp}",
            f"> Raw commit: {self.raw_commit or '未指定'}",
            f"> Wiki 页面总数: {self.summary['total']}",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总页面 | {self.summary['total']} |",
            f"| 一致 | {self.summary['consistent']} |",
            f"| 不一致 | {self.summary['inconsistent']} |",
            f"| 无法验证 | {self.summary['unverifiable']} |",
            f"| 平均评分 | {self.summary['avg_score']:.1f} |",
            "",
            "## 不一致详情（按评分升序）",
            "",
        ]

        if not self.issues:
            lines.extend(["**所有页面一致性良好，无需修复。**", ""])
        else:
            sorted_issues = sorted(self.issues, key=lambda x: x.score)

            for i, issue in enumerate(sorted_issues, 1):
                status = "❌ 不一致" if issue.score > 0 else "❓ 无法验证"
                lines.extend(
                    [
                        f"### {i}. `{issue.page}`",
                        "",
                        f"- **置信度**: {issue.confidence}",
                        f"- **评分**: {issue.score}/10",
                        f"- **状态**: {status}",
                        "",
                        "**问题列表**:",
                        "",
                    ]
                )
                for issue_text in issue.issues:
                    lines.append(f"- {issue_text}")

                if issue.source_ref:
                    lines.extend(["", f"**源码参考**: `{issue.source_ref}`"])
                lines.extend(["", f"**建议更新**: {issue.suggestion}", "", "---", ""])

        return "\n".join(lines)
