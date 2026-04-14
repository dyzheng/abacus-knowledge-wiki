"""代码真相提取器

从 ABACUS 源码（input_parameter.h 等）提取参数默认值定义。
这是方案C的真相源。
"""

from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass
import re


@dataclass
class CodeParameter:
    """从源码提取的参数定义"""
    name: str
    default_value: str
    source_file: str
    line_number: int
    param_type: str = "unknown"  # int, double, bool, string, vector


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

    def _extract_from_file(self, file_path: Path) -> Dict[str, CodeParameter]:
        """从单个文件提取参数"""
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        params = {}

        # 匹配 input_parameter.h 中的参数定义
        # 模式: param_name = value;
        for match in re.finditer(r'(\w+)\s*=\s*([^;]{1,100});', content):
            param_name = match.group(1)
            value = match.group(2).strip()

            # 跳过明显的非参数（如注释中的内容）
            if param_name in ("if", "for", "while", "switch", "return", "default"):
                continue

            line_num = content[:match.start()].count('\n') + 1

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

    def _infer_type(self, value: str) -> str:
        """从值推断参数类型"""
        if value in ("true", "false"):
            return "bool"
        if value.startswith('"') and value.endswith('"'):
            return "string"
        if value.startswith('{'):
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
