"""冲突检测器

检测代码 vs PDF 的冲突：默认值、功能描述、参数存在性。
"""

from dataclasses import dataclass
from typing import List, Optional
import re


@dataclass
class Conflict:
    """冲突详情"""

    param_name: str
    conflict_type: str  # "default_value" | "param_not_in_code" | "feature_description"
    code_value: Optional[str]
    pdf_value: Optional[str]
    resolution: str  # "code_wins" | "pdf_supplement" | "manual_review"
    description: str = ""


class ConflictDetector:
    """检测代码与 PDF 之间的冲突"""

    def detect(
        self,
        param_name: str,
        code_value: Optional[str],
        pdf_value: Optional[str],
    ) -> List[Conflict]:
        """检测单个参数的冲突

        Args:
            param_name: 参数名
            code_value: 代码中的值
            pdf_value: PDF 中的值

        Returns:
            冲突列表
        """
        conflicts = []

        # 情况1: 代码和 PDF 都有值，但不同
        if code_value and pdf_value and self._values_differ(code_value, pdf_value):
            conflicts.append(
                Conflict(
                    param_name=param_name,
                    conflict_type="default_value",
                    code_value=code_value,
                    pdf_value=pdf_value,
                    resolution="code_wins",
                    description=f"默认值冲突：代码={code_value}, PDF={pdf_value}",
                )
            )

        # 情况2: PDF 有参数，代码无
        elif pdf_value and not code_value:
            conflicts.append(
                Conflict(
                    param_name=param_name,
                    conflict_type="param_not_in_code",
                    code_value=None,
                    pdf_value=pdf_value,
                    resolution="pdf_supplement",
                    description=f"PDF 提及参数 {param_name}，但代码中未找到",
                )
            )

        # 情况3: 代码有参数，PDF 无 → 不是冲突，是代码新增

        return conflicts

    def _values_differ(self, code_val: str, pdf_val: str) -> bool:
        """判断两个值是否实质性不同"""
        # 规范化比较
        code_norm = code_val.strip().lower()
        pdf_norm = pdf_val.strip().lower()

        if code_norm == pdf_norm:
            return False

        # 数字比较（忽略单位）
        code_num = re.findall(r"[\d.]+", code_norm)
        pdf_num = re.findall(r"[\d.]+", pdf_norm)

        if code_num and pdf_num:
            try:
                return abs(float(code_num[0]) - float(pdf_num[0])) > 0.001
            except ValueError:
                pass

        return True
