"""知识点耦合关系校验。

校验：
- 参数-模块依赖一致性
- 页面间引用关系完整性
- 知识图谱连通性
"""

import json
import re
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Set, List, Tuple


@dataclass
class CouplingIssue:
    """耦合问题"""
    type: str
    source: str
    target: str
    message: str
    severity: str


class CouplingChecker:
    """知识点耦合关系检查器"""
    
    def __init__(self, wiki_root: Path, graphify_out: Path):
        self.wiki_root = wiki_root
        self.graphify_out = graphify_out
        self.issues: List[CouplingIssue] = []
    
    def check_parameter_module_dependency(self) -> List[CouplingIssue]:
        """检查参数-模块依赖一致性"""
        issues = []
        
        dependency_file = self.wiki_root / "data" / "parameter-module-dependency.md"
        if not dependency_file.exists():
            issues.append(CouplingIssue(
                type="missing_data",
                source="wiki/data",
                target="parameter-module-dependency.md",
                message="参数-模块依赖数据文件缺失",
                severity="WARNING"
            ))
            return issues
        
        content = dependency_file.read_text(encoding="utf-8")
        
        # 提取参数定义位置
        param_pattern = re.compile(r'\| \*\*(\w+)\*\* \| (\w+\.cpp|\w+\.h) \| (\w+) \|')
        
        documented_params = {}
        for match in param_pattern.finditer(content):
            param_name = match.group(1)
            source_file = match.group(2)
            module = match.group(3)
            documented_params[param_name] = {
                "source_file": source_file,
                "module": module
            }
        
        # 检查 wiki 参数页面是否引用正确的模块
        params_dir = self.wiki_root / "concepts" / "parameters"
        if params_dir.exists():
            for md_file in params_dir.rglob("*.md"):
                if md_file.stem in ("index", "log"):
                    continue
                
                param_name = md_file.stem
                param_content = md_file.read_text(encoding="utf-8")
                
                if param_name in documented_params:
                    expected_module = documented_params[param_name]["module"]
                    
                    if expected_module not in param_content:
                        issues.append(CouplingIssue(
                            type="module_mismatch",
                            source=str(md_file),
                            target=expected_module,
                            message=f"参数 {param_name} 页面未引用来源模块 {expected_module}",
                            severity="WARNING"
                        ))
        
        # 统计检查结果
        if documented_params:
            issues.append(CouplingIssue(
                type="stats",
                source="parameter-module-dependency.md",
                target="",
                message=f"已记录 {len(documented_params)} 个参数-模块依赖关系",
                severity="INFO"
            ))
        
        return issues
    
    def check_state_graph_integrity(self) -> List[CouplingIssue]:
        """检查状态图完整性"""
        issues = []
        
        state_graph_file = self.graphify_out / "state_graph.json"
        if not state_graph_file.exists():
            issues.append(CouplingIssue(
                type="missing_data",
                source="graphify-out",
                target="state_graph.json",
                message="状态图数据文件缺失",
                severity="WARNING"
            ))
            return issues
        
        state_graph = json.loads(state_graph_file.read_text())
        
        nodes = state_graph.get("nodes", [])
        edges = state_graph.get("edges", [])
        
        # 检查节点孤立
        connected_nodes = set()
        for edge in edges:
            connected_nodes.add(edge.get("source"))
            connected_nodes.add(edge.get("target"))
        
        for node in nodes:
            node_id = node.get("id")
            if node_id not in connected_nodes:
                issues.append(CouplingIssue(
                    type="isolated_node",
                    source="state_graph.json",
                    target=node_id,
                    message=f"状态节点 {node_id} 无连接边（孤立节点）",
                    severity="WARNING"
                ))
        
        # 检查边置信度
        for edge in edges:
            confidence = edge.get("confidence", "")
            if confidence not in ("EXTRACTED", "INFERRED", "AMBIGUOUS"):
                issues.append(CouplingIssue(
                    type="invalid_confidence",
                    source="state_graph.json",
                    target=edge.get("id", "unknown"),
                    message=f"边的置信度标签无效: {confidence}",
                    severity="ERROR"
                ))
        
        issues.append(CouplingIssue(
            type="stats",
            source="state_graph.json",
            target="",
            message=f"状态图: {len(nodes)} 节点, {len(edges)} 边",
            severity="INFO"
        ))
        
        return issues
    
    def check_transformation_edges(self) -> List[CouplingIssue]:
        """检查转换边完整性"""
        issues = []
        
        edges_file = self.graphify_out / "transformation_edges.json"
        if not edges_file.exists():
            issues.append(CouplingIssue(
                type="missing_data",
                source="graphify-out",
                target="transformation_edges.json",
                message="转换边数据文件缺失",
                severity="WARNING"
            ))
            return issues
        
        edges_data = json.loads(edges_file.read_text())
        
        edges = edges_data.get("edges", [])
        
        required_fields = ["id", "function", "confidence", "input_stage", "output_stage"]
        
        for edge in edges:
            for field in required_fields:
                if field not in edge:
                    issues.append(CouplingIssue(
                        type="missing_field",
                        source="transformation_edges.json",
                        target=edge.get("id", "unknown"),
                        message=f"转换边缺少字段: {field}",
                        severity="WARNING"
                    ))
        
        issues.append(CouplingIssue(
            type="stats",
            source="transformation_edges.json",
            target="",
            message=f"转换边: {len(edges)} 条",
            severity="INFO"
        ))
        
        return issues
    
    def check_page_coupling_graph(self) -> List[CouplingIssue]:
        """检查页面间耦合图"""
        issues = []
        
        # 构建 wiki link 图
        from tests.helpers.wiki_link_parser import WikiLinkParser
        
        parser = WikiLinkParser()
        link_graph: Dict[str, Set[str]] = {}
        
        for md_file in self.wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            
            page_name = md_file.stem
            content = md_file.read_text(encoding="utf-8")
            links = parser.extract_links(content, md_file)
            
            targets = set()
            for link in links:
                target_name = Path(link.target).stem
                targets.add(target_name)
            
            link_graph[page_name] = targets
        
        # 计算耦合度
        total_pages = len(link_graph)
        total_links = sum(len(targets) for targets in link_graph.values())
        
        avg_coupling = total_links / total_pages if total_pages > 0 else 0
        
        # 检查低耦合页面
        low_coupling_threshold = 2
        
        for page, targets in link_graph.items():
            if len(targets) < low_coupling_threshold:
                issues.append(CouplingIssue(
                    type="low_coupling",
                    source=page,
                    target="",
                    message=f"页面耦合度低: {page} 仅链接 {len(targets)} 个页面",
                    severity="INFO"
                ))
        
        # 检查高耦合页面（可能是中心页面）
        high_coupling_threshold = 10
        
        for page, targets in link_graph.items():
            if len(targets) > high_coupling_threshold:
                issues.append(CouplingIssue(
                    type="high_coupling",
                    source=page,
                    target="",
                    message=f"页面耦合度高: {page} 链接 {len(targets)} 个页面（中心节点）",
                    severity="INFO"
                ))
        
        issues.append(CouplingIssue(
            type="stats",
            source="wiki link graph",
            target="",
            message=f"页面耦合图: {total_pages} 页面, {total_links} 链接, 平均耦合度 {avg_coupling:.1f}",
            severity="INFO"
        ))
        
        return issues
    
    def run_all_checks(self) -> Tuple[List[CouplingIssue], dict]:
        """运行所有耦合检查"""
        all_issues = []
        
        all_issues.extend(self.check_parameter_module_dependency())
        all_issues.extend(self.check_state_graph_integrity())
        all_issues.extend(self.check_transformation_edges())
        all_issues.extend(self.check_page_coupling_graph())
        
        stats = {
            "total_issues": len(all_issues),
            "errors": len([i for i in all_issues if i.severity == "ERROR"]),
            "warnings": len([i for i in all_issues if i.severity == "WARNING"]),
            "info": len([i for i in all_issues if i.severity == "INFO"]),
        }
        
        return all_issues, stats