#!/usr/bin/env python3
"""
ABACUS Knowledge Wiki Incremental Compiler

从源码增量编译知识库：
- 检测文件变更
- 分类变更类型
- 调用 LLM 提取知识
- 更新 wiki 页面
"""

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FileChange:
    """文件变更"""
    path: Path
    change_type: str  # added, modified, deleted
    old_hash: Optional[str] = None
    new_hash: Optional[str] = None


@dataclass
class CompileResult:
    """编译结果"""
    pages_created: List[str] = field(default_factory=list)
    pages_updated: List[str] = field(default_factory=list)
    pages_deleted: List[str] = field(default_factory=list)
    errors: List[Dict] = field(default_factory=list)


class IncrementalCompiler:
    """增量编译器"""
    
    # 支持的源文件类型
    SOURCE_EXTENSIONS = {'.cpp', '.h', '.hpp', '.c'}
    DOC_EXTENSIONS = {'.md', '.rst', '.txt'}
    
    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)
        self.raw_path = self.wiki_path / "raw"
        self.wiki_dir = self.wiki_path / "wiki"
        self.state_file = self.wiki_path / ".compile_state.json"
        self.index_path = self.wiki_dir / "index.md"
        self.log_path = self.wiki_dir / "log.md"
        
        # 加载状态
        self.state = self._load_state()
        
    def _load_state(self) -> Dict:
        """加载编译状态"""
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {
            "file_hashes": {},
            "last_compile": None,
            "pages_by_file": {}  # file -> [page_paths]
        }
    
    def _save_state(self):
        """保存编译状态"""
        self.state["last_compile"] = datetime.now().isoformat()
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def _compute_hash(self, file_path: Path) -> str:
        """计算文件哈希"""
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()[:16]
    
    def detect_changes(self) -> List[FileChange]:
        """检测文件变更"""
        changes = []
        
        # 获取当前所有源文件
        current_files = set()
        for ext in self.SOURCE_EXTENSIONS | self.DOC_EXTENSIONS:
            for f in self.raw_path.rglob(f'*{ext}'):
                current_files.add(f)
        
        # 检查新增和修改
        for file_path in current_files:
            current_hash = self._compute_hash(file_path)
            file_str = str(file_path)
            
            if file_str not in self.state["file_hashes"]:
                changes.append(FileChange(
                    path=file_path,
                    change_type="added",
                    new_hash=current_hash
                ))
            elif self.state["file_hashes"][file_str] != current_hash:
                changes.append(FileChange(
                    path=file_path,
                    change_type="modified",
                    old_hash=self.state["file_hashes"][file_str],
                    new_hash=current_hash
                ))
        
        # 检查删除
        for file_str in list(self.state["file_hashes"].keys()):
            if Path(file_str) not in current_files:
                changes.append(FileChange(
                    path=Path(file_str),
                    change_type="deleted",
                    old_hash=self.state["file_hashes"][file_str]
                ))
        
        return changes
    
    def classify_change(self, change: FileChange) -> str:
        """分类变更类型"""
        suffix = change.path.suffix
        
        if suffix in self.SOURCE_EXTENSIONS:
            # 检查是否是参数相关文件
            path_str = str(change.path).lower()
            if 'input' in path_str or 'parameter' in path_str:
                return "parameter"
            elif 'cell' in path_str or 'unitcell' in path_str:
                return "structure"
            elif 'hamilt' in path_str:
                return "hamiltonian"
            else:
                return "source"
        
        elif suffix in self.DOC_EXTENSIONS:
            return "documentation"
        
        return "unknown"
    
    def compile(self, changes: List[FileChange], dry_run: bool = False) -> CompileResult:
        """增量编译"""
        result = CompileResult()
        
        # 按类型分组变更
        by_type: Dict[str, List[FileChange]] = {}
        for change in changes:
            change_type = self.classify_change(change)
            if change_type not in by_type:
                by_type[change_type] = []
            by_type[change_type].append(change)
        
        # 处理每种类型的变更
        for change_type, type_changes in by_type.items():
            try:
                type_result = self._compile_by_type(change_type, type_changes, dry_run)
                result.pages_created.extend(type_result.pages_created)
                result.pages_updated.extend(type_result.pages_updated)
                result.pages_deleted.extend(type_result.pages_deleted)
            except Exception as e:
                result.errors.append({
                    "type": change_type,
                    "error": str(e),
                    "files": [str(c.path) for c in type_changes]
                })
        
        # 更新状态
        if not dry_run:
            for change in changes:
                file_str = str(change.path)
                if change.change_type == "deleted":
                    if file_str in self.state["file_hashes"]:
                        del self.state["file_hashes"][file_str]
                else:
                    self.state["file_hashes"][file_str] = change.new_hash
            
            # 更新索引和日志
            if result.pages_created or result.pages_updated or result.pages_deleted:
                self._update_index(result)
                self._update_log(result)
            
            self._save_state()
        
        return result
    
    def _compile_by_type(self, change_type: str, changes: List[FileChange], dry_run: bool) -> CompileResult:
        """按类型编译"""
        result = CompileResult()
        
        if change_type == "parameter":
            result = self._compile_parameters(changes, dry_run)
        elif change_type == "source":
            result = self._compile_source(changes, dry_run)
        elif change_type == "documentation":
            result = self._compile_documentation(changes, dry_run)
        
        return result
    
    def _compile_parameters(self, changes: List[FileChange], dry_run: bool) -> CompileResult:
        """编译参数定义"""
        result = CompileResult()
        
        for change in changes:
            if change.change_type == "deleted":
                continue
            
            # 提取参数定义（这里应该调用 LLM）
            params = self._extract_parameters(change.path)
            
            for param_name, param_info in params.items():
                page_path = self.wiki_dir / "concepts" / "parameters" / f"{param_name}.md"
                
                if dry_run:
                    print(f"Would create/update: {page_path}")
                    continue
                
                # 生成页面内容
                content = self._generate_param_page(param_name, param_info)
                
                # 写入页面
                page_path.parent.mkdir(parents=True, exist_ok=True)
                page_path.write_text(content, encoding="utf-8")
                
                if page_path.exists():
                    result.pages_updated.append(str(page_path.relative_to(self.wiki_dir)))
                else:
                    result.pages_created.append(str(page_path.relative_to(self.wiki_dir)))
        
        return result
    
    def _compile_source(self, changes: List[FileChange], dry_run: bool) -> CompileResult:
        """编译源码知识"""
        result = CompileResult()
        
        for change in changes:
            if change.change_type == "deleted":
                # 标记相关页面为过时
                file_str = str(change.path)
                if file_str in self.state.get("pages_by_file", {}):
                    for page_path in self.state["pages_by_file"][file_str]:
                        result.pages_deleted.append(page_path)
                continue
            
            # 提取源码知识（应该调用 LLM）
            knowledge = self._extract_source_knowledge(change.path)
            
            # 创建源码摘要页面
            module_name = change.path.stem
            page_path = self.wiki_dir / "sources" / f"abacus-{module_name}.md"
            
            if dry_run:
                print(f"Would create/update: {page_path}")
                continue
            
            content = self._generate_source_page(module_name, knowledge)
            page_path.parent.mkdir(parents=True, exist_ok=True)
            page_path.write_text(content, encoding="utf-8")
            
            rel_path = str(page_path.relative_to(self.wiki_dir))
            if page_path.exists():
                result.pages_updated.append(rel_path)
            else:
                result.pages_created.append(rel_path)
            
            # 更新 file -> pages 映射
            file_str = str(change.path)
            if file_str not in self.state["pages_by_file"]:
                self.state["pages_by_file"][file_str] = []
            self.state["pages_by_file"][file_str].append(rel_path)
        
        return result
    
    def _compile_documentation(self, changes: List[FileChange], dry_run: bool) -> CompileResult:
        """编译文档"""
        result = CompileResult()
        # TODO: 实现文档编译
        return result
    
    def _extract_parameters(self, file_path: Path) -> Dict:
        """提取参数定义（占位，应该调用 LLM）"""
        # 简单的正则提取
        content = file_path.read_text(encoding="utf-8")
        
        # 查找 option 定义
        import re
        pattern = r'option\("(\w+)"'
        params = {}
        
        for match in re.finditer(pattern, content):
            param_name = match.group(1)
            params[param_name] = {
                "name": param_name,
                "source": str(file_path)
            }
        
        return params
    
    def _extract_source_knowledge(self, file_path: Path) -> Dict:
        """提取源码知识（占位，应该调用 LLM）"""
        content = file_path.read_text(encoding="utf-8")
        
        return {
            "file": str(file_path),
            "lines": len(content.splitlines()),
            "functions": [],  # 应该提取函数列表
            "classes": [],    # 应该提取类列表
        }
    
    def _generate_param_page(self, param_name: str, param_info: Dict) -> str:
        """生成参数页面"""
        return f"""# {param_name}

> 参数定义

---

## 参数规格

| 属性 | 值 |
|------|-----|
| **类型** | 待补充 |
| **默认值** | 待补充 |
| **来源** | {param_info.get('source', '未知')} |

---

## 物理意义

待补充

---

## 推荐值

待补充

---

## 与其他参数的关系

待补充

---

*Created: {datetime.now().strftime('%Y-%m-%d')}*
*Sources: 1*
"""
    
    def _generate_source_page(self, module_name: str, knowledge: Dict) -> str:
        """生成源码页面"""
        return f"""# abacus-{module_name}

> 源码摘要

---

## 文件位置

`{knowledge.get('file', '未知')}`

---

## 概述

待补充

---

## 关键函数

待补充

---

## 与其他模块的关系

待补充

---

*Created: {datetime.now().strftime('%Y-%m-%d')}*
*Sources: 1*
"""
    
    def _update_index(self, result: CompileResult):
        """更新索引"""
        # 简单实现：追加新页面到索引
        # 实际应该更智能地更新
        pass
    
    def _update_log(self, result: CompileResult):
        """更新日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        log_entry = f"""
## [{timestamp}] incremental-compile

**操作**: 增量编译

**新建页面**:
"""
        for page in result.pages_created:
            log_entry += f"- [[{page.replace('.md', '')}]]\n"
        
        log_entry += "\n**更新页面**:\n"
        for page in result.pages_updated:
            log_entry += f"- [[{page.replace('.md', '')}]]\n"
        
        if result.pages_deleted:
            log_entry += "\n**删除页面**:\n"
            for page in result.pages_deleted:
                log_entry += f"- {page}\n"
        
        log_entry += f"\n**状态**: ✅ 完成\n"
        
        with open(self.log_path, 'a', encoding="utf-8") as f:
            f.write(log_entry)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="ABACUS Knowledge Wiki Incremental Compiler")
    parser.add_argument("wiki_path", help="Path to wiki root")
    parser.add_argument("--dry-run", action="store_true", help="Detect changes without compiling")
    parser.add_argument("--status", action="store_true", help="Show compile status")
    
    args = parser.parse_args()
    
    compiler = IncrementalCompiler(args.wiki_path)
    
    if args.status:
        print("Compile Status:")
        print(f"  Last compile: {compiler.state.get('last_compile', 'Never')}")
        print(f"  Tracked files: {len(compiler.state['file_hashes'])}")
        return 0
    
    # 检测变更
    changes = compiler.detect_changes()
    
    if not changes:
        print("No changes detected.")
        return 0
    
    print(f"Detected {len(changes)} changes:")
    for change in changes:
        print(f"  {change.change_type}: {change.path}")
    
    if args.dry_run:
        print("\nDry run - no changes will be made.")
        return 0
    
    # 编译
    result = compiler.compile(changes)
    
    print(f"\nCompilation results:")
    print(f"  Pages created: {len(result.pages_created)}")
    print(f"  Pages updated: {len(result.pages_updated)}")
    print(f"  Pages deleted: {len(result.pages_deleted)}")
    
    if result.errors:
        print(f"\nErrors:")
        for err in result.errors:
            print(f"  {err['type']}: {err['error']}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())