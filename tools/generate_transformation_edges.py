#!/usr/bin/env python3
"""
AST 转换边生成器

基于 transformation_config.yaml 生成状态转换边
"""

import json
import yaml
from pathlib import Path
from collections import defaultdict

def load_config(config_path: str) -> dict:
    """加载转换函数配置"""
    with open(config_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取所有 YAML 部分
    all_transformations = []
    
    # 找到所有 ```yaml 块
    yaml_blocks = []
    start = 0
    while True:
        yaml_start = content.find('```yaml', start)
        if yaml_start == -1:
            break
        yaml_end = content.find('```', yaml_start + 7)
        if yaml_end == -1:
            break
        yaml_content = content[yaml_start + 7:yaml_end]
        yaml_blocks.append(yaml_content)
        start = yaml_end + 3
    
    # 解析每个 YAML 块
    for yaml_content in yaml_blocks:
        try:
            # 处理多文档 YAML
            docs = list(yaml.safe_load_all(yaml_content))
            for doc in docs:
                if doc and 'transformations' in doc:
                    all_transformations.extend(doc['transformations'])
        except Exception as e:
            print(f"Warning: Failed to parse YAML block: {e}")
    
    return {'transformations': all_transformations}

def load_ast_data(ast_path: str) -> dict:
    """加载 AST 数据"""
    with open(ast_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def find_function_in_ast(ast_data: dict, function_pattern: str) -> list:
    """在 AST 中查找匹配的函数节点"""
    matches = []
    function_name = function_pattern.replace('()', '').split('::')[-1]
    
    for node in ast_data.get('nodes', []):
        label = node.get('label', '')
        node_id = node.get('id', '')
        
        # 匹配函数名
        if function_name in label or function_name in node_id:
            matches.append(node)
    
    return matches

def find_source_file_nodes(ast_data: dict, source_files: list) -> list:
    """查找源文件中的相关节点"""
    matches = []
    
    for node in ast_data.get('nodes', []):
        source_file = node.get('source_file', '')
        for sf in source_files:
            if sf in source_file:
                matches.append(node)
                break
    
    return matches

def generate_transformation_edges(config: dict, ast_data: dict) -> list:
    """生成转换边"""
    edges = []
    
    transformations = config.get('transformations', [])
    
    for t in transformations:
        t_id = t.get('id', '')
        function = t.get('function', '')
        input_state = t.get('input_state', {})
        output_state = t.get('output_state', {})
        confidence = t.get('confidence', 'INFERRED')
        confidence_score = t.get('confidence_score', 0.7)
        condition = t.get('condition', '')
        source_files = t.get('source_files', [])
        
        # 查找 AST 中的相关节点
        function_nodes = find_function_in_ast(ast_data, function)
        source_nodes = find_source_file_nodes(ast_data, source_files)
        
        # 创建转换边
        edge = {
            'id': f'transform_{t_id}',
            'type': 'transformation',
            'transformation_id': t_id,
            'name': t.get('name', ''),
            'description': t.get('description', ''),
            'input_entity': input_state.get('entity', ''),
            'input_stage': input_state.get('stage', ''),
            'output_entity': output_state.get('entity', ''),
            'output_stage': output_state.get('stage', ''),
            'confidence': confidence,
            'confidence_score': confidence_score,
            'function': function,
            'condition': condition,
            'source_module': t.get('source_module', ''),
            'source_files': source_files,
            'ast_nodes': [n['id'] for n in function_nodes],
            'ast_sources': [n['id'] for n in source_nodes[:5]],  # 限制数量
            'physical_meaning': t.get('physical_meaning', ''),
        }
        
        edges.append(edge)
    
    return edges

def main():
    # 路径
    base_path = Path('/root/projects/abacus-knowledge-wiki')
    config_path = base_path / 'schema/transformation_config.yaml'
    ast_path = base_path / 'graphify-out/abacus_ast_v3.json'
    output_path = base_path / 'graphify-out/transformation_edges.json'
    
    # 加载数据
    print("加载配置文件...")
    config = load_config(str(config_path))
    
    print("加载 AST 数据...")
    ast_data = load_ast_data(str(ast_path))
    
    # 生成转换边
    print("生成转换边...")
    edges = generate_transformation_edges(config, ast_data)
    
    # 统计
    print(f"\n生成 {len(edges)} 条转换边:")
    for e in edges:
        print(f"  {e['id']}: {e['input_stage']} → {e['output_stage']} ({e['confidence']})")
        if e['ast_nodes']:
            print(f"    AST 节点: {len(e['ast_nodes'])} 个")
    
    # 保存
    output = {
        'version': '1.0',
        'generated_at': '2026-04-09',
        'source_config': str(config_path),
        'source_ast': str(ast_path),
        'edges': edges,
        'summary': {
            'total_edges': len(edges),
            'by_confidence': defaultdict(int),
            'by_transformation': defaultdict(int),
        }
    }
    
    for e in edges:
        output['summary']['by_confidence'][e['confidence']] += 1
        output['summary']['by_transformation'][e['transformation_id']] += 1
    
    output['summary']['by_confidence'] = dict(output['summary']['by_confidence'])
    output['summary']['by_transformation'] = dict(output['summary']['by_transformation'])
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n保存到: {output_path}")

if __name__ == '__main__':
    main()