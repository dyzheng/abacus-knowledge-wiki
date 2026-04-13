"""Wiki→源码映射器

将 Wiki 页面映射到相关 ABACUS 源码文件/目录。
优先级：直接引用 > 参数名映射 > 模块名映射 > 关键词匹配
"""

from pathlib import Path
from typing import List, Dict
import re


class WikiSourceMatcher:
    """Wiki 页面到 ABACUS 源码的映射器"""

    MAX_MODULE_FILES = 10
    MAX_KEYWORD_FILES = 5
    MAX_KEYWORD_FILES_TOTAL = 20

    PARAM_TO_SOURCE: Dict[str, str] = {
        "ecutwfc": "module_parameter/input_parameter.cpp",
        "ecutrho": "module_parameter/input_parameter.cpp",
        "scf_nmax": "module_parameter/input_parameter.cpp",
        "scf_thr": "module_parameter/input_parameter.cpp",
        "basis_type": "module_parameter/input_parameter.cpp",
        "ks_solver": "module_parameter/input_parameter.cpp",
        "symmetry": "module_io/read_input_item_system.cpp",
        "nspin": "module_io/read_input_item_elec_stru.cpp",
        "mixing_beta": "module_io/read_input_item_elec_stru.cpp",
        "mixing_type": "module_io/read_input_item_elec_stru.cpp",
        "mixing_gg0": "module_io/read_input_item_elec_stru.cpp",
        "smearing_method": "module_parameter/input_parameter.cpp",
        "smearing_sigma": "module_parameter/input_parameter.cpp",
        "relax_method": "module_parameter/input_parameter.cpp",
        "relax_nmax": "module_io/read_input_item_relax.cpp",
        "force_thr": "module_io/read_input_item_relax.cpp",
        "stress_thr": "module_io/read_input_item_relax.cpp",
        "kspacing": "module_parameter/input_parameter.cpp",
        "gamma_only": "module_parameter/input_parameter.cpp",
        "calculation": "module_parameter/input_parameter.cpp",
    }

    MODULE_TO_SOURCE: Dict[str, str] = {
        "base": "module_base/",
        "cell": "module_cell/",
        "elecstate": "module_elecstate/",
        "esolver": "module_esolver/",
        "hamilt": "module_hamilt/",
        "hamilt-general": "module_hamilt_general/",
        "hamilt-lcao": "module_hamilt_lcao/",
        "hamilt-pw": "module_hamilt_pw/",
        "hsolver": "module_hsolver/",
        "io": "module_io/",
        "parameter": "module_parameter/",
        "psi": "module_psi/",
        "basis": "module_basis/",
        "relax": "source_relax/",
        "md": "source_md/",
    }

    KEYWORD_TO_MODULES: Dict[str, List[str]] = {
        "dfpt": ["module_cell", "module_elecstate", "module_base"],
        "phonon": ["module_cell", "module_elecstate"],
        "berry": ["module_elecstate"],
        "stress": ["module_hamilt", "module_cell", "module_hamilt_lcao"],
        "force": ["module_hamilt", "module_hamilt_lcao", "module_hamilt_pw"],
        "energy": ["module_hamilt", "module_esolver"],
        "scf": ["module_esolver", "module_elecstate"],
        "md": ["source_md", "module_cell"],
        "relax": ["source_relax", "module_cell"],
        "hybrid": ["module_hamilt_lcao", "module_hamilt_pw"],
        "exx": ["module_hamilt_general"],
        "tddft": ["module_esolver"],
        "deeph": ["module_esolver"],
        "deepks": ["module_esolver"],
        "pseudopotential": ["module_base", "module_cell"],
        "orbital": ["module_basis"],
    }

    def match_wiki_to_source(self, wiki_page: Path, raw_root: Path) -> List[Path]:
        source_base = raw_root / "abacus-source" / "source"
        page_name = wiki_page.stem
        full_path_str = str(wiki_page)

        if "extracted/parameters" in full_path_str:
            param_name = page_name
            if param_name in self.PARAM_TO_SOURCE:
                src_path = source_base / self.PARAM_TO_SOURCE[param_name]
                return [src_path] if src_path.exists() else []

        if "extracted/modules" in full_path_str:
            module_name = page_name.replace("abacus-module-", "")
            if module_name in self.MODULE_TO_SOURCE:
                src_dir = source_base / self.MODULE_TO_SOURCE[module_name]
                if src_dir.exists():
                    return (
                        list(src_dir.rglob("*.cpp"))[: self.MAX_MODULE_FILES]
                        + list(src_dir.rglob("*.h"))[: self.MAX_MODULE_FILES]
                    )
                return []

        if "extracted/source-refs" in full_path_str:
            refs = self._extract_source_refs(wiki_page, source_base)
            if refs:
                return refs

        for keyword, modules in self.KEYWORD_TO_MODULES.items():
            if keyword in full_path_str.lower() or keyword in page_name.lower():
                source_paths = []
                for mod in modules:
                    mod_dir = source_base / mod
                    if mod_dir.exists():
                        source_paths.extend(
                            list(mod_dir.rglob("*.cpp"))[: self.MAX_KEYWORD_FILES]
                        )
                        source_paths.extend(
                            list(mod_dir.rglob("*.h"))[: self.MAX_KEYWORD_FILES]
                        )
                return source_paths[: self.MAX_KEYWORD_FILES_TOTAL]

        return []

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
            src_path = source_base / module / filename
            if src_path.exists():
                refs.append(src_path)

        return list(dict.fromkeys(refs))
