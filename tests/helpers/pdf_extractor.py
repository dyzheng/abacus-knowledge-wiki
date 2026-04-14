"""PDF 知识提取器

从 PDF 全文提取结构化知识，匹配到 Wiki 页面。
"""

from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import re


@dataclass
class PdfKnowledge:
    """从 PDF 提取的知识"""

    param_name: str
    value: Optional[str]
    source: str
    wiki_page: Path


class PdfExtractor:
    """从 PDF 全文提取结构化知识"""

    CONTEXT_SIZE = 200
    CHAPTER_CONTENT_LIMIT = 300
    VALUE_MIN_LENGTH = 3
    VALUE_MAX_LENGTH = 50

    PDF_KEYWORDS_TO_PARAM: Dict[str, str] = {
        "平面波基组.*ecutwfc": "ecutwfc",
        "电荷密度截断.*ecutrho": "ecutrho",
        "KS 求解器.*ks_solver": "ks_solver",
        "混合参数.*mixing_beta": "mixing_beta",
        "自旋极化.*nspin": "nspin",
        "对称性.*symmetry": "symmetry",
        "展宽方法.*smearing": "smearing_method",
        "结构优化.*relax_method": "relax_method",
        "共轭梯度.*relax_cg_thr": "relax_cg_thr",
        "力阈值.*force_thr": "force_thr",
        "应力阈值.*stress_thr": "stress_thr",
        "k点.*kpoints": "kpoints",
        "kspacing.*kspacing": "kspacing",
    }

    PDF_CHAPTER_TO_WIKI: Dict[str, str] = {
        "平面波基组": "ecutwfc",
        "电荷密度截断": "ecutrho",
        "KS 求解器": "ks_solver",
        "混合参数": "mixing_beta",
        "自旋极化": "nspin",
        "对称性": "symmetry",
        "展宽方法": "smearing_method",
        "结构优化": "relax_method",
        "分子动力学": "md_nstep",
        "弛豫方法": "relax_method",
    }

    def extract_and_match(self, pdf_text: str, wiki_root: Path) -> List[PdfKnowledge]:
        """从 PDF 提取知识并匹配到 Wiki 页面

        Args:
            pdf_text: PDF 全文文本
            wiki_root: Wiki 根目录

        Returns:
            匹配到的 PDF 知识列表
        """
        knowledges = []
        param_dir = wiki_root / "extracted" / "parameters"
        if not wiki_root.exists() or not param_dir.exists():
            return []
        param_pages = list(param_dir.rglob("*.md"))
        param_names = {p.stem: p for p in param_pages}

        param_pattern = re.compile(
            rf"(\w+)\s*[=:]\s*([^\n,;]{{{self.VALUE_MIN_LENGTH},{self.VALUE_MAX_LENGTH}}})"
        )
        for match in param_pattern.finditer(pdf_text):
            param_name = match.group(1)
            param_value = match.group(2).strip()
            if param_name in param_names:
                context = self._get_context(pdf_text, match.start(), self.CONTEXT_SIZE)
                knowledges.append(
                    self._create_knowledge(
                        param_name, param_value, context, param_names[param_name]
                    )
                )

        for chapter, wiki_name in self.PDF_CHAPTER_TO_WIKI.items():
            if wiki_name in param_names:
                chapter_pattern = re.compile(
                    rf"##?\s*.*{chapter}.*?\n(.*?)(?=\n##|\Z)", re.DOTALL
                )
                chapter_match = chapter_pattern.search(pdf_text)
                if chapter_match:
                    chapter_content = chapter_match.group(1)[
                        : self.CHAPTER_CONTENT_LIMIT
                    ]
                    knowledges.append(
                        self._create_knowledge(
                            wiki_name, None, chapter_content, param_names[wiki_name]
                        )
                    )

        for pattern, param_name in self.PDF_KEYWORDS_TO_PARAM.items():
            if param_name in param_names:
                match = re.search(pattern, pdf_text, re.IGNORECASE)
                if match:
                    context = self._get_context(
                        pdf_text, match.start(), self.CONTEXT_SIZE
                    )
                    knowledges.append(
                        self._create_knowledge(
                            param_name, None, context, param_names[param_name]
                        )
                    )

        return self._deduplicate(knowledges)

    def _create_knowledge(
        self, param_name: str, value: Optional[str], source: str, wiki_page: Path
    ) -> PdfKnowledge:
        return PdfKnowledge(
            param_name=param_name,
            value=value,
            source=source,
            wiki_page=wiki_page,
        )

    def _get_context(self, text: str, pos: int, context_size: int) -> str:
        """获取匹配位置周围的上下文"""
        start = max(0, pos - context_size // 2)
        end = min(len(text), pos + context_size // 2)
        return text[start:end].strip()

    def _deduplicate(self, knowledges: List[PdfKnowledge]) -> List[PdfKnowledge]:
        """去重：同一参数只保留一个条目"""
        seen = set()
        result = []
        for k in knowledges:
            if k.param_name not in seen:
                seen.add(k.param_name)
                result.append(k)
        return result
