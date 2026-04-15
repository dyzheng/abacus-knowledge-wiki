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
        """判断两个值是否实质性不同"""
        # 规范化比较
        code_norm = code_val.strip().lower().replace('"', "")
        wiki_norm = wiki_val.strip().lower().replace('"', "")

        # 完全相同
        if code_norm == wiki_norm:
            return False

        # 对于条件性默认值（如 "50 (PW) / 100 (LCAO)"），检查 wiki 值是否匹配任一条件
        if " / " in code_norm:
            # Extract all numeric values from code
            code_parts = code_norm.split(" / ")
            for part in code_parts:
                part_nums = re.findall(r"[\d.]+", part.strip())
                wiki_nums = re.findall(r"[\d.]+", wiki_norm)
                if part_nums and wiki_nums:
                    try:
                        if abs(float(part_nums[0]) - float(wiki_nums[0])) < 0.001:
                            return False  # Wiki matches one of the conditional values
                    except ValueError:
                        pass
            return True

        # 提取数字比较
        code_nums = re.findall(r"[\d.]+", code_norm)
        wiki_nums = re.findall(r"[\d.]+", wiki_norm)

        if code_nums and wiki_nums:
            try:
                if abs(float(code_nums[0]) - float(wiki_nums[0])) > 0.001:
                    return True
            except ValueError:
                pass
        else:
            # 非数字值，直接比较
            if code_norm != wiki_norm:
                return True

        # 如果数字相同但 Wiki 有额外说明（如单位），不算冲突
        if code_nums and wiki_nums and code_nums[0] == wiki_nums[0]:
            return False

        return True
