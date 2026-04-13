"""Wiki 文件索引管理

用于 L1 结构测试的链接解析，通过索引表验证链接有效性。
"""

import json
from pathlib import Path
from typing import Optional


class WikiIndex:
    """Wiki 文件索引

    索引结构: {代号: 路径}
    - 短代号: 文件名（如 "ecutwfc"）
    - 全路径代号: 相对路径（如 "concepts/parameters/ecutwfc"）
    - 目录代号: 目录路径（如 "concepts/parameters/"）
    """

    def __init__(self, wiki_root: Path):
        self.wiki_root = wiki_root
        self.index_path = wiki_root / ".file_index.json"
        self._index: dict[str, str] = {}

        if self.index_path.exists():
            self._load()
        else:
            self._build()
            self._save()

    def _load(self):
        """加载索引文件"""
        self._index = json.loads(self.index_path.read_text())

    def _build(self):
        """构建索引"""
        self._index = {}

        ALIASES = {
            "module_parameter": "abacus-module-parameter",
            "module_io": "abacus-module-io",
            "module_base": "abacus-module-base",
            "module_basis": "abacus-module-basis",
            "module_cell": "abacus-module-cell",
            "module_elecstate": "abacus-module-elecstate",
            "module_esolver": "abacus-module-esolver",
            "module_hsolver": "abacus-module-hsolver",
            "module_hamilt_general": "abacus-module-hamilt-general",
            "module_hamilt_pw": "abacus-module-hamilt-pw",
            "module_hamilt_lcao": "abacus-module-hamilt-lcao",
            "module_relax": "abacus-module-relax",
            "module_md": "abacus-module-md",
            "module_lr": "abacus-module-lr",
            "module_psi": "abacus-module-psi",
            "module_ri": "abacus-module-ri",
            "module_hcontainer": "abacus-module-hcontainer-deep",
            "module_nao": "abacus-module-nao-deep",
            "abacus-module-hcontainer": "abacus-module-hcontainer-deep",
            "smearing_method": "smearing",
            "smearing_sigma": "smearing",
            "mixing_type": "mixing_beta",
            "scf_thr": "scf_nmax",
            "lcao_ecut": "lcao-params",
            "lcao_dk": "lcao-params",
            "lcao_dr": "lcao-params",
            "lcao_rmax": "lcao-params",
            "search_radius": "lcao-params",
            "search_pbc": "lcao-params",
            "nb2d": "lcao-params",
            "lmaxmax": "lcao-params",
            "schema/AGENTS": "schema/index",
            "abacus-md-scf-energy-iteration-diff": "scf-md-energy-difference",
            "abacus-md-scf-contradiction-analysis": "scf-md-energy-difference",
            "abacus-first-step-Exc-diff": "scf-md-energy-difference",
            "abacus-physical-contradiction-analysis": "scf-md-energy-difference",
            "abacus-symmetry-root-cause": "scf-md-energy-difference",
            "abacus-scf-md-energy-difference-complete-analysis": "scf-md-energy-difference",
            "abacus-scf-md-energy-difference-correct-analysis": "scf-md-energy-difference",
        }

        for md_file in self.wiki_root.rglob("*.md"):
            if md_file.stem == "log":
                continue

            rel_path = str(md_file.relative_to(self.wiki_root))

            full_id = rel_path[:-3] if rel_path.endswith(".md") else rel_path
            self._index[full_id] = rel_path

            if md_file.stem != "index":
                short_id = md_file.stem
                if short_id not in self._index:
                    self._index[short_id] = rel_path

            parent = md_file.parent.relative_to(self.wiki_root)
            if str(parent) != ".":
                dir_id = str(parent) + "/"
                index_file = md_file.parent / "index.md"
                if index_file.exists():
                    self._index[dir_id] = str(index_file.relative_to(self.wiki_root))
                elif dir_id not in self._index:
                    self._index[dir_id] = dir_id

        for subdir in self.wiki_root.iterdir():
            if subdir.is_dir() and not subdir.name.startswith("."):
                dir_id = subdir.name + "/"
                index_file = subdir / "index.md"
                if index_file.exists():
                    self._index[dir_id] = str(index_file.relative_to(self.wiki_root))
                else:
                    self._index[dir_id] = dir_id

        for alias, target in ALIASES.items():
            if target in self._index and alias not in self._index:
                self._index[alias] = self._index[target]

    def _save(self):
        """保存索引文件"""
        self.index_path.write_text(
            json.dumps(self._index, indent=2, ensure_ascii=False)
        )

    def resolve(self, link_id: str) -> Optional[str]:
        """解析链接代号到路径"""
        return self._index.get(link_id)

    def exists(self, link_id: str) -> bool:
        """检查链接代号是否存在"""
        path = self.resolve(link_id)
        if path is None:
            return False

        if path.endswith("/"):
            return (self.wiki_root / path).is_dir()

        return (self.wiki_root / path).is_file()

    def get_all_ids(self) -> list[str]:
        """获取所有代号"""
        return list(self._index.keys())

    def rebuild(self):
        """重建索引"""
        self._build()
        self._save()


def build_wiki_index(wiki_root: Path) -> WikiIndex:
    """构建 Wiki 索引"""
    return WikiIndex(wiki_root)
