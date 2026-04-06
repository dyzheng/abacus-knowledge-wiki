#!/usr/bin/env python3
"""
ABACUS Knowledge Wiki Client

用于与 abacus-knowledge-wiki 交互的客户端库
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class WikiPage:
    """Wiki 页面数据类"""
    path: Path
    title: str
    content: str
    metadata: Dict[str, Any]
    
    def get_param(self, param_name: str) -> Optional[Any]:
        """从页面中提取参数值"""
        # 简单的参数提取逻辑
        import re
        pattern = rf"\*\*{param_name}\*\*\s*\|\s*([^\|]+)"
        match = re.search(pattern, self.content)
        if match:
            return match.group(1).strip()
        return None


class KnowledgeWiki:
    """
    ABACUS Knowledge Wiki 客户端
    
    用于查询和更新知识库
    """
    
    def __init__(self, wiki_path: str):
        """
        初始化客户端
        
        Args:
            wiki_path: abacus-knowledge-wiki 的路径
        """
        self.wiki_path = Path(wiki_path)
        self.index_path = self.wiki_path / "wiki" / "index.md"
        self.log_path = self.wiki_path / "wiki" / "log.md"
        
        if not self.wiki_path.exists():
            raise ValueError(f"Wiki path does not exist: {wiki_path}")
    
    def query(self, page_path: str) -> Optional[WikiPage]:
        """
        查询 wiki 页面
        
        Args:
            page_path: 页面路径（相对于 wiki/ 目录）
                      例如: "entities/elements/Fe"
        
        Returns:
            WikiPage 对象，如果不存在则返回 None
        """
        full_path = self.wiki_path / "wiki" / f"{page_path}.md"
        
        if not full_path.exists():
            return None
        
        content = full_path.read_text(encoding="utf-8")
        
        # 提取标题
        import re
        title_match = re.search(r"^# (.+)$", content, re.MULTILINE)
        title = title_match.group(1) if title_match else full_path.stem
        
        # 提取元数据
        metadata = {}
        created_match = re.search(r"\*Created: ([\d-]+)\*", content)
        if created_match:
            metadata["created"] = created_match.group(1)
        
        sources_match = re.search(r"\*Sources: (\d+)\*", content)
        if sources_match:
            metadata["sources"] = int(sources_match.group(1))
        
        return WikiPage(
            path=full_path,
            title=title,
            content=content,
            metadata=metadata
        )
    
    def get_element_params(self, element: str) -> Dict[str, Any]:
        """
        获取元素的参数推荐
        
        Args:
            element: 元素符号（如 Fe, Si, Cu）
        
        Returns:
            参数推荐字典
        """
        page = self.query(f"entities/elements/{element}")
        
        if not page:
            return {}
        
        params = {}
        
        # 提取 SCF 参数
        scf_params = ["ecutwfc", "kpoints", "scf-niter", "mixing-beta"]
        for param in scf_params:
            value = page.get_param(param)
            if value:
                params[param] = value
        
        return params
    
    def get_failure_diagnosis(self, failure_mode: str) -> Dict[str, Any]:
        """
        获取失败模式的诊断建议
        
        Args:
            failure_mode: 失败模式名称（如 scf-not-converged）
        
        Returns:
            诊断建议字典
        """
        page = self.query(f"failures/{failure_mode}")
        
        if not page:
            return {}
        
        diagnosis = {
            "symptoms": [],
            "causes": [],
            "solutions": []
        }
        
        # 简单的内容提取
        import re
        
        # 提取可能原因
        cause_pattern = r"\|\s*\*\*([^*]+)\*\*\s*\|\s*(高|中|低)\s*\|\s*([^|]+)\|"
        causes = re.findall(cause_pattern, page.content)
        for cause, prob, method in causes:
            diagnosis["causes"].append({
                "cause": cause.strip(),
                "probability": prob,
                "diagnosis_method": method.strip()
            })
        
        return diagnosis
    
    def get_best_practice(self, calc_type: str, material_type: str = None) -> Dict[str, Any]:
        """
        获取最佳实践
        
        Args:
            calc_type: 计算类型（如 relax, scf, band）
            material_type: 材料类型（可选）
        
        Returns:
            最佳实践字典
        """
        # 先尝试材料-计算类型组合
        if material_type:
            page = self.query(f"synthesis/{material_type}-{calc_type}")
            if page:
                return self._extract_best_practice(page)
        
        # 再尝试通用计算类型
        page = self.query(f"entities/calculation-types/{calc_type}")
        if page:
            return self._extract_best_practice(page)
        
        return {}
    
    def _extract_best_practice(self, page: WikiPage) -> Dict[str, Any]:
        """从页面提取最佳实践"""
        practice = {
            "params": {},
            "tips": []
        }
        
        # 提取参数
        params = ["ecutwfc", "kpoints", "scf-niter", "mixing-beta"]
        for param in params:
            value = page.get_param(param)
            if value:
                practice["params"][param] = value
        
        return practice
    
    def list_elements(self) -> List[str]:
        """列出所有元素"""
        elements_path = self.wiki_path / "wiki" / "entities" / "elements"
        
        if not elements_path.exists():
            return []
        
        elements = []
        for file in elements_path.glob("*.md"):
            elements.append(file.stem)
        
        return sorted(elements)
    
    def list_parameters(self) -> List[str]:
        """列出所有参数"""
        params_path = self.wiki_path / "wiki" / "concepts" / "parameters"
        
        if not params_path.exists():
            return []
        
        params = []
        for file in params_path.glob("*.md"):
            params.append(file.stem)
        
        return sorted(params)
    
    def list_failures(self) -> List[str]:
        """列出所有失败模式"""
        failures_path = self.wiki_path / "wiki" / "failures"
        
        if not failures_path.exists():
            return []
        
        failures = []
        for file in failures_path.glob("*.md"):
            failures.append(file.stem)
        
        return sorted(failures)


# 简单的命令行接口
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python knowledge_wiki.py <wiki_path> <command> [args]")
        print("Commands:")
        print("  query <page_path>     Query a wiki page")
        print("  element <symbol>      Get element parameters")
        print("  failure <mode>        Get failure diagnosis")
        print("  list elements         List all elements")
        print("  list parameters       List all parameters")
        print("  list failures         List all failure modes")
        sys.exit(1)
    
    wiki_path = sys.argv[1]
    command = sys.argv[2]
    
    wiki = KnowledgeWiki(wiki_path)
    
    if command == "query":
        if len(sys.argv) < 4:
            print("Usage: query <page_path>")
            sys.exit(1)
        page = wiki.query(sys.argv[3])
        if page:
            print(f"# {page.title}")
            print(page.content)
        else:
            print(f"Page not found: {sys.argv[3]}")
    
    elif command == "element":
        if len(sys.argv) < 4:
            print("Usage: element <symbol>")
            sys.exit(1)
        params = wiki.get_element_params(sys.argv[3])
        print(json.dumps(params, indent=2))
    
    elif command == "failure":
        if len(sys.argv) < 4:
            print("Usage: failure <mode>")
            sys.exit(1)
        diagnosis = wiki.get_failure_diagnosis(sys.argv[3])
        print(json.dumps(diagnosis, indent=2))
    
    elif command == "list":
        if len(sys.argv) < 4:
            print("Usage: list <elements|parameters|failures>")
            sys.exit(1)
        
        what = sys.argv[3]
        if what == "elements":
            items = wiki.list_elements()
        elif what == "parameters":
            items = wiki.list_parameters()
        elif what == "failures":
            items = wiki.list_failures()
        else:
            print(f"Unknown list type: {what}")
            sys.exit(1)
        
        for item in items:
            print(f"  - {item}")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)