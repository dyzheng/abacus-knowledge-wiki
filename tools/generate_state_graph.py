#!/usr/bin/env python3
"""
物理量状态图生成器

生成电荷密度等物理量的状态节点和边
"""

import json
from pathlib import Path
from datetime import datetime

def generate_charge_density_states(iteration: int = 1) -> list:
    """生成电荷密度的状态节点"""
    states = ['in', 'out', 'mix', 'symm']
    nodes = []
    
    for stage in states:
        # 确定置信度
        if stage == 'mix':
            confidence = 'INFERRED'
            confidence_score = 0.7
        else:
            confidence = 'EXTRACTED'
            confidence_score = 1.0
        
        node = {
            'id': f'charge_density_iter{iteration}_{stage}',
            'label': f'ρ_{stage} (iter {iteration})',
            'type': 'ChargeDensityState',
            'entity': 'ChargeDensity',
            'attributes': {
                'stage': stage,
                'iteration': iteration,
                'representation': 'real',  # 默认实空间
            },
            'confidence': confidence,
            'confidence_score': confidence_score,
            'description': get_stage_description(stage),
        }
        nodes.append(node)
    
    return nodes

def get_stage_description(stage: str) -> str:
    """获取阶段描述"""
    descriptions = {
        'in': '输入电荷密度，当前迭代的初始值',
        'out': '输出电荷密度，KS 求解后的结果',
        'mix': '混合电荷密度，rho_in 和 rho_out 的混合',
        'symm': '对称化电荷密度，应用晶体对称性后的结果',
    }
    return descriptions.get(stage, '')

def generate_transformation_edges_v2(iteration: int = 1) -> list:
    """生成转换边（节点对节点）"""
    
    transformations = [
        {
            'source': f'charge_density_iter{iteration}_in',
            'target': f'charge_density_iter{iteration}_out',
            'relation': 'solves_to',
            'confidence': 'EXTRACTED',
            'confidence_score': 1.0,
            'function': 'hamilt2density()',
            'source_module': 'module_esolver',
            'condition': None,
            'description': 'SCF 求解：ρ_out = F[ρ_in]',
        },
        {
            'source': f'charge_density_iter{iteration}_out',
            'target': f'charge_density_iter{iteration}_mix',
            'relation': 'mixed_to',
            'confidence': 'INFERRED',
            'confidence_score': 0.7,
            'function': 'mix_rho()',
            'source_module': 'module_base/module_mixing',
            'condition': 'mixing_beta > 0',
            'description': '电荷密度混合：ρ_mix = (1-β)ρ_in + βρ_out',
        },
        {
            'source': f'charge_density_iter{iteration}_mix',
            'target': f'charge_density_iter{iteration}_symm',
            'relation': 'symmetrized_to',
            'confidence': 'EXTRACTED',
            'confidence_score': 1.0,
            'function': 'Symmetry_rho::begin()',
            'source_module': 'module_cell/module_symmetry',
            'condition': 'symmetry = 1',
            'description': '电荷密度对称化：FFT → 对称化 → IFFT',
        },
    ]
    
    return transformations

def generate_iteration_edge(iteration: int) -> dict:
    """生成迭代边：rho_symm → 下一轮 rho_in"""
    return {
        'source': f'charge_density_iter{iteration}_symm',
        'target': f'charge_density_iter{iteration + 1}_in',
        'relation': 'next_iteration',
        'confidence': 'EXTRACTED',
        'confidence_score': 1.0,
        'function': None,
        'condition': 'not converged',
        'description': '进入下一次 SCF 迭代',
    }

def main():
    base_path = Path('/root/projects/abacus-knowledge-wiki')
    output_path = base_path / 'graphify-out/state_graph.json'
    
    # 生成 3 次迭代的状态节点
    all_nodes = []
    all_edges = []
    
    for iteration in range(1, 4):
        nodes = generate_charge_density_states(iteration)
        edges = generate_transformation_edges_v2(iteration)
        
        all_nodes.extend(nodes)
        all_edges.extend(edges)
        
        # 添加迭代边（除了最后一次）
        if iteration < 3:
            all_edges.append(generate_iteration_edge(iteration))
    
    # 加载 AST 提取的转换边
    ast_edges_path = base_path / 'graphify-out/transformation_edges.json'
    ast_edges = []
    if ast_edges_path.exists():
        with open(ast_edges_path, 'r', encoding='utf-8') as f:
            ast_data = json.load(f)
            ast_edges = ast_data.get('edges', [])
    
    # 合并输出
    output = {
        'version': '1.0',
        'generated_at': datetime.now().isoformat(),
        'entity': 'ChargeDensity',
        'nodes': all_nodes,
        'edges': all_edges,
        'ast_transformations': ast_edges,
        'summary': {
            'total_nodes': len(all_nodes),
            'total_edges': len(all_edges),
            'iterations': 3,
            'states_per_iteration': 4,
        }
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"生成状态图:")
    print(f"  节点数: {len(all_nodes)}")
    print(f"  边数: {len(all_edges)}")
    print(f"  迭代次数: 3")
    print(f"\n保存到: {output_path}")
    
    # 打印状态链
    print("\n状态链示例 (iteration 1):")
    for e in all_edges[:3]:
        src_stage = e['source'].split('_')[-1]
        tgt_stage = e['target'].split('_')[-1]
        print(f"  {src_stage} --{e['relation']}--> {tgt_stage} ({e['confidence']})")

if __name__ == '__main__':
    main()