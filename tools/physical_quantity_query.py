#!/usr/bin/env python3
"""
物理量状态查询接口

提供 Agent 查询物理量状态的 API，支持消歧和过滤
"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from enum import Enum

class Confidence(Enum):
    EXTRACTED = "EXTRACTED"
    INFERRED = "INFERRED"
    AMBIGUOUS = "AMBIGUOUS"

@dataclass
class StateNode:
    """状态节点"""
    id: str
    label: str
    entity: str
    stage: str
    iteration: int
    representation: str
    confidence: str
    confidence_score: float
    description: str

@dataclass
class TransformationEdge:
    """转换边"""
    source: str
    target: str
    relation: str
    confidence: str
    confidence_score: float
    function: Optional[str]
    condition: Optional[str]
    description: str

class PhysicalQuantityQuery:
    """物理量状态查询接口"""
    
    def __init__(self, state_graph_path: str = None):
        self.state_graph_path = state_graph_path or \
            "/root/projects/abacus-knowledge-wiki/graphify-out/state_graph.json"
        self.nodes: List[StateNode] = []
        self.edges: List[TransformationEdge] = []
        self._load_data()
    
    def _load_data(self):
        """加载状态图数据"""
        path = Path(self.state_graph_path)
        if not path.exists():
            print(f"Warning: State graph not found at {path}")
            return
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 解析节点
        for n in data.get('nodes', []):
            node = StateNode(
                id=n['id'],
                label=n['label'],
                entity=n.get('entity', 'Unknown'),
                stage=n['attributes'].get('stage', ''),
                iteration=n['attributes'].get('iteration', 1),
                representation=n['attributes'].get('representation', 'real'),
                confidence=n.get('confidence', 'INFERRED'),
                confidence_score=n.get('confidence_score', 0.7),
                description=n.get('description', ''),
            )
            self.nodes.append(node)
        
        # 解析边
        for e in data.get('edges', []):
            edge = TransformationEdge(
                source=e['source'],
                target=e['target'],
                relation=e['relation'],
                confidence=e['confidence'],
                confidence_score=e['confidence_score'],
                function=e.get('function'),
                condition=e.get('condition'),
                description=e.get('description', ''),
            )
            self.edges.append(edge)
    
    def query_by_entity(self, entity: str) -> List[StateNode]:
        """按实体类型查询"""
        return [n for n in self.nodes if n.entity == entity]
    
    def query_by_stage(self, stage: str, iteration: int = None) -> List[StateNode]:
        """按阶段查询"""
        results = [n for n in self.nodes if n.stage == stage]
        if iteration is not None:
            results = [n for n in results if n.iteration == iteration]
        return results
    
    def query_by_iteration(self, iteration: int) -> List[StateNode]:
        """按迭代次数查询"""
        return [n for n in self.nodes if n.iteration == iteration]
    
    def filter_by_confidence(self, nodes: List[StateNode], 
                             min_confidence: float = 0.0) -> List[StateNode]:
        """按置信度过滤"""
        return [n for n in nodes if n.confidence_score >= min_confidence]
    
    def disambiguate(self, query: str, context: Dict[str, Any] = None) -> List[StateNode]:
        """
        根据查询和上下文消歧
        
        消歧规则：
        - 如果查询包含 "SCF 收敛" → 优先返回 in/out
        - 如果查询包含 "E_xc" 或 "能量" → 优先返回 symm
        - 如果查询包含 "混合" → 优先返回 mix
        - 默认返回所有相关节点
        """
        context = context or {}
        topic = context.get('topic', '')
        
        # 根据关键词判断用户意图
        keywords_in_query = {
            'convergence': ['SCF', '收敛', 'converge', '残差', 'residual'],
            'energy': ['E_xc', '能量', 'energy', 'Hartree', 'band'],
            'mixing': ['混合', 'mixing', 'mix', 'mixing_beta'],
            'symmetry': ['对称', 'symmetry', 'symm'],
        }
        
        # 检测意图
        intent = None
        for intent_type, keywords in keywords_in_query.items():
            if any(kw in query for kw in keywords) or any(kw in topic for kw in keywords):
                intent = intent_type
                break
        
        # 根据意图返回相关节点
        if intent == 'convergence':
            # SCF 收敛：关心 rho_in vs rho_out
            return [n for n in self.nodes if n.stage in ['in', 'out']]
        
        elif intent == 'energy':
            # 能量计算：关心 rho_symm
            return [n for n in self.nodes if n.stage == 'symm']
        
        elif intent == 'mixing':
            # 混合：关心 rho_mix
            return [n for n in self.nodes if n.stage == 'mix']
        
        elif intent == 'symmetry':
            # 对称化：关心 rho_symm 和转换
            return [n for n in self.nodes if n.stage == 'symm']
        
        else:
            # 无明确意图，返回所有节点
            return self.nodes
    
    def get_transformation_chain(self, from_stage: str, to_stage: str,
                                  iteration: int = 1) -> List[TransformationEdge]:
        """获取转换链"""
        # 构建邻接表
        adj = {}
        for e in self.edges:
            if e.source not in adj:
                adj[e.source] = []
            adj[e.source].append(e)
        
        # BFS 查找路径
        start_id = f"charge_density_iter{iteration}_{from_stage}"
        end_id = f"charge_density_iter{iteration}_{to_stage}"
        
        if start_id not in adj:
            return []
        
        visited = set()
        queue = [(start_id, [])]
        
        while queue:
            current, path = queue.pop(0)
            
            if current == end_id:
                return path
            
            if current in visited:
                continue
            visited.add(current)
            
            for edge in adj.get(current, []):
                if edge.target not in visited:
                    queue.append((edge.target, path + [edge]))
        
        return []
    
    def get_state_description(self, stage: str) -> str:
        """获取状态描述"""
        descriptions = {
            'in': '输入电荷密度，当前迭代的初始值。由上一次迭代的 rho_symm 传递而来。',
            'out': '输出电荷密度，求解 Kohn-Sham 方程后的结果。与 rho_in 的差异反映收敛程度。',
            'mix': '混合电荷密度，rho_in 和 rho_out 的混合结果。混合参数 mixing_beta 控制混合比例。',
            'symm': '对称化电荷密度，应用晶体对称性后的结果。E_xc 和 E_hartree 使用此值计算。',
        }
        return descriptions.get(stage, '')
    
    def summarize(self) -> Dict[str, Any]:
        """生成摘要"""
        return {
            'total_nodes': len(self.nodes),
            'total_edges': len(self.edges),
            'entities': list(set(n.entity for n in self.nodes)),
            'stages': list(set(n.stage for n in self.nodes)),
            'iterations': sorted(set(n.iteration for n in self.nodes)),
            'confidence_distribution': {
                'EXTRACTED': len([n for n in self.nodes if n.confidence == 'EXTRACTED']),
                'INFERRED': len([n for n in self.nodes if n.confidence == 'INFERRED']),
            }
        }

# 便捷函数
def query_charge_density(query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    查询电荷密度状态
    
    Args:
        query: 查询字符串
        context: 上下文信息，如 {'topic': 'SCF 收敛'}
    
    Returns:
        包含相关状态节点和转换链的字典
    """
    pq = PhysicalQuantityQuery()
    
    # 消歧
    relevant_nodes = pq.disambiguate(query, context)
    
    # 生成结果
    result = {
        'query': query,
        'context': context,
        'relevant_nodes': [
            {
                'id': n.id,
                'label': n.label,
                'stage': n.stage,
                'iteration': n.iteration,
                'confidence': n.confidence,
                'confidence_score': n.confidence_score,
                'description': n.description,
            }
            for n in relevant_nodes
        ],
        'summary': {
            'count': len(relevant_nodes),
            'stages': list(set(n.stage for n in relevant_nodes)),
        }
    }
    
    return result

def get_transformation_path(from_stage: str, to_stage: str, 
                            iteration: int = 1) -> Dict[str, Any]:
    """
    获取状态转换路径
    
    Args:
        from_stage: 起始阶段
        to_stage: 目标阶段
        iteration: 迭代次数
    
    Returns:
        转换路径信息
    """
    pq = PhysicalQuantityQuery()
    
    chain = pq.get_transformation_chain(from_stage, to_stage, iteration)
    
    return {
        'from': from_stage,
        'to': to_stage,
        'iteration': iteration,
        'chain': [
            {
                'relation': e.relation,
                'function': e.function,
                'confidence': e.confidence,
                'condition': e.condition,
                'description': e.description,
            }
            for e in chain
        ],
        'steps': len(chain),
    }

# 示例用法
if __name__ == '__main__':
    # 示例 1：消歧查询
    print("=== 示例 1: 消歧查询 ===")
    result = query_charge_density("SCF 不收敛，rho 的值是多少", 
                                   context={'topic': 'SCF 收敛'})
    print(f"查询: 'SCF 不收敛，rho 的值是多少'")
    print(f"相关节点数: {result['summary']['count']}")
    print(f"阶段: {result['summary']['stages']}")
    for n in result['relevant_nodes']:
        print(f"  - {n['label']} ({n['confidence']})")
    
    print("\n=== 示例 2: 能量计算查询 ===")
    result = query_charge_density("E_xc 用的是哪个 rho？")
    print(f"查询: 'E_xc 用的是哪个 rho？'")
    print(f"相关节点数: {result['summary']['count']}")
    for n in result['relevant_nodes']:
        print(f"  - {n['label']}: {n['description']}")
    
    print("\n=== 示例 3: 转换路径 ===")
    path = get_transformation_path('in', 'symm')
    print(f"路径: in → symm")
    print(f"步数: {path['steps']}")
    for step in path['chain']:
        print(f"  - {step['relation']}: {step['description']}")
        if step['condition']:
            print(f"    条件: {step['condition']}")
    
    print("\n=== 示例 4: 摘要 ===")
    pq = PhysicalQuantityQuery()
    summary = pq.summarize()
    print(f"总节点数: {summary['total_nodes']}")
    print(f"总边数: {summary['total_edges']}")
    print(f"阶段: {summary['stages']}")
    print(f"置信度分布: {summary['confidence_distribution']}")