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
            # 目录映射（旧路径 -> 新路径）
            "concepts/parameters/": "extracted/parameters/",
            "concepts/convergence/": "concepts/convergence/",
            "concepts/physical-quantities/": "unclassified/",
            "synthesis/": "guides/",
            "failures/": "cases/failures/",
            "debugging/": "guides/troubleshooting/",
            "validation/": "guides/dev/validation/",
            "development/": "guides/dev/",
            "sources/": "extracted/",
            "data/": "meta/data/",
            "dfpt/": "inferred/dfpt/",
            "parameters/": "extracted/parameters/",
            # 模块别名
            "module_parameter": "inferred/unverified/abacus-module-parameter",
            "module_io": "inferred/unverified/abacus-module-io",
            "module_base": "extracted/modules/abacus-module-base",
            "module_basis": "extracted/modules/abacus-module-basis",
            "module_cell": "extracted/modules/abacus-module-cell",
            "module_elecstate": "extracted/modules/abacus-module-elecstate",
            "module_esolver": "extracted/modules/abacus-module-esolver",
            "module_hsolver": "inferred/unverified/abacus-module-hsolver",
            "module_hamilt_general": "extracted/modules/abacus-module-hamilt-general",
            "module_hamilt_pw": "extracted/modules/abacus-module-hamilt-pw",
            "module_hamilt_lcao": "extracted/modules/abacus-module-hamilt-lcao",
            "abacus-module-base": "extracted/modules/abacus-module-base",
            "abacus-module-cell": "extracted/modules/abacus-module-cell",
            "abacus-module-elecstate": "extracted/modules/abacus-module-elecstate",
            "abacus-module-esolver": "extracted/modules/abacus-module-esolver",
            "abacus-module-hamilt-general": "extracted/modules/abacus-module-hamilt-general",
            "abacus-module-hamilt-lcao": "extracted/modules/abacus-module-hamilt-lcao",
            "abacus-module-basis": "extracted/modules/abacus-module-basis",
            # 参数别名
            "ecutwfc": "extracted/parameters/ecutwfc",
            "scf_nmax": "extracted/parameters/scf_nmax",
            "mixing_beta": "extracted/parameters/mixing_beta",
            "nspin": "extracted/parameters/nspin",
            "kpoints": "extracted/parameters/kpoints",
            "force_thr": "extracted/parameters/force_thr",
            "relax_method": "extracted/parameters/relax_method",
            "relax_nmax": "extracted/parameters/relax_nmax",
            "smearing_method": "inferred/parameters/smearing",
            "smearing_sigma": "inferred/parameters/smearing",
            "smearing": "inferred/parameters/smearing",
            "lcao-params": "inferred/parameters/lcao-params",
            "lcao_ecut": "inferred/parameters/lcao-params",
            "lcao_dr": "inferred/parameters/lcao-params",
            # 失败案例别名
            "scf-not-converged": "cases/failures/scf-not-converged",
            "force-not-converged": "cases/failures/force-not-converged",
            # log.md 中的别名
            "abacus-md-scf-energy-iteration-diff": "cases/scf-md-energy-difference",
            "abacus-md-scf-contradiction-analysis": "cases/scf-md-energy-difference",
            "abacus-first-step-Exc-diff": "cases/scf-md-energy-difference",
            "abacus-physical-contradiction-analysis": "cases/scf-md-energy-difference",
            "abacus-symmetry-root-cause": "cases/scf-md-energy-difference",
            "abacus-scf-md-energy-difference-complete-analysis": "cases/scf-md-energy-difference",
            "abacus-scf-md-energy-difference-correct-analysis": "cases/scf-md-energy-difference",
            "abacus-module-hcontainer": "inferred/unverified/abacus-module-hcontainer-deep",
            "module_hsolver": "inferred/unverified/abacus-module-hsolver",
            # schema 别名
            "schema/AGENTS": "meta/schema/index",
            "scf_thr": "extracted/parameters/scf_nmax",
            "mixing_type": "extracted/parameters/mixing_beta",
            # 开发指南别名
            "development/documentation-standards": "guides/dev/documentation-standards",
            "development/integration-testing-guide": "guides/dev/integration-testing-guide",
            "development/algorithm-design-patterns": "guides/dev/algorithm-design-patterns",
            "development/coding-standards": "guides/dev/coding-standards",
            "development/unit-testing-guide": "guides/dev/unit-testing-guide",
            "development/performance-testing-framework": "guides/dev/performance-testing-framework",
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
