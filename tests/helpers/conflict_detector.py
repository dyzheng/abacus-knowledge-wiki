"""代码真相 vs Wiki 冲突检测器

检测代码真相源与现有 Wiki 页面的冲突。
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Union
import re


@dataclass
class Conflict:
    """冲突详情"""

    param_name: str
    conflict_type: str  # "default_value" | "param_not_in_wiki" | "wiki_only"
    code_value: Optional[str]
    wiki_value: Optional[str]
    resolution: str  # "code_wins" | "wiki_supplement" | "manual_review"
    description: str = ""


class ConflictDetector:
    """检测代码真相与 Wiki 的冲突"""

    def detect_all(
        self,
        code_params: Union[
            Dict[str, str], Dict[str, object]
        ],  # param_name → code_value or CodeDefaultInfo
        wiki_params: Dict[str, str],  # param_name → wiki_value
    ) -> List[Conflict]:
        """检测所有冲突

        Args:
            code_params: 代码参数映射，可以是简单值或 CodeDefaultInfo 对象
            wiki_params: Wiki 参数映射

        Returns:
            冲突列表
        """
        conflicts = []

        all_params = set(code_params.keys()) | set(wiki_params.keys())

        for param in sorted(all_params):
            code_entry = code_params.get(param)
            wiki_val = wiki_params.get(param)

            # Extract the actual code value for comparison
            code_val = self._get_code_value(code_entry)

            if code_val and wiki_val:
                # 两者都有值，检查是否冲突
                if self._values_differ(code_val, wiki_val):
                    conflicts.append(
                        Conflict(
                            param_name=param,
                            conflict_type="default_value",
                            code_value=code_val,
                            wiki_value=wiki_val,
                            resolution="code_wins",
                            description=f"默认值冲突：代码={code_val}, Wiki={wiki_val}",
                        )
                    )
                # else: 一致，无冲突

            elif code_val and not wiki_val:
                # 代码有，Wiki 无 → 建议补充
                conflicts.append(
                    Conflict(
                        param_name=param,
                        conflict_type="param_not_in_wiki",
                        code_value=code_val,
                        wiki_value=None,
                        resolution="wiki_supplement",
                        description=f"代码有参数 {param}，但 Wiki 中未记录",
                    )
                )

            elif wiki_val and not code_val:
                # Wiki 有，代码无 → 可能是废弃参数或非 input_parameter.h 中的参数
                conflicts.append(
                    Conflict(
                        param_name=param,
                        conflict_type="wiki_only",
                        code_value=None,
                        wiki_value=wiki_val,
                        resolution="manual_review",
                        description=f"Wiki 记录参数 {param}，但代码 input_parameter.h 中未找到",
                    )
                )

        return conflicts

    def _get_code_value(self, code_entry) -> Optional[str]:
        """从代码参数条目中提取用于比较的值

        支持两种格式：
        - 简单字符串值
        - CodeDefaultInfo 对象（使用 actual 字段）
        """
        if code_entry is None:
            return None

        # Check if it's a CodeDefaultInfo-like object
        if hasattr(code_entry, "actual"):
            return code_entry.actual

        # Otherwise treat as simple string
        return str(code_entry)

    def _values_differ(self, code_val: str, wiki_val: str) -> bool:
        """判断两个值是否实质性不同

        增强版：处理条件默认值的自然语言描述
        """
        # 1. 规范化
        code_norm = code_val.strip().lower().replace('"', "")
        wiki_norm = wiki_val.strip().lower().replace('"', "")

        # 2. 完全相同
        if code_norm == wiki_norm:
            return False

        # 3. Wiki 是条件描述（包含 "/" 或 "自动" 或 "见下表"）
        wiki_is_conditional = (
            "/" in wiki_norm
            or "自动" in wiki_norm
            or "见下表" in wiki_norm
            or "取决于" in wiki_norm
            or "视情况" in wiki_norm
        )

        # 4. 代码是条件描述
        code_is_conditional = "/" in code_norm and (
            "(" in code_norm or "==" in code_norm
        )

        # 5. 两者都是条件描述 → 提取数字比较
        if wiki_is_conditional or code_is_conditional:
            wiki_nums = self._extract_all_numbers(wiki_norm)
            code_nums = self._extract_all_numbers(code_norm)

            # 如果数字集合完全匹配 → 一致
            if wiki_nums and code_nums:
                wiki_num_set = set(wiki_nums)
                code_num_set = set(code_nums)

                # Wiki 的数字都出现在代码中 → 一致
                if wiki_num_set.issubset(code_num_set) or code_num_set.issubset(
                    wiki_num_set
                ):
                    return False

                # 有部分重叠 → 可能一致，不算冲突
                if wiki_num_set & code_num_set:
                    return False

            # Wiki 说"自动"，代码有条件值 → 一致
            if "自动" in wiki_norm or "见下表" in wiki_norm:
                if code_is_conditional:
                    return False

        # 6. 两者都是具体值 → 直接比较
        code_num = self._extract_first_number(code_norm)
        wiki_num = self._extract_first_number(wiki_norm)

        if code_num is not None and wiki_num is not None:
            return abs(code_num - wiki_num) > 0.001

        # 7. 非数字值，直接比较
        return code_norm != wiki_norm

    def _extract_all_numbers(self, text: str) -> list:
        """提取文本中的所有数字（浮点数）"""
        matches = re.findall(r"[\d]+\.?[\d]*", text)
        return [float(m) for m in matches if m]

    def _extract_first_number(self, text: str) -> Optional[float]:
        """提取文本中的第一个数字（浮点数）"""
        match = re.search(r"[\d]+\.?[\d]*", text)
        if match:
            return float(match.group())
        return None
