# Wiki→Code 全量一致性验证设计

> 版本: v1.0  
> 日期: 2026-04-13  
> 状态: 设计文档，待实现

---

## 一、背景与目标

### 1.1 问题定义

从 PDF 提取的知识文档（Wiki）可能随代码演进而过时：

```
PDF 文档 → Wiki 知识 → 代码实现
    ↓           ↓         ↓
  固定版本    可能过时   持续更新
```

用户需求：检测 Wiki 所有知识文档与源码实现的一致性，识别：
- 参数默认值漂移
- 功能描述过时
- API 接口变更
- 计算流程差异

### 1.2 设计目标

| 目标 | 说明 |
|------|------|
| 全量检测 | 覆盖所有 164 个 Wiki 页面 |
| Agent 验证 | 使用内置 LLM 进行语义比对 |
| 代码变更触发 | Raw 更新时自动运行 |
| 人工处理 | 生成报告，不阻塞 CI |

### 1.3 与现有架构关系

扩展 L5 `agent_verifier.py`，新增全量检测模式：

| 层级 | 现有功能 | 新增功能 |
|------|---------|---------|
| L5 | 抽样验证（`verify()`） | 全量验证（`verify_full()`） |

---

## 二、架构设计

### 2.1 组件架构

```
agent_verifier.py (扩展)
├── AgentKnowledgeVerifier
│   ├── verify()              # 现有：抽样检测
│   ├── verify_full()         # 新增：全量检测
│   ├── detect_drift_affected_pages()  # 新增
│   └── generate_full_report()         # 新增
│
├── WikiSourceMatcher         # 新增：Wiki→源码映射
│   ├── PARAM_TO_SOURCE       # 参数名→源码路径
│   ├── MODULE_TO_SOURCE      # 模块名→源码目录
│   └── match_wiki_to_source()
│
├── SourceChangeDetector      # 新增：源码变更检测
│   ├── detect_changes()
│   ├── get_changed_modules()
│   └── get_changed_params()
│
└── ConsistencyReport         # 新增：报告结构
    ├── summary               # 统计摘要
    ├── issues                # 问题列表
    ├── save_to_file()
    └── save_json()
```

### 2.2 数据流

```
Raw 更新触发
    ↓
L3 检测变更文件列表 (git diff)
    ↓
SourceChangeDetector 分析变更模块
    ↓
WikiSourceMatcher 匹配受影响的 Wiki 页面
    ↓
AgentKnowledgeVerifier.verify_full()
    ↓
ConsistencyReport 保存到 .test_reports/
```

---

## 三、Wiki→源码映射策略

### 3.1 映射规则

| Wiki 页面类型 | 映射方式 | 示例 |
|--------------|---------|------|
| `extracted/parameters/*.md` | 参数名 → `module_parameter/*.cpp` | `ecutwfc.md` → `input_parameter.cpp` |
| `extracted/modules/*.md` | 模块名 → `source/module_xxx/` | `abacus-module-elecstate.md` → `source/module_elecstate/` |
| `extracted/source-refs/*.md` | 直接引用 → 源码路径 | `abacus-source-input-parameter-h.md` → `input_parameter.h` |
| `inferred/*.md` | 关键词匹配 → 相关模块 | `dfpt/*.md` → `module_cell`, `module_elecstate` |
| `guides/*.md` | 置信度标注 → 相关参数/模块 | 编译指南 → `module_io` |
| `cases/*.md` | 案例 → 相关源码路径 | 案例 → 参数注册 |

### 3.2 映射实现

```python
# tests/helpers/wiki_source_matcher.py

class WikiSourceMatcher:
    PARAM_TO_SOURCE = {
        "ecutwfc": "source/module_parameter/input_parameter.cpp",
        "scf_nmax": "source/module_parameter/input_parameter.cpp",
        "mixing_beta": "source/module_io/read_input_item_elec_stru.cpp",
        "symmetry": "source/module_io/read_input_item_system.cpp",
        # ...
    }
    
    MODULE_TO_SOURCE = {
        "elecstate": "source/module_elecstate/",
        "esolver": "source/module_esolver/",
        "hamilt": "source/module_hamilt/",
        "hsolver": "source/module_hsolver/",
        "cell": "source/module_cell/",
        # ...
    }
    
    KEYWORD_TO_MODULES = {
        "dfpt": ["module_cell", "module_elecstate"],
        "phonon": ["module_cell", "module_elecstate"],
        "berry": ["module_elecstate"],
        "stress": ["module_hamilt", "module_cell"],
        # ...
    }
    
    def match_wiki_to_source(self, wiki_page: Path) -> List[Path]:
        """返回 Wiki 页面相关的源码文件列表
        
        优先级：
        1. 直接引用（最精确）
        2. 参数/模块名映射（中等）
        3. 关键词匹配（模糊）
        """
        page_name = wiki_page.stem
        page_path = str(wiki_page)
        
        # 1. 检查参数文档
        if "extracted/parameters" in page_path:
            param_name = page_name
            if param_name in self.PARAM_TO_SOURCE:
                return [self.PARAM_TO_SOURCE[param_name]]
        
        # 2. 检查模块文档
        if "extracted/modules" in page_path:
            module_name = page_name.replace("abacus-module-", "")
            if module_name in self.MODULE_TO_SOURCE:
                return [self.MODULE_TO_SOURCE[module_name]]
        
        # 3. 检查 source-refs（直接引用）
        if "extracted/source-refs" in page_path:
            content = wiki_page.read_text()
            refs = self._extract_source_refs(content)
            return refs
        
        # 4. 关键词匹配
        for keyword, modules in self.KEYWORD_TO_MODULES.items():
            if keyword in page_path.lower() or keyword in page_name.lower():
                return modules
        
        return []
```

---

## 四、Agent 全量验证逻辑

### 4.1 验证流程

```python
# tests/helpers/agent_verifier.py 扩展

def verify_full(self, llm_call: Callable[[str], str]) -> ConsistencyReport:
    """全量 Wiki→Code 一致性验证"""
    
    # Step 1: 收集所有 Wiki 页面
    all_pages = self._collect_all_pages()
    
    # Step 2: 按置信度排序（EXTRACTED 优先）
    sorted_pages = self._sort_by_confidence(all_pages)
    
    # Step 3: 批量处理（避免逐条调用）
    results = []
    for page_batch in self._batch_pages(sorted_pages, batch_size=10):
        batch_result = self._verify_batch(page_batch, llm_call)
        results.extend(batch_result)
    
    # Step 4: 统计与报告
    report = ConsistencyReport.from_results(results)
    report.save_to_file(self.output_dir)
    
    return report

def _collect_all_pages(self) -> List[Path]:
    """收集所有 Wiki 页面"""
    pages = []
    for md_file in self.wiki_root.rglob("*.md"):
        if md_file.stem in ("index", "log", "knowledge-map"):
            continue
        pages.append(md_file)
    return pages

def _sort_by_confidence(self, pages: List[Path]) -> List[Path]:
    """按置信度排序：EXTRACTED > INFERRED > GUIDE"""
    extracted = []
    inferred = []
    guide = []
    
    for page in pages:
        content = page.read_text()
        if "EXTRACTED" in content:
            extracted.append(page)
        elif "INFERRED" in content:
            inferred.append(page)
        else:
            guide.append(page)
    
    return extracted + inferred + guide

def _batch_pages(self, pages: List[Path], batch_size: int) -> List[List[Path]]:
    """分批处理页面"""
    for i in range(0, len(pages), batch_size):
        yield pages[i:i + batch_size]

def _verify_batch(self, pages: List[Path], llm_call: Callable) -> List[Dict]:
    """批量验证一批页面"""
    matcher = WikiSourceMatcher()
    
    batch_prompt = self._build_batch_prompt(pages, matcher)
    response = llm_call(batch_prompt)
    
    results = self._parse_batch_response(response, pages)
    return results
```

### 4.2 批量验证 Prompt

```text
请对以下 Wiki 页面与源码内容进行一致性验证：

## Wiki 页面列表
{page_list}

## Wiki 内容
{wiki_contents}

## 相关源码内容
{source_contents}

请对每个页面判断：
1. 参数默认值是否一致？（如果有）
2. 功能描述是否与源码能力一致？
3. 引用的函数/类是否存在？
4. 计算流程描述是否正确？

输出格式（JSON数组）：
[
  {
    "page": "page_path",
    "consistency_score": 0-10,
    "issues": ["问题1", "问题2"],
    "confidence": "EXTRACTED/INFERRED/GUIDE",
    "needs_update": true/false
  }
]

只输出JSON，不要其他内容。
```

### 4.3 成本控制策略

| 策略 | 说明 | 效果 |
|------|------|------|
| 批量处理 | 每 10 页面一次 LLM 调用 | 减少 API 调用次数 |
| 缓存机制 | 相同 Wiki+源码 内容不重复验证 | 避免重复计算 |
| 增量验证 | 只验证变更部分（可选） | 降低验证范围 |
| 置信度优先 | EXTRACTED 页面优先验证 | 确保最可信内容正确 |

---

## 五、报告格式

### 5.1 输出目录

`.test_reports/`（不入 git，已在 .gitignore 配置）

### 5.2 报告文件

| 文件 | 内容 | 格式 |
|------|------|------|
| `full_consistency_report_{timestamp}.md` | 人类可读报告 | Markdown |
| `full_consistency_report_{timestamp}.json` | 程序可处理报告 | JSON |

### 5.3 Markdown 报告结构

```markdown
# Wiki→Code 全量一致性验证报告

> 时间: {timestamp}
> Raw commit: {commit_hash}
> Wiki 页面总数: {total_pages}
> Agent 版本: {agent_version}

## 统计

| 指标 | 值 |
|------|---|
| 总页面 | {total} |
| 一致 | {consistent} |
| 不一致 | {inconsistent} |
| 无法验证 | {unverifiable} |
| 平均评分 | {avg_score} |

## 不一致详情（按评分排序）

### 1. {page_path}

**置信度**: {confidence}
**评分**: {score}/10
**状态**: ❌ 不一致

**问题列表**:
- {issue_1}
- {issue_2}

**源码参考**:
- `{source_file}:{line_number}`

**建议更新**: {suggestion}

---
```

### 5.4 JSON 报告结构

```json
{
  "timestamp": "2026-04-13T10:00:00",
  "raw_commit": "abc123",
  "summary": {
    "total": 164,
    "consistent": 120,
    "inconsistent": 30,
    "unverifiable": 14,
    "avg_score": 8.2
  },
  "issues": [
    {
      "page": "wiki/extracted/parameters/ecutwfc.md",
      "confidence": "EXTRACTED",
      "score": 5,
      "issues": ["默认值不一致：Wiki=50, Code=60"],
      "source_ref": "module_parameter/input_parameter.cpp:L42",
      "suggestion": "更新默认值描述"
    }
  ]
}
```

### 5.5 报告生成实现

```python
# tests/helpers/consistency_report.py

from dataclasses import dataclass, field
from typing import List, Dict
from pathlib import Path
import json
from datetime import datetime

@dataclass
class IssueDetail:
    page: str
    confidence: str
    score: int
    issues: List[str]
    source_ref: str
    suggestion: str

@dataclass
class ConsistencyReport:
    timestamp: str
    raw_commit: str
    summary: Dict
    issues: List[IssueDetail]
    
    @classmethod
    def from_results(cls, results: List[Dict]) -> cls:
        """从验证结果生成报告"""
        total = len(results)
        consistent = sum(1 for r in results if r.get("consistency_score", 0) >= 7)
        inconsistent = sum(1 for r in results if r.get("consistency_score", 0) < 7)
        unverifiable = sum(1 for r in results if r.get("consistency_score", 0) == 0)
        avg_score = sum(r.get("consistency_score", 0) for r in results) / total if total > 0 else 0
        
        issues = [
            IssueDetail(
                page=r["page"],
                confidence=r.get("confidence", "UNKNOWN"),
                score=r.get("consistency_score", 0),
                issues=r.get("issues", []),
                source_ref=r.get("source_ref", ""),
                suggestion=r.get("suggestion", "需人工检查"),
            )
            for r in results
            if r.get("consistency_score", 0) < 7
        ]
        
        return cls(
            timestamp=datetime.now().isoformat(),
            raw_commit="",
            summary={
                "total": total,
                "consistent": consistent,
                "inconsistent": inconsistent,
                "unverifiable": unverifiable,
                "avg_score": avg_score,
            },
            issues=issues,
        )
    
    def save_to_file(self, output_dir: Path) -> Path:
        """保存 Markdown 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = output_dir / f"full_consistency_report_{ts}.md"
        
        content = self._generate_markdown()
        output_path.write_text(content, encoding="utf-8")
        
        return output_path
    
    def save_json(self, output_dir: Path) -> Path:
        """保存 JSON 报告"""
        output_dir.mkdir(parents=True, exist_ok=True)
        ts = self.timestamp.replace(":", "-").replace(".", "-")
        output_path = output_dir / f"full_consistency_report_{ts}.json"
        
        data = {
            "timestamp": self.timestamp,
            "raw_commit": self.raw_commit,
            "summary": self.summary,
            "issues": [
                {
                    "page": i.page,
                    "confidence": i.confidence,
                    "score": i.score,
                    "issues": i.issues,
                    "source_ref": i.source_ref,
                    "suggestion": i.suggestion,
                }
                for i in self.issues
            ],
        }
        
        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        
        return output_path
    
    def _generate_markdown(self) -> str:
        """生成 Markdown 内容"""
        lines = [
            "# Wiki→Code 全量一致性验证报告",
            "",
            f"> 时间: {self.timestamp}",
            f"> Raw commit: {self.raw_commit}",
            f"> Wiki 页面总数: {self.summary['total']}",
            "",
            "## 统计",
            "",
            "| 指标 | 值 |",
            "|------|---|",
            f"| 总页面 | {self.summary['total']} |",
            f"| 一致 | {self.summary['consistent']} |",
            f"| 不一致 | {self.summary['inconsistent']} |",
            f"| 无法验证 | {self.summary['unverifiable']} |",
            f"| 平均评分 | {self.summary['avg_score']:.1f} |",
            "",
            "## 不一致详情（按评分排序）",
            "",
        ]
        
        sorted_issues = sorted(self.issues, key=lambda x: x.score)
        
        for i, issue in enumerate(sorted_issues, 1):
            lines.extend([
                f"### {i}. {issue.page}",
                "",
                f"**置信度**: {issue.confidence}",
                f"**评分**: {issue.score}/10",
                f"**状态**: ❌ 不一致",
                "",
                "**问题列表**:",
                "",
            ])
            for issue_text in issue.issues:
                lines.append(f"- {issue_text}")
            
            lines.extend([
                "",
                f"**源码参考**: `{issue.source_ref}`",
                "",
                f"**建议更新**: {issue.suggestion}",
                "",
                "---",
                "",
            ])
        
        return "\n".join(lines)
```

---

## 六、触发与集成

### 6.1 触发时机

| 事件 | 触发 | 说明 |
|------|------|------|
| Raw 更新 | ✅ | `raw/abacus-source` 有新 commit |
| 每周巡检 | ✅ | 定时全量检查 |
| 手动触发 | ✅ | 用户主动运行 |

### 6.2 CI 集成

```yaml
# .github/workflows/wiki-ci.yml 扩展

jobs:
  drift-check:
    if: contains(github.event.head_commit.message, 'raw update') || github.event_name == 'schedule'
    outputs:
      has_drift: ${{ steps.detect.outputs.has_drift }}
    steps:
      - name: Detect drift
        id: detect
        run: |
          python3 tests/helpers/source_change_detector.py
          echo "has_drift=$(cat .test_reports/drift_detected.txt)" >> $GITHUB_OUTPUT

  full-consistency-check:
    needs: drift-check
    if: needs.drift-check.outputs.has_drift == 'true'
    steps:
      - name: Run full Wiki→Code verification
        run: |
          python3 tests/run_full_consistency.py \
            --llm-provider agent_builtin \
            --output .test_reports/
      
      - name: Upload report
        uses: actions/upload-artifact@v4
        with:
          name: consistency-report
          path: .test_reports/full_consistency_report_*.md
```

### 6.3 本地运行

```bash
# 手动触发全量验证
python3 tests/run_full_consistency.py \
  --llm-provider agent_builtin \
  --pages wiki/ \
  --raw raw/abacus-source \
  --output .test_reports/

# 查看报告
cat .test_reports/full_consistency_report_*.md

# 查看 JSON 报告（程序化处理）
python3 -m json.tool .test_reports/full_consistency_report_*.json
```

### 6.4 入口脚本

```python
# tests/run_full_consistency.py

import argparse
from pathlib import Path
from tests.helpers.agent_verifier import create_full_verifier
from tests.helpers.wiki_source_matcher import WikiSourceMatcher
from tests.helpers.consistency_report import ConsistencyReport

def get_llm_call(provider: str):
    """获取 LLM 调用函数"""
    if provider == "agent_builtin":
        # Agent 内置 LLM，由 Agent 环境提供
        raise NotImplementedError("Agent 环境需提供 llm_call 函数")
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")

def main():
    parser = argparse.ArgumentParser(description="Wiki→Code 全量一致性验证")
    parser.add_argument("--pages", default="wiki/", help="Wiki 目录")
    parser.add_argument("--raw", default="raw/abacus-source", help="Raw 源码目录")
    parser.add_argument("--output", default=".test_reports/", help="报告输出目录")
    parser.add_argument("--llm-provider", default="agent_builtin", help="LLM 提供者")
    parser.add_argument("--batch-size", type=int, default=10, help="批量处理大小")
    
    args = parser.parse_args()
    
    print(f"Wiki→Code 全量一致性验证")
    print(f"  Wiki: {args.pages}")
    print(f"  Raw: {args.raw}")
    print(f"  Output: {args.output}")
    
    # 创建验证器
    verifier = create_full_verifier(
        wiki_root=args.pages,
        raw_root=args.raw,
        llm_call=get_llm_call(args.llm_provider),
        batch_size=args.batch_size,
    )
    
    # 运行全量验证
    report = verifier.verify_full()
    
    # 保存报告
    md_path = report.save_to_file(Path(args.output))
    json_path = report.save_json(Path(args.output))
    
    # 输出摘要
    print(f"\n验证完成:")
    print(f"  总页面: {report.summary['total']}")
    print(f"  一致: {report.summary['consistent']}")
    print(f"  不一致: {report.summary['inconsistent']}")
    print(f"  平均评分: {report.summary['avg_score']:.1f}")
    print(f"\n报告已保存:")
    print(f"  Markdown: {md_path}")
    print(f"  JSON: {json_path}")

if __name__ == "__main__":
    main()
```

---

## 七、文件结构

### 7.1 新增文件

| 文件 | 说明 |
|------|------|
| `tests/helpers/wiki_source_matcher.py` | Wiki→源码映射器 |
| `tests/helpers/source_change_detector.py` | 源码变更检测器 |
| `tests/helpers/consistency_report.py` | 全量一致性报告结构 |
| `tests/run_full_consistency.py` | 全量验证入口脚本 |

### 7.2 修改文件

| 文件 | 修改内容 |
|------|---------|
| `tests/helpers/agent_verifier.py` | 增加 `verify_full()`, `_batch_pages()`, `_verify_batch()` |
| `.github/workflows/wiki-ci.yml` | 增加全量验证触发 job |

### 7.3 完整结构

```
tests/
├── helpers/
│   ├── wiki_source_matcher.py    # 新增
│   │   └── WikiSourceMatcher
│   │       ├── PARAM_TO_SOURCE
│   │       ├── MODULE_TO_SOURCE
│   │       ├── KEYWORD_TO_MODULES
│   │       └── match_wiki_to_source()
│   │
│   ├── source_change_detector.py  # 新增
│   │   └── SourceChangeDetector
│   │       ├── detect_changes()
│   │       ├── get_changed_modules()
│   │       └── get_changed_params()
│   │
│   ├── consistency_report.py      # 新增
│   │   └── ConsistencyReport
│   │       ├── from_results()
│   │       ├── save_to_file()
│   │       ├── save_json()
│   │       └── _generate_markdown()
│   │
│   └── agent_verifier.py          # 修改
│       └── AgentKnowledgeVerifier
│           ├── verify()           # 现有
│           ├── verify_full()      # 新增
│           ├── _collect_all_pages()     # 新增
│           ├── _sort_by_confidence()    # 新增
│           ├── _batch_pages()           # 新增
│           ├── _verify_batch()          # 新增
│           └── _build_batch_prompt()    # 新增
│
└── run_full_consistency.py        # 新增
    └── main()
        ├── parse_args()
        ├── get_llm_call()
        ├── create_full_verifier()
        ├── verify_full()
        └── save_report()
```

---

## 八、实施计划

| Phase | 任务 | 预计时间 | 依赖 |
|-------|------|---------|------|
| Phase 1 | Wiki→源码映射器 | 1-2 天 | 无 |
| Phase 2 | 全量验证逻辑扩展 | 2-3 天 | Phase 1 |
| Phase 3 | 报告生成与保存 | 1 天 | Phase 2 |
| Phase 4 | CI 集成与测试 | 1-2 天 | Phase 3 |
| Phase 5 | 端到端测试与文档 | 1 天 | Phase 4 |

**总计**：5-8 天

---

## 九、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| 全量验证成本高 | Agent LLM 调用次数多 | 批量处理 + 缓存机制 |
| Wiki→源码映射不准 | 误报/漏报 | 多级映射策略 + 人工校验 |
| Agent 判断不准确 | 误判 | 人工 review 报告 |
| 源码变更检测延迟 | 触发不及时 | git hook + 定时巡检 |

---

## 十、总结

### 10.1 核心设计

| 要点 | 说明 |
|------|------|
| 扩展 L5 | 在现有 `agent_verifier.py` 增加全量检测模式 |
| Wiki→源码映射 | 多级映射：直接引用 > 参数/模块名 > 关键词匹配 |
| 批量验证 | 每 10 页面一次 LLM 调用，控制成本 |
| 报告输出 | Markdown + JSON，保存到 `.test_reports/` |
| 人工处理 | 生成报告，不阻塞 CI |

### 10.2 下一步

1. Phase 1: 实现 `WikiSourceMatcher` 映射器
2. Phase 2: 扩展 `AgentKnowledgeVerifier.verify_full()`
3. Phase 3: 实现 `ConsistencyReport` 报告结构
4. Phase 4: CI 集成与测试
5. Phase 5: 端到端验证与文档更新

---

*文档版本: v1.0*  
*更新日期: 2026-04-13*  
*下一步: 基于 Phase 1 开始实施*