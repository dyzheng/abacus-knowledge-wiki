# 方案C：代码为真相源 + PDF增量补充设计

> 版本: v1.0  
> 日期: 2026-04-14  
> 状态: 设计文档，待实现

---

## 一、背景与问题

### 1.1 现状

```
PDF 文档 (固定版本)  → 提取 → wiki/inferred/ + wiki/guides/ (59+49=108页)
                                  ↓ 与代码不一致
代码 AST (持续更新)  → 提取 → wiki/extracted/ (28页)
```

**问题**：PDF 和代码可能对同一参数有不同描述（默认值、功能、行为），Wiki 采信了哪个版本不清楚。

### 1.2 方案C 核心原则

```
代码 AST 提取 → Wiki/extracted/ (真相源，置信度 1.0)
                  ↑
PDF 文档提取 → 补充说明注入 (置信度 0.7-0.9，标注来源)
                  ↓
            如果冲突 → 以代码为准，PDF 差异记入冲突报告
            如果补充 → 标注"PDF补充说明"，增加知识维度
```

**为什么以代码为真相源：**
1. 代码是可执行的、确定的
2. PDF 可能基于旧版本，可能翻译/理解有误
3. 代码持续更新，PDF 固定版本
4. Wiki 目标是帮助理解当前代码行为

---

## 二、架构设计

### 2.1 知识提取流程

```
┌─────────────────┐     ┌──────────────────┐
│  代码 AST 提取   │     │  PDF 文档提取     │
│  (已实现)       │     │  (已实现)        │
└───────┬─────────┘     └───────┬──────────┘
        │                       │
        ▼                       ▼
┌─────────────────┐     ┌──────────────────┐
│ wiki/extracted/ │     │ wiki/inferred/   │
│ wiki/guides/    │     │ wiki/cases/      │
│ (真相源)        │     │ (补充知识)       │
└───────┬─────────┘     └───────┬──────────┘
        │                       │
        │    ┌──────────────┐   │
        └───►│ 知识融合引擎  │◄──┘
             │ (新增)       │
             └──────┬───────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ 融合后的 Wiki 页面     │
        │ - 真相: 代码提取       │
        │ - 补充: PDF 说明       │
        │ - 冲突: 标注差异       │
        └───────────────────────┘
                    │
                    ▼
        ┌───────────────────────┐
        │ 冲突报告              │
        │ .test_reports/        │
        │ conflict_report.md    │
        └───────────────────────┘
```

### 2.2 融合规则

| 场景 | 处理方式 | 示例 |
|------|---------|------|
| 代码有参数定义，PDF 有物理意义说明 | 合并，PDF 标注"补充说明" | `ecutwfc` 默认值来自代码，物理意义来自 PDF |
| 代码和 PDF 默认值不同 | 以代码为准，标注"PDF 差异" | 代码: `ecutwfc=0`, PDF: `ecutwfc=50 Ry` |
| PDF 有额外参数，代码无 | 标注"PDF 提及，代码未找到" | 废弃参数或 PDF 错误 |
| 代码有新参数，PDF 无 | 正常提取，标注"代码新增" | 新版本添加的参数 |
| PDF 描述功能，代码未实现 | 标注"PDF 提及，代码未实现" | 计划中功能 |

### 2.3 Wiki 页面结构（融合后）

```markdown
# ecutwfc

> 置信度: EXTRACTED (真相源: 代码)

## 参数规格

| 属性 | 值 | 来源 |
|------|---|------|
| 默认值 | 0 | ✅ 代码: `source_io/module_parameter/input_parameter.h` |
| 必需 | 是 | ✅ 代码: 输入校验逻辑 |
| 单位 | Ry | ✅ 代码: 注释 |

## 物理意义

> 📖 PDF 补充说明: `_ABACUS_Developer_V0p2.pdf` Ch 2.3

截断能控制平面波基组的精度。较高的 ecutwfc 值意味着更精确但更耗时的计算...

## 默认值差异

> ⚠️ PDF 与代码差异:
> - PDF 建议值: 50 Ry (PW) / 100 Ry (LCAO)
> - 代码实际默认值: 0 (需用户显式指定)
> - 建议: 以代码为准，PDF 值为推荐值而非默认值

## 相关参数

- [[ecutrho]]: 通常为 ecutwfc 的 4 倍
- [[kpoints]]: 与 ecutwfc 共同决定计算精度
```

---

## 三、组件设计

### 3.1 新增组件

| 组件 | 文件 | 职责 |
|------|------|------|
| `PdfExtractor` | `tests/helpers/pdf_extractor.py` | 从 PDF 提取结构化知识 |
| `ConflictDetector` | `tests/helpers/conflict_detector.py` | 检测代码 vs PDF 冲突 |
| `KnowledgeFuser` | `tests/helpers/knowledge_fuser.py` | 融合代码+PDF 知识 |
| `conflict_report.py` | `tests/helpers/conflict_report.py` | 生成冲突报告 |

### 3.2 修改组件

| 组件 | 修改内容 |
|------|---------|
| `wiki_source_matcher.py` | 增加 PDF→Wiki 页面匹配逻辑 |
| `run_full_consistency.py` | 增加融合模式运行选项 |

### 3.3 数据流

```
1. 代码 AST 提取 (已有) → wiki/extracted/parameters/*.md
2. PDF 文本提取 (已有) → raw/docs/_ABACUS_Developer_V0p2_full.txt
3. 匹配 PDF 段落到 Wiki 页面 → 通过参数名/关键词匹配
4. 检测冲突 → ConflictDetector
5. 融合知识 → KnowledgeFuser
6. 生成冲突报告 → .test_reports/conflict_report.md
```

---

## 四、PDF→Wiki 匹配策略

### 4.1 匹配方式

| 匹配方式 | 优先级 | 说明 |
|---------|--------|------|
| 参数名精确匹配 | 1 | PDF 中提到 `ecutwfc` → Wiki `extracted/parameters/ecutwfc.md` |
| 章节标题匹配 | 2 | PDF 章节"平面波截断能" → Wiki `ecutwfc.md` |
| 关键词匹配 | 3 | PDF 段落含"截断能、平面波基组" → Wiki `ecutwfc.md` |
| 模块名匹配 | 4 | PDF 提到"module_parameter" → Wiki `extracted/modules/*.md` |

### 4.2 匹配实现

```python
# tests/helpers/pdf_extractor.py

class PdfExtractor:
    """从 PDF 全文提取结构化知识，匹配到 Wiki 页面"""
    
    # PDF 章节 → Wiki 页面映射
    PDF_CHAPTER_TO_WIKI: Dict[str, str] = {
        "平面波基组": "ecutwfc",
        "电荷密度截断": "ecutrho",
        "KS 求解器": "ks_solver",
        "混合参数": "mixing_beta",
        "自旋极化": "nspin",
        "对称性": "symmetry",
        "展宽方法": "smearing",
        "结构优化": "relax_method",
        "分子动力学": "md",
    }
    
    def extract_and_match(self, pdf_text: str, wiki_root: Path) -> List[PdfKnowledge]:
        """从 PDF 提取知识并匹配到 Wiki 页面"""
        knowledges = []
        
        # 方式1: 参数名精确匹配
        param_pattern = re.compile(r'(\w+)\s*[=:]\s*([^\n,;]+)')
        for match in param_pattern.finditer(pdf_text):
            param_name = match.group(1)
            param_value = match.group(2)
            wiki_page = self._find_wiki_page(param_name, wiki_root)
            if wiki_page:
                knowledges.append(PdfKnowledge(
                    param_name=param_name,
                    value=param_value,
                    source=self._get_source_context(match, pdf_text),
                    wiki_page=wiki_page,
                ))
        
        # 方式2: 章节标题匹配
        for chapter, wiki_name in self.PDF_CHAPTER_TO_WIKI.items():
            if chapter in pdf_text:
                wiki_page = self._find_wiki_page(wiki_name, wiki_root)
                if wiki_page:
                    knowledges.append(PdfKnowledge(
                        param_name=wiki_name,
                        value=None,
                        source=self._extract_chapter_content(chapter, pdf_text),
                        wiki_page=wiki_page,
                    ))
        
        return knowledges
```

---

## 五、冲突检测

### 5.1 冲突类型

| 类型 | 检测方式 | 处理 |
|------|---------|------|
| 默认值冲突 | PDF 值 ≠ 代码值 | 以代码为准，记录冲突 |
| 功能描述冲突 | PDF 描述 ≠ 代码能力 | 以代码为准，记录冲突 |
| 参数不存在 | PDF 提及，代码无 | 记录"代码未找到" |
| 新参数 | 代码有，PDF 无 | 正常提取，标注"代码新增" |

### 5.2 冲突报告格式

```markdown
# PDF vs 代码 冲突报告

> 时间: 2026-04-14
> PDF: _ABACUS_Developer_V0p2.pdf
> 代码: raw/abacus-source (commit: xxx)

## 统计

| 指标 | 值 |
|------|---|
| 总匹配 | 50 |
| 一致 | 35 |
| 冲突 | 10 |
| 代码新增 | 5 |

## 冲突详情

### 1. ecutwfc

- **PDF 值**: 50 Ry (PW) / 100 Ry (LCAO)
- **代码值**: 0
- **来源**: `_ABACUS_Developer_V0p2.pdf` Ch 2.3
- **代码来源**: `source_io/module_parameter/input_parameter.h`
- **处理**: ✅ 以代码为准，PDF 值为推荐值
- **建议**: 在 Wiki 中标注"推荐值"而非"默认值"

### 2. relax_cg_thr

- **PDF 值**: 0.1
- **代码值**: 0.5 (注释 `// default is 0.5`)
- **来源**: `_ABACUS_Developer_V0p2.pdf` Ch 2.4
- **代码来源**: `source_relax/ions_move_cg.cpp`
- **处理**: ✅ 以代码为准
```

---

## 六、实施计划

| Phase | 任务 | 预计时间 |
|-------|------|---------|
| Phase 1 | PdfExtractor 实现 | 1-2 天 |
| Phase 2 | ConflictDetector 实现 | 1 天 |
| Phase 3 | KnowledgeFuser 实现 | 1-2 天 |
| Phase 4 | 冲突报告生成 | 1 天 |
| Phase 5 | 集成测试与文档 | 1 天 |

**总计**：5-7 天

---

## 七、文件结构

```
tests/helpers/
├── pdf_extractor.py          # 新增: PDF 知识提取
├── conflict_detector.py      # 新增: 冲突检测
├── knowledge_fuser.py        # 新增: 知识融合
├── conflict_report.py        # 新增: 冲突报告
├── wiki_source_matcher.py    # 修改: 增加 PDF 匹配
└── consistency_report.py     # 已有: 一致性报告

.test_reports/
├── conflict_report.md        # PDF vs 代码冲突
└── full_consistency_report_*.md  # Wiki vs 代码一致性
```

---

*文档版本: v1.0*  
*更新日期: 2026-04-14*  
*下一步: 基于 Phase 1 开始实施*