"""代码真相 vs Wiki 冲突报告生成

生成代码真相 vs Wiki 冲突的 Markdown 和 JSON 报告。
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
    """代码真相 vs Wiki 冲突报告"""

    timestamp: str
    summary: Dict
    conflicts: List[Conflict]

    @classmethod
    def from_conflicts(cls, conflicts: List[Conflict]) -> "ConflictReport":
        """从冲突列表生成报告"""
        total = len(conflicts)
        code_wins = sum(1 for c in conflicts if c.resolution == "code_wins")
        wiki_supplement = sum(1 for c in conflicts if c.resolution == "wiki_supplement")
        manual_review = sum(1 for c in conflicts if c.resolution == "manual_review")

        return cls(
            timestamp=datetime.now().isoformat(),
            summary={
                "total": total,
                "conflicts": total,
                "code_wins": code_wins,
                "wiki_supplement": wiki_supplement,
                "manual_review": manual_review,
            },
            conflicts=conflicts,
        )

    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"code_truth_report_{ts}.md").resolve()

        lines = [
            "# 代码真相 vs Wiki 冲突报告",
            "",
            f"> 时间: {self.timestamp}",
            f"> 源码: raw/abacus-source/source/source_io/module_parameter/input_parameter.h",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总检查 | {self.summary['total']} |",
            f"| 默认值冲突 | {self.summary['code_wins']} |",
            f"| Wiki 需补充 | {self.summary['wiki_supplement']} |",
            f"| 需人工审核 | {self.summary['manual_review']} |",
            "",
            "## 冲突详情",
            "",
        ]

        # 分组显示
        conflicts_by_type = {}
        for c in self.conflicts:
            conflicts_by_type.setdefault(c.conflict_type, []).append(c)

        type_labels = {
            "default_value": "### 一、默认值冲突（以代码为准）",
            "param_not_in_wiki": "### 二、代码有但 Wiki 未记录（建议补充）",
            "wiki_only": "### 三、Wiki 有但代码未找到（需人工审核）",
        }

        for conflict_type, label in type_labels.items():
            if conflict_type in conflicts_by_type:
                lines.append(label)
                lines.append("")
                for i, conflict in enumerate(conflicts_by_type[conflict_type], 1):
                    lines.extend([
                        f"{i}. **{conflict.param_name}**",
                        f"   - 代码值: `{conflict.code_value}`",
                        f"   - Wiki 值: `{conflict.wiki_value}`",
                        f"   - 处理: {'✅ 以代码为准，更新 Wiki' if conflict.resolution == 'code_wins' else '📝 建议补充到 Wiki' if conflict.resolution == 'wiki_supplement' else '⚠️ 需人工审核'}",
                        "",
                    ])
                lines.append("")

        output_path.write_text("\n".join(lines), encoding="utf-8")
        return output_path

    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = (output_dir / f"code_truth_report_{ts}.json").resolve()

        data = {
            "timestamp": self.timestamp,
            "summary": self.summary,
            "conflicts": [
                {
                    "param_name": c.param_name,
                    "conflict_type": c.conflict_type,
                    "code_value": c.code_value,
                    "wiki_value": c.wiki_value,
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
