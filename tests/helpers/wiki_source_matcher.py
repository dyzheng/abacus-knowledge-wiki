"""Wiki→源码映射器

将 Wiki 页面映射到相关 ABACUS 源码文件/目录。
优先级：直接引用 > 参数名映射 > 模块名映射 > 关键词匹配
"""

from pathlib import Path
from typing import List, Dict, Optional
import re


class WikiSourceMatcher:
    """Wiki 页面到 ABACUS 源码的映射器"""

    MAX_MODULE_FILES = 10
    MAX_KEYWORD_FILES = 5
    MAX_KEYWORD_FILES_TOTAL = 20

    # 参数名 → 源码文件路径（相对 source/ 目录）
    # 源码路径使用实际目录结构（source_io/module_parameter/ 等）
    PARAM_TO_SOURCE: Dict[str, str] = {
        "ecutwfc": "source_io/module_parameter/input_parameter.h",
        "ecutrho": "source_io/module_parameter/input_parameter.h",
        "scf_nmax": "source_io/module_parameter/read_input_item_elec_stru.cpp",
        "scf_thr": "source_io/module_parameter/input_parameter.h",
        "basis_type": "source_io/module_parameter/input_parameter.h",
        "ks_solver": "source_io/module_parameter/input_parameter.h",
        "symmetry": "source_io/module_parameter/read_input_item_system.cpp",
        "nspin": "source_io/module_parameter/read_input_item_elec_stru.cpp",
        "mixing_beta": "source_io/module_parameter/read_input_item_elec_stru.cpp",
        "mixing_type": "source_io/module_parameter/read_input_item_elec_stru.cpp",
        "mixing_gg0": "source_io/module_parameter/read_input_item_elec_stru.cpp",
        "smearing_method": "source_io/module_parameter/input_parameter.h",
        "smearing_sigma": "source_io/module_parameter/input_parameter.h",
        "relax_method": "source_io/module_parameter/input_parameter.h",
        "relax_nmax": "source_io/module_parameter/read_input_item_relax.cpp",
        "force_thr": "source_io/module_parameter/read_input_item_relax.cpp",
        "stress_thr": "source_io/module_parameter/read_input_item_relax.cpp",
        "kspacing": "source_io/module_parameter/input_parameter.h",
        "gamma_only": "source_io/module_parameter/input_parameter.h",
        "calculation": "source_io/module_parameter/input_parameter.h",
    }

    # 模块名 → 源码目录（相对 source/ 目录，使用实际存在的路径）
    MODULE_TO_SOURCE: Dict[str, str] = {
        "base": "module_base",
        "cell": "module_cell",
        "elecstate": "source_estate",
        "esolver": "module_esolver",
        "hamilt": "source_hamilt",
        "hamilt-general": "source_hamilt",
        "hamilt-lcao": "source_hamilt",
        "hamilt-pw": "source_pw",
        "hsolver": "module_hsolver",
        "io": "module_io",
        "parameter": "source_io/module_parameter",
        "psi": "source_psi",
        "basis": "source_basis",
        "relax": "source_relax",
        "md": "source_md",
    }

    # 关键词 → 相关模块列表（使用实际存在的源码目录）
    KEYWORD_TO_MODULES: Dict[str, List[str]] = {
        "dfpt": ["module_cell", "source_estate", "module_base"],
        "phonon": ["module_cell", "source_estate"],
        "berry": ["source_estate"],
        "stress": ["source_hamilt", "module_cell"],
        "force": ["source_hamilt", "module_cell"],
        "energy": ["source_hamilt", "module_esolver"],
        "scf": ["module_esolver", "source_estate"],
        "md": ["source_md", "module_cell"],
        "relax": ["source_relax", "module_cell"],
        "hybrid": ["source_hamilt"],
        "exx": ["source_hamilt"],
        "tddft": ["module_esolver"],
        "deeph": ["module_esolver"],
        "deepks": ["module_esolver"],
        "pseudopotential": ["module_base", "module_cell"],
        "orbital": ["source_basis"],
        "kpoints": ["source_io/module_parameter", "module_cell"],
        "kspacing": ["source_io/module_parameter", "module_cell"],
        "smearing": ["source_io/module_parameter", "source_esolver"],
        "lcao": ["source_basis/module_ao", "source_lcao"],
        "relax_cg": ["source_relax"],
        "ast": ["source_io", "source_esolver"],
        "polymorphism": ["module_base", "source_io/module_parameter"],
    }

    def __init__(self):
        self._source_base: Optional[Path] = None

    def match_wiki_to_source(self, wiki_page: Path, raw_root: Path) -> List[Path]:
        # raw_root 已经是 abacus-source 目录
        source_base = raw_root / "source"
        self._source_base = source_base

        page_name = wiki_page.stem
        full_path_str = str(wiki_page)

        # 1. 参数文档 → 源码文件
        if "extracted/parameters" in full_path_str:
            param_name = page_name
            if param_name in self.PARAM_TO_SOURCE:
                rel_path = self.PARAM_TO_SOURCE[param_name]
                src_path = self._resolve_path(source_base, rel_path)
                return [src_path] if src_path else []

        # 2. 模块文档 → 源码目录
        if "extracted/modules" in full_path_str:
            module_name = page_name.replace("abacus-module-", "")
            if module_name in self.MODULE_TO_SOURCE:
                rel_path = self.MODULE_TO_SOURCE[module_name]
                src_dir = self._resolve_path(source_base, rel_path)
                if src_dir and src_dir.is_dir():
                    return (
                        list(src_dir.rglob("*.cpp"))[: self.MAX_MODULE_FILES]
                        + list(src_dir.rglob("*.h"))[: self.MAX_MODULE_FILES]
                    )
                return []

        # 3. source-refs → 直接引用
        if "extracted/source-refs" in full_path_str:
            refs = self._extract_source_refs(wiki_page, source_base)
            if refs:
                return refs

        # 4. 关键词匹配 (longest keywords first to avoid false positives from short ones like "md")
        for keyword, modules in sorted(self.KEYWORD_TO_MODULES.items(), key=lambda x: -len(x[0])):
            # 关键词必须匹配路径目录名或页面名，不能匹配文件扩展名
            # 将路径按目录分隔，排除最后的文件名扩展名
            path_dirs = wiki_page.parent.parts  # 目录路径
            page_stem = wiki_page.stem  # 不带扩展名的文件名
            is_match = (
                keyword in page_stem.lower()
                or any(keyword in d.lower() for d in path_dirs)
            )
            if is_match:
                source_paths = []
                for mod in modules:
                    mod_dir = self._resolve_path(source_base, mod)
                    if mod_dir and mod_dir.is_dir():
                        source_paths.extend(
                            list(mod_dir.rglob("*.cpp"))[: self.MAX_KEYWORD_FILES]
                        )
                        source_paths.extend(
                            list(mod_dir.rglob("*.h"))[: self.MAX_KEYWORD_FILES]
                        )
                return source_paths[: self.MAX_KEYWORD_FILES_TOTAL]

        return []

    def _resolve_path(self, source_base: Path, rel_path: str) -> Optional[Path]:
        """解析相对路径，自动尝试 module_xxx / source_xxx 前缀"""
        # 直接尝试
        direct = source_base / rel_path
        if direct.exists():
            return direct

        # 尝试替换前缀
        parts = rel_path.split("/", 1)
        if len(parts) == 2:
            prefix, rest = parts
            # module_xxx → source_xxx
            if prefix.startswith("module_"):
                alt_prefix = prefix.replace("module_", "source_", 1)
                alt = source_base / alt_prefix / rest
                if alt.exists():
                    return alt
            # source_xxx → module_xxx
            elif prefix.startswith("source_"):
                alt_prefix = prefix.replace("source_", "module_", 1)
                alt = source_base / alt_prefix / rest
                if alt.exists():
                    return alt

        return None

    def _extract_source_refs(self, wiki_page: Path, source_base: Path) -> List[Path]:
        try:
            content = wiki_page.read_text(encoding="utf-8", errors="ignore")
        except (OSError, UnicodeDecodeError):
            return []
        refs = []

        file_pattern = re.compile(r"`(module_\w+|source_\w+)/([^`]+\.(?:cpp|h))`")
        for match in file_pattern.finditer(content):
            module = match.group(1)
            filename = match.group(2)
            src_path = self._resolve_path(source_base, f"{module}/{filename}")
            if src_path:
                refs.append(src_path)

        return list(dict.fromkeys(refs))
