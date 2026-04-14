"""知识融合器

将代码真相源与 PDF 补充说明融合到单一 Wiki 页面。
"""

from pathlib import Path
from typing import List
from tests.helpers.conflict_detector import Conflict


class KnowledgeFuser:
    """融合代码 + PDF 知识"""

    def fuse(
        self,
        wiki_page: Path,
        pdf_content: str,
        conflicts: List[Conflict],
    ) -> str:
        """融合知识到 Wiki 页面

        Args:
            wiki_page: Wiki 页面路径
            pdf_content: PDF 相关内容
            conflicts: 冲突列表

        Returns:
            融合后的 Wiki 内容
        """
        original = wiki_page.read_text(encoding="utf-8", errors="ignore")
        lines = original.strip().split("\n")

        # 确保有置信度标注
        if "置信度" not in original:
            lines.insert(1, "\n> 置信度: EXTRACTED (真相源: 代码)\n")

        # 添加 PDF 补充说明
        if pdf_content:
            lines.append("")
            lines.append("## 📖 PDF 补充说明")
            lines.append("")
            lines.append(pdf_content)

        # 添加冲突标注
        param_conflicts = [c for c in conflicts if c.param_name == wiki_page.stem]
        if param_conflicts:
            lines.append("")
            lines.append("## ⚠️ PDF 与代码差异")
            lines.append("")
            for conflict in param_conflicts:
                lines.append(f"- PDF 值: {conflict.pdf_value}")
                lines.append(f"- 代码值: {conflict.code_value}")
                lines.append(f"- 处理: 以代码为准")
                lines.append("")

        return "\n".join(lines)
