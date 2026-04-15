"""代码真相提取器

从 ABACUS 源码（input_parameter.h 等）提取参数默认值定义。
这是方案C的真相源。
"""

from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass, field
import re


@dataclass
class CodeParameter:
    """从源码提取的参数定义"""

    name: str
    default_value: str
    source_file: str
    line_number: int
    param_type: str = "unknown"  # int, double, bool, string, vector


@dataclass
class DefaultValueCondition:
    """一个条件默认值"""

    condition: str  # e.g., "basis_type == 'lcao'"
    value: str  # e.g., "100"
    source_file: str = ""
    line_number: int = 0


@dataclass
class CodeDefaultInfo:
    """参数的完整默认值信息"""

    name: str
    initial: str  # initial value from input_parameter.h
    actual: str  # actual effective default (may differ from initial)
    conditions: List[DefaultValueCondition] = field(default_factory=list)
    source_file: str = ""
    line_number: int = 0
    param_type: str = "unknown"


class CodeTruthExtractor:
    """从源码提取参数真相"""

    # 参数文件搜索路径（相对 raw_root）
    PARAM_FILES = [
        "source/source_io/module_parameter/input_parameter.h",
        "source/source_io/module_parameter/read_input_item_elec_stru.cpp",
        "source/source_io/module_parameter/read_input_item_relax.cpp",
        "source/source_io/module_parameter/read_input_item_system.cpp",
        "source/source_io/module_parameter/read_input_item_other.cpp",
        "source/source_io/module_parameter/read_input_item_output.cpp",
        "source/source_io/module_parameter/read_input_item_model.cpp",
        "source/source_io/module_parameter/read_input_item_postprocess.cpp",
        "source/source_io/module_parameter/read_input_item_sdft.cpp",
        "source/source_io/module_parameter/read_input_item_ofdft.cpp",
        "source/source_io/module_parameter/read_input_item_tddft.cpp",
        "source/source_io/module_parameter/read_input_item_deepks.cpp",
        "source/source_io/module_parameter/read_input_item_md.cpp",
        "source/source_io/module_parameter/read_input_item_exx_dftu.cpp",
    ]

    # read_input_item_*.cpp files (for extracting actual defaults)
    READ_INPUT_CPP_FILES = [
        "source/source_io/module_parameter/read_input_item_elec_stru.cpp",
        "source/source_io/module_parameter/read_input_item_relax.cpp",
        "source/source_io/module_parameter/read_input_item_system.cpp",
        "source/source_io/module_parameter/read_input_item_other.cpp",
        "source/source_io/module_parameter/read_input_item_output.cpp",
        "source/source_io/module_parameter/read_input_item_model.cpp",
        "source/source_io/module_parameter/read_input_item_postprocess.cpp",
        "source/source_io/module_parameter/read_input_item_sdft.cpp",
        "source/source_io/module_parameter/read_input_item_ofdft.cpp",
        "source/source_io/module_parameter/read_input_item_tddft.cpp",
        "source/source_io/module_parameter/read_input_item_deepks.cpp",
        "source/source_io/module_parameter/read_input_item_md.cpp",
        "source/source_io/module_parameter/read_input_item_exx_dftu.cpp",
    ]

    def extract_all(self, raw_root: Path) -> Dict[str, CodeParameter]:
        """从源码提取所有参数定义

        Args:
            raw_root: Raw 根目录（包含 abacus-source/）

        Returns:
            参数名 → CodeParameter 映射
        """
        params = {}

        for rel_path in self.PARAM_FILES:
            full_path = raw_root / rel_path
            if full_path.exists():
                file_params = self._extract_from_file(full_path)
                for name, param in file_params.items():
                    if name not in params:
                        params[name] = param

        return params

    def extract_defaults(self, raw_root: Path) -> Dict[str, CodeDefaultInfo]:
        """提取所有参数的完整默认值信息

        结合 input_parameter.h 中的初始值和 read_input_item_*.cpp 中的实际默认值。

        Args:
            raw_root: Raw 根目录

        Returns:
            参数名 → CodeDefaultInfo 映射
        """
        # Step 1: Extract initial values from input_parameter.h
        header_path = raw_root / "source/source_io/module_parameter/input_parameter.h"
        initial_values = {}
        if header_path.exists():
            initial_values = self._extract_from_file(header_path)

        # Step 2: Extract actual default assignments and conditions from cpp files
        cpp_conditions: Dict[str, List[DefaultValueCondition]] = {}
        for rel_path in self.READ_INPUT_CPP_FILES:
            full_path = raw_root / rel_path
            if full_path.exists():
                file_conditions = self._extract_cpp_conditions(full_path)
                for name, conditions in file_conditions.items():
                    cpp_conditions.setdefault(name, []).extend(conditions)

        # Step 3: Merge into CodeDefaultInfo
        result: Dict[str, CodeDefaultInfo] = {}

        for name, param in initial_values.items():
            conditions = cpp_conditions.get(name, [])
            actual = self._compute_actual_default(param.default_value, conditions)

            result[name] = CodeDefaultInfo(
                name=name,
                initial=param.default_value,
                actual=actual,
                conditions=conditions,
                source_file=param.source_file,
                line_number=param.line_number,
                param_type=param.param_type,
            )

        return result

    def _extract_from_file(self, file_path: Path) -> Dict[str, CodeParameter]:
        """从单个文件提取参数"""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        params = {}

        # 匹配 input_parameter.h 中的参数定义
        # 模式: param_name = value;
        for match in re.finditer(r"(\w+)\s*=\s*([^;]{1,100});", content):
            param_name = match.group(1)
            value = match.group(2).strip()

            # 跳过明显的非参数（如注释中的内容）
            if param_name in ("if", "for", "while", "switch", "return", "default"):
                continue

            line_num = content[: match.start()].count("\n") + 1

            # 推断参数类型
            param_type = self._infer_type(value)

            params[param_name] = CodeParameter(
                name=param_name,
                default_value=value,
                source_file=str(file_path.name),
                line_number=line_num,
                param_type=param_type,
            )

        return params

    def _extract_cpp_conditions(
        self, file_path: Path
    ) -> Dict[str, List[DefaultValueCondition]]:
        """从 .cpp 文件中提取条件默认值赋值

        查找模式:
        - para.input.PARAM = VALUE;
        - input.PARAM = VALUE;
        - 在 if/else 块中的条件赋值
        """
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        lines = content.split("\n")
        conditions: Dict[str, List[DefaultValueCondition]] = {}

        for line_idx, line in enumerate(lines):
            line_stripped = line.strip()

            # Skip comments and empty lines
            if line_stripped.startswith("//") or not line_stripped:
                continue

            # Pattern 1: Direct assignment
            # para.input.ecutwfc = 100; or input.ecutwfc = 100;
            match = re.search(
                r"(?:para\.input|input)\.(\w+)\s*=\s*([^;]+?);", line_stripped
            )
            if match:
                param_name = match.group(1)
                value = match.group(2).strip()

                # Skip AUTO_SET macro calls (they're logging, not the actual assignment)
                if "AUTO_SET" in line_stripped:
                    continue

                # Skip read_sync_*, sync_* function calls
                if "read_sync" in line_stripped or "sync_" in line_stripped:
                    continue

                # Skip assignments that are part of comparisons (e.g., if (para.input.x == 0))
                if "if " in line_stripped or line_stripped.startswith("else"):
                    continue

                line_num = line_idx + 1

                # Check if this assignment is inside an if/else block
                condition_text = self._find_surrounding_condition_from_lines(
                    lines, line_idx
                )

                cond = DefaultValueCondition(
                    condition=condition_text,
                    value=value,
                    source_file=str(file_path.name),
                    line_number=line_num,
                )
                conditions.setdefault(param_name, []).append(cond)

            # Pattern 2: AUTO_SET with the actual value
            # ModuleBase::GlobalFunc::AUTO_SET("param_name", "value");
            match = re.search(
                r'AUTO_SET\s*\(\s*"(\w+)"\s*,\s*"([^"]*)"\s*\)', line_stripped
            )
            if match:
                param_name = match.group(1)
                value = match.group(2).strip()

                line_num = line_idx + 1
                condition_text = self._find_surrounding_condition_from_lines(
                    lines, line_idx
                )

                cond = DefaultValueCondition(
                    condition=condition_text,
                    value=value,
                    source_file=str(file_path.name),
                    line_number=line_num,
                )
                conditions.setdefault(param_name, []).append(cond)

        return conditions

    def _find_surrounding_condition_from_lines(self, lines: list, line_idx: int) -> str:
        """从给定行号向上搜索周围的 if/else 条件"""
        # Search backwards for if/else if
        for i in range(line_idx - 1, max(0, line_idx - 20), -1):
            line = lines[i].strip()
            # Match if condition
            if_match = re.search(r"if\s*\((.+?)\)", line)
            if if_match:
                cond = if_match.group(1).strip()
                # Clean up the condition for readability
                cond = cond.replace("para.input.", "").replace("input.", "")
                return f"if ({cond})"
            elif line.startswith("else") or line.startswith("} else"):
                return "else"

        return ""

    def _compute_actual_default(
        self, initial: str, conditions: List[DefaultValueCondition]
    ) -> str:
        """根据初始值和条件计算实际默认值

        如果没有条件覆盖，返回 initial。
        如果有条件，返回条件性描述。
        """
        if not conditions:
            return initial

        # Filter out AUTO_SET conditions (they're just logging)
        meaningful_conditions = []
        for cond in conditions:
            if "AUTO_SET" in cond.condition:
                continue
            meaningful_conditions.append(cond)

        if not meaningful_conditions:
            return initial

        # Check if conditions represent a conditional default
        has_unconditional = any(c.condition == "" for c in meaningful_conditions)
        has_conditional = any(c.condition != "" for c in meaningful_conditions)

        if has_conditional:
            # Build conditional description
            parts = []
            for cond in meaningful_conditions:
                if cond.condition:
                    cond_desc = (
                        cond.condition.replace("if ", "")
                        .replace("(", "")
                        .replace(")", "")
                        .strip()
                    )
                    # Clean up value: extract just the number if it's a simple assignment
                    clean_value = self._clean_value(cond.value)
                    parts.append(f"{clean_value} ({cond_desc})")
                else:
                    parts.append(self._clean_value(cond.value))
            return " / ".join(parts)
        elif has_unconditional:
            # All unconditional - use the last one (latest override)
            return self._clean_value(meaningful_conditions[-1].value)

        return initial

    def _clean_value(self, value: str) -> str:
        """清理赋值表达式，提取实际值"""
        # If it's a simple number, return it
        stripped = value.strip()
        try:
            float(stripped)
            return stripped
        except ValueError:
            pass

        # If it's a reference like para.input.ecutrho / 4.0, clean it
        # Remove para.input. and input. prefixes
        cleaned = stripped.replace("para.input.", "").replace("input.", "")

        # If it's still a complex expression, keep it but cleaner
        return cleaned

    def _infer_type(self, value: str) -> str:
        """从值推断参数类型"""
        if value in ("true", "false"):
            return "bool"
        if value.startswith('"') and value.endswith('"'):
            return "string"
        if value.startswith("{"):
            return "vector"
        try:
            float(value)
            return "double"
        except ValueError:
            pass
        try:
            int(value)
            return "int"
        except ValueError:
            pass
        return "unknown"
