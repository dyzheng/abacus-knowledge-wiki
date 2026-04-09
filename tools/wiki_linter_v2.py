#!/usr/bin/env python3
"""
Wiki Linter - 知识库一致性检查

检查物理量状态相关内容的一致性
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum

class LintSeverity(Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"

@dataclass
class LintIssue:
    """Lint 问题"""
    file: str
    line: int
    severity: LintSeverity
    rule: str
    message: str
    suggestion: str

class WikiLinter:
    """Wiki 一致性检查器"""
    
    def __init__(self, wiki_path: str = None, config_path: str = None):
        self.wiki_path = Path(wiki_path or "/root/projects/abacus-knowledge-wiki/wiki")
        self.config_path = Path(config_path or "/root/projects/abacus-knowledge-wiki/schema/transformation_config.yaml")
        self.issues: List[LintIssue] = []
        
        # 状态定义
        self.valid_stages = {'in', 'out', 'mix', 'symm'}
        self.valid_representations = {'real', 'recip'}
        self.valid_bases = {'PW', 'LCAO'}
        
        # 置信度定义
        self.valid_confidences = {'EXTRACTED', 'INFERRED', 'AMBIGUOUS'}
        
        # 转换边定义
        self.valid_relations = {
            'solves_to', 'mixed_to', 'symmetrized_to', 
            'next_iteration', 'imports', 'contains', 'calls'
        }
    
    def lint_all(self) -> List[LintIssue]:
        """运行所有检查"""
        self.issues = []
        
        # 检查 Wiki 页面
        self._check_wiki_pages()
        
        # 检查状态图数据
        self._check_state_graph()
        
        # 检查转换边数据
        self._check_transformation_edges()
        
        # 检查置信度标注
        self._check_confidence_labels()
        
        return self.issues
    
    def _check_wiki_pages(self):
        """检查 Wiki 页面一致性"""
        for md_file in self.wiki_path.rglob('*.md'):
            content = md_file.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            for i, line in enumerate(lines, 1):
                # 规则 1: 检查 rho 状态引用
                self._check_rho_reference(md_file, i, line)
                
                # 规则 2: 检查置信度标注格式
                self._check_confidence_format(md_file, i, line)
                
                # 规则 3: 检查转换边引用
                self._check_relation_reference(md_file, i, line)
    
    def _check_rho_reference(self, file: Path, line_num: int, line: str):
        """检查 rho 状态引用是否正确"""
        # 查找 rho_xxx 模式
        pattern = r'rho_(in|out|mix|symm)'
        matches = re.findall(pattern, line)
        
        for match in matches:
            # 检查是否在上下文中解释了状态
            if 'rho_' + match in line and 'EXTRACTED' not in line and 'INFERRED' not in line:
                # 检查是否在定义区域
                if not any(kw in line for kw in ['stage:', '|', '状态', 'State']):
                    self.issues.append(LintIssue(
                        file=str(file),
                        line=line_num,
                        severity=LintSeverity.INFO,
                        rule="rho-state-unannotated",
                        message=f"rho_{match} 引用未标注置信度",
                        suggestion=f"建议添加置信度标注：rho_{match} (EXTRACTED/INFERRED)"
                    ))
    
    def _check_confidence_format(self, file: Path, line_num: int, line: str):
        """检查置信度标注格式"""
        # 查找 (EXTRACTED/INFERRED/AMBIGUOUS) 模式
        pattern = r'\((EXTRACTED|INFERRED|AMBIGUOUS)(?:,\s*[\d.]+)?\)'
        matches = re.findall(pattern, line)
        
        for match in matches:
            if match not in self.valid_confidences:
                self.issues.append(LintIssue(
                    file=str(file),
                    line=line_num,
                    severity=LintSeverity.ERROR,
                    rule="invalid-confidence",
                    message=f"无效的置信度标注: {match}",
                    suggestion=f"有效值: {self.valid_confidences}"
                ))
    
    def _check_relation_reference(self, file: Path, line_num: int, line: str):
        """检查转换边引用"""
        # 查找 --xxx--> 模式
        pattern = r'--(\w+)-->'
        matches = re.findall(pattern, line)
        
        for match in matches:
            if match not in self.valid_relations:
                self.issues.append(LintIssue(
                    file=str(file),
                    line=line_num,
                    severity=LintSeverity.WARNING,
                    rule="unknown-relation",
                    message=f"未知的转换边类型: {match}",
                    suggestion=f"有效值: {self.valid_relations}"
                ))
    
    def _check_state_graph(self):
        """检查状态图数据一致性"""
        state_graph_path = self.wiki_path.parent / 'graphify-out' / 'state_graph.json'
        
        if not state_graph_path.exists():
            self.issues.append(LintIssue(
                file=str(state_graph_path),
                line=0,
                severity=LintSeverity.WARNING,
                rule="missing-state-graph",
                message="状态图数据文件不存在",
                suggestion="运行 python3 tools/generate_state_graph.py 生成"
            ))
            return
        
        with open(state_graph_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 检查节点
        for node in data.get('nodes', []):
            stage = node.get('attributes', {}).get('stage', '')
            if stage not in self.valid_stages:
                self.issues.append(LintIssue(
                    file=str(state_graph_path),
                    line=0,
                    severity=LintSeverity.ERROR,
                    rule="invalid-stage",
                    message=f"节点 {node['id']} 有无效的阶段: {stage}",
                    suggestion=f"有效值: {self.valid_stages}"
                ))
            
            confidence = node.get('confidence', '')
            if confidence not in self.valid_confidences:
                self.issues.append(LintIssue(
                    file=str(state_graph_path),
                    line=0,
                    severity=LintSeverity.ERROR,
                    rule="invalid-confidence",
                    message=f"节点 {node['id']} 有无效的置信度: {confidence}",
                    suggestion=f"有效值: {self.valid_confidences}"
                ))
        
        # 检查边
        for edge in data.get('edges', []):
            relation = edge.get('relation', '')
            if relation not in self.valid_relations:
                self.issues.append(LintIssue(
                    file=str(state_graph_path),
                    line=0,
                    severity=LintSeverity.ERROR,
                    rule="invalid-relation",
                    message=f"边有无效的关系类型: {relation}",
                    suggestion=f"有效值: {self.valid_relations}"
                ))
    
    def _check_transformation_edges(self):
        """检查转换边数据"""
        edges_path = self.wiki_path.parent / 'graphify-out' / 'transformation_edges.json'
        
        if not edges_path.exists():
            self.issues.append(LintIssue(
                file=str(edges_path),
                line=0,
                severity=LintSeverity.WARNING,
                rule="missing-transformation-edges",
                message="转换边数据文件不存在",
                suggestion="运行 python3 tools/generate_transformation_edges.py 生成"
            ))
            return
        
        with open(edges_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 检查每条转换边
        for edge in data.get('edges', []):
            # 检查必要字段
            required_fields = ['id', 'function', 'confidence', 'input_stage', 'output_stage']
            for field in required_fields:
                if field not in edge and field not in ['input_stage', 'output_stage']:
                    self.issues.append(LintIssue(
                        file=str(edges_path),
                        line=0,
                        severity=LintSeverity.WARNING,
                        rule="missing-field",
                        message=f"转换边 {edge.get('id', 'unknown')} 缺少字段: {field}",
                        suggestion=f"添加 {field} 字段"
                    ))
    
    def _check_confidence_labels(self):
        """检查置信度标注的一致性"""
        # 统计各置信度的使用情况
        confidence_stats = {'EXTRACTED': 0, 'INFERRED': 0, 'AMBIGUOUS': 0}
        
        for md_file in self.wiki_path.rglob('*.md'):
            content = md_file.read_text(encoding='utf-8')
            for conf in self.valid_confidences:
                confidence_stats[conf] += content.count(conf)
        
        # 检查比例是否合理
        total = sum(confidence_stats.values())
        if total > 0:
            extracted_ratio = confidence_stats['EXTRACTED'] / total
            if extracted_ratio < 0.5:
                self.issues.append(LintIssue(
                    file="wiki/",
                    line=0,
                    severity=LintSeverity.INFO,
                    rule="low-extracted-ratio",
                    message=f"EXTRACTED 置信度比例较低: {extracted_ratio:.1%}",
                    suggestion="建议增加 AST 提取的关系，提高确定性比例"
                ))
    
    def generate_report(self) -> str:
        """生成检查报告"""
        report = []
        report.append("# Wiki Lint Report\n")
        report.append(f"检查文件数: {len(list(self.wiki_path.rglob('*.md')))}\n")
        report.append(f"问题总数: {len(self.issues)}\n")
        
        # 按严重程度统计
        by_severity = {}
        for issue in self.issues:
            sev = issue.severity.value
            by_severity[sev] = by_severity.get(sev, 0) + 1
        
        report.append("\n## 按严重程度\n")
        for sev, count in sorted(by_severity.items()):
            report.append(f"- {sev}: {count}\n")
        
        # 按规则统计
        by_rule = {}
        for issue in self.issues:
            by_rule[issue.rule] = by_rule.get(issue.rule, 0) + 1
        
        report.append("\n## 按规则\n")
        for rule, count in sorted(by_rule.items()):
            report.append(f"- {rule}: {count}\n")
        
        # 详细问题列表
        report.append("\n## 详细问题\n")
        for issue in self.issues:
            report.append(f"\n### {issue.file}:{issue.line}\n")
            report.append(f"- **严重程度**: {issue.severity.value}\n")
            report.append(f"- **规则**: {issue.rule}\n")
            report.append(f"- **问题**: {issue.message}\n")
            report.append(f"- **建议**: {issue.suggestion}\n")
        
        return ''.join(report)

def main():
    linter = WikiLinter()
    issues = linter.lint_all()
    
    print(f"检查完成，发现 {len(issues)} 个问题")
    
    # 打印摘要
    errors = len([i for i in issues if i.severity == LintSeverity.ERROR])
    warnings = len([i for i in issues if i.severity == LintSeverity.WARNING])
    infos = len([i for i in issues if i.severity == LintSeverity.INFO])
    
    print(f"  ERROR: {errors}")
    print(f"  WARNING: {warnings}")
    print(f"  INFO: {infos}")
    
    # 生成报告
    report = linter.generate_report()
    report_path = Path("/root/projects/abacus-knowledge-wiki/wiki/data/lint-report.md")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding='utf-8')
    print(f"\n报告已保存到: {report_path}")
    
    # 返回退出码
    return 1 if errors > 0 else 0

if __name__ == '__main__':
    exit(main())