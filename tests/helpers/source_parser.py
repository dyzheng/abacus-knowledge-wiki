"""Regex-based C++ parameter extraction from ABACUS source."""

import re
from pathlib import Path
from dataclasses import dataclass
from typing import List, Set, Dict
import json


@dataclass
class ParameterDef:
    """Parameter definition from source."""
    name: str
    type: str
    default_value: str
    source_file: str
    line_number: int


class SourceParser:
    """Parse ABACUS C++ source for parameter definitions."""

    PARAM_PATTERNS = [
        re.compile(r'Input::create_parameter\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_INT\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_DOUBLE\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_STRING\s*\(\s*"(\w+)"'),
        re.compile(r'PARAM_BOOL\s*\(\s*"(\w+)"'),
    ]
    
    VALUE_PATTERN = re.compile(r'(\w+)\s*=\s*([^,;]+)')
    DEFAULT_PATTERN = re.compile(r'default\s*[=:]\s*([^,;]+)')

    def extract_parameters(self, source_path: Path) -> List[ParameterDef]:
        """Extract parameter definitions from source file."""
        params = []
        
        if not source_path.exists():
            return params
        
        content = source_path.read_text(encoding="utf-8", errors="ignore")
        lines = content.split("\n")
        
        for i, line in enumerate(lines, 1):
            for pattern in self.PARAM_PATTERNS:
                for match in pattern.finditer(line):
                    name = match.group(1)
                    params.append(ParameterDef(
                        name=name,
                        type="unknown",
                        default_value="",
                        source_file=str(source_path),
                        line_number=i
                    ))
        
        return params

    def extract_all_parameters(self, source_dir: Path) -> Dict[str, ParameterDef]:
        """Extract all parameters from source directory."""
        params = {}
        
        for cpp_file in source_dir.rglob("*.cpp"):
            for param in self.extract_parameters(cpp_file):
                if param.name not in params:
                    params[param.name] = param
        
        for h_file in source_dir.rglob("*.h"):
            for param in self.extract_parameters(h_file):
                if param.name not in params:
                    params[param.name] = param
        
        return params

    def get_known_parameters(self, wiki_path: Path) -> Set[str]:
        """Get parameters documented in wiki."""
        known = set()
        
        params_dir = wiki_path / "concepts" / "parameters"
        if params_dir.exists():
            for md_file in params_dir.rglob("*.md"):
                name = md_file.stem
                known.add(name)
        
        return known

    def compare_parameters(self, source_params: Dict[str, ParameterDef], 
                          wiki_params: Set[str]) -> dict:
        """Compare source parameters with wiki documentation."""
        missing_in_wiki = set(source_params.keys()) - wiki_params
        extra_in_wiki = wiki_params - set(source_params.keys())
        
        return {
            "missing_in_wiki": sorted(missing_in_wiki),
            "extra_in_wiki": sorted(extra_in_wiki),
            "total_source": len(source_params),
            "total_wiki": len(wiki_params),
        }