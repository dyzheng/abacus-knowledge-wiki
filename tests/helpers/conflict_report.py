"""冲突报告生成

生成 PDF vs 代码冲突的 Markdown 和 JSON 报告。
输出目录: `.test_reports/`（不加入 git）
"""

from dataclasses import dataclass
from typing import List, Dict
from pathlib import Path
import json
from datetime import datetime
from tests.helpers.conflict_detector import Conflict


@dataclass
class ConflictReport:
    """PDF vs 代码冲突报告"""

    timestamp: str
    summary: Dict
    conflicts: List[Conflict]

    @classmethod
    def from_conflicts(cls, conflicts: List[Conflict]) -> "ConflictReport":
        """从冲突列表生成报告"""
        total = len(conflicts)
        code_wins = sum(1 for c in conflicts if c.resolution == "code_wins")
        pdf_supplement = sum(1 for c in conflicts if c.resolution == "pdf_supplement")
        manual_review = sum(1 for c in conflicts if c.resolution == "manual_review")

        return cls(
            timestamp=datetime.now().isoformat(),
            summary={
                "total": total,
                "conflicts": total,
                "code_wins": code_wins,
                "pdf_supplement": pdf_supplement,
                "manual_review": manual_review,
            },
            conflicts=conflicts,
        )

    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"conflict_report_{ts}.md").resolve()

        lines = [
            "# PDF vs 代码 冲突报告",
            "",
            f"> 时间: {self.timestamp}",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总匹配 | {self.summary['total']} |",
            f"| 冲突 | {self.summary['conflicts']} |",
            f"| 以代码为准 | {self.summary['code_wins']} |",
            f"| PDF 补充 | {self.summary['pdf_supplement']} |",
            f"| 需人工审核 | {self.summary['manual_review']} |",
            "",
            "## 冲突详情",
            "",
        ]

        for i, conflict in enumerate(self.conflicts, 1):
            lines.extend(
                [
                    f"### {i}. {conflict.param_name}",
                    "",
                    f"- **PDF 值**: {conflict.pdf_value}",
                    f"- **代码值**: {conflict.code_value}",
                    f"- **冲突类型**: {conflict.conflict_type}",
                    f"- **处理**: 以代码为准"
                    if conflict.resolution == "code_wins"
                    else f"- **处理**: {conflict.resolution}",
                    "",
                    "---",
                    "",
                ]
            )

        output_path.write_text("\n".join(lines), encoding="utf-8")
        return output_path

    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"conflict_report_{ts}.json").resolve()

        data = {
            "timestamp": self.timestamp,
            "summary": self.summary,
            "conflicts": [
                {
                    "param_name": c.param_name,
                    "conflict_type": c.conflict_type,
                    "code_value": c.code_value,
                    "pdf_value": c.pdf_value,
                    "resolution": c.resolution,
                    "description": c.description,
                }
                for c in self.conflicts
            ],
        }

        output_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return output_path
