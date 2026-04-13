"""Agent L5 知识一致性验证器。

验证逻辑：
1. 抽样 - 优先 EXTRACTED 置信度页面
2. 批量比对 - 快速扫描，粗粒度评分
3. 深度比对 - 低分项目详细分析
4. 生成报告 - 统计 + 详情 + 建议
"""

import json
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Tuple
from enum import Enum


class ConfidenceLevel(Enum):
    EXTRACTED = "EXTRACTED"
    INFERRED = "INFERRED"
    AMBIGUOUS = "AMBIGUOUS"


@dataclass
class ThresholdConfig:
    """按置信度分级的阈值配置"""

    extracted_min: int = 9  # EXTRACTED 类最低分
    inferred_min: int = 7  # INFERRED 类最低分
    ambiguous_min: int = 5  # AMBIGUOUS 类最低分

    def get_threshold(self, confidence: str) -> int:
        if confidence == "EXTRACTED":
            return self.extracted_min
        elif confidence == "INFERRED":
            return self.inferred_min
        else:
            return self.ambiguous_min


@dataclass
class Claim:
    """待验证的断言"""

    text: str
    confidence: str
    source_page: Path
    source_section: str
    claim_type: str  # "parameter" | "module" | "document"


@dataclass
class RawSource:
    """Raw 层来源信息"""

    file_path: Path
    content: str
    source_type: str  # "source_code" | "document" | "paper"


@dataclass
class BatchResult:
    """批量比对结果"""

    claim: Claim
    raw_source: RawSource
    preliminary_score: int
    preliminary_judgment: str  # "consistent" | "mostly_consistent" | "inconsistent"
    brief_note: str


@dataclass
class DeepResult:
    """深度比对结果"""

    claim: Claim
    raw_source: RawSource
    final_score: int
    passed: bool
    threshold: int
    differences: List[str]
    possible_reason: str
    fix_suggestion: str


@dataclass
class VerificationReport:
    """验证报告"""

    total_sampled: int
    passed_count: int
    failed_count: int
    pass_rate: float
    avg_score: float
    failed_items: List[DeepResult]
    passed_items: List[BatchResult]
    timestamp: str

    def save_to_file(self, output_dir: Path, filename: str = None) -> Path:
        """保存报告到临时文件夹

        Args:
            output_dir: 输出目录（建议使用 .test_reports/）
            filename: 文件名（默认: verification_report_{timestamp}.md）

        Returns:
            保存的文件路径
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        if filename is None:
            ts = self.timestamp.replace(":", "-").replace(".", "-")
            filename = f"verification_report_{ts}.md"

        output_path = output_dir / filename

        verifier = AgentKnowledgeVerifier(
            wiki_root=Path("wiki"),
            raw_root=Path("raw"),
            llm_call=lambda x: "",
        )

        report_content = verifier.generate_report_markdown(self)
        output_path.write_text(report_content, encoding="utf-8")

        return output_path

    def save_json(self, output_dir: Path, filename: str = None) -> Path:
        """保存 JSON 格式报告（便于程序化处理）"""
        output_dir.mkdir(parents=True, exist_ok=True)

        if filename is None:
            ts = self.timestamp.replace(":", "-").replace(".", "-")
            filename = f"verification_report_{ts}.json"

        output_path = output_dir / filename

        data = {
            "timestamp": self.timestamp,
            "total_sampled": self.total_sampled,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "pass_rate": self.pass_rate,
            "avg_score": self.avg_score,
            "failed_items": [
                {
                    "page": str(item.claim.source_page),
                    "claim": item.claim.text,
                    "confidence": item.claim.confidence,
                    "score": item.final_score,
                    "threshold": item.threshold,
                    "passed": item.passed,
                    "differences": item.differences,
                    "reason": item.possible_reason,
                    "suggestion": item.fix_suggestion,
                }
                for item in self.failed_items
            ],
        }

        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        return output_path


class AgentKnowledgeVerifier:
    """Agent 知识一致性验证器

    用于在 agent 环境中验证 Wiki 与 Raw 的知识一致性。
    使用 agent 内置 LLM 进行比对，无需配置 API key。
    """

    CLAIM_PATTERN = re.compile(
        r"([^。\n]{10,100})\s*\((EXTRACTED|INFERRED|AMBIGUOUS)(?:,\s*[\d.]+)?\)"
    )

    PARAM_PATTERN = re.compile(r"(默认值|范围|类型|单位)[:：]\s*([^\n]+)")

    MODULE_DESC_PATTERN = re.compile(r"(功能|用途|说明)[:：]\s*([^\n]+)")

    def __init__(
        self,
        wiki_root: Path,
        raw_root: Path,
        llm_call: Callable[[str], str],
        thresholds: ThresholdConfig = None,
        sample_size: int = 15,
    ):
        self.wiki_root = wiki_root
        self.raw_root = raw_root
        self.llm_call = llm_call
        self.thresholds = thresholds or ThresholdConfig()
        self.sample_size = sample_size

    def extract_claims_from_wiki(self, md_file: Path) -> List[Claim]:
        """从 Wiki 页面提取断言"""
        claims = []
        content = md_file.read_text(encoding="utf-8")

        for match in self.CLAIM_PATTERN.finditer(content):
            claim_text = match.group(1).strip()
            confidence = match.group(2)

            # 判断断言类型
            claim_type = self._classify_claim(claim_text, md_file)

            # 提取所在章节
            section = self._extract_section(content, match.start())

            claims.append(
                Claim(
                    text=claim_text,
                    confidence=confidence,
                    source_page=md_file,
                    source_section=section,
                    claim_type=claim_type,
                )
            )

        return claims

    def _classify_claim(self, claim_text: str, file_path: Path) -> str:
        """分类断言类型"""
        if "concepts/parameters" in str(file_path):
            return "parameter"
        elif "sources" in str(file_path):
            if "module" in str(file_path):
                return "module"
            return "document"
        else:
            return "other"

    def _extract_section(self, content: str, position: int) -> str:
        """提取断言所在的章节标题"""
        lines_before = content[:position].split("\n")
        for line in reversed(lines_before):
            if line.startswith("##"):
                return line.strip("# ").strip()
        return "unknown"

    def find_raw_source(self, claim: Claim) -> Optional[RawSource]:
        """定位 Raw 层来源"""
        if claim.claim_type == "parameter":
            # 参数定义：查找 module_parameter
            param_dir = self.raw_root / "abacus-source" / "source" / "module_parameter"
            if param_dir.exists():
                for cpp_file in param_dir.rglob("*.cpp"):
                    content = cpp_file.read_text(encoding="utf-8", errors="ignore")
                    if claim.text.split()[0] in content:  # 参数名在代码中
                        return RawSource(
                            file_path=cpp_file,
                            content=content,
                            source_type="source_code",
                        )

        elif claim.claim_type == "module":
            # 模块描述：查找对应源码目录
            module_name = claim.source_page.stem.replace("abacus-module-", "")
            source_dir = self.raw_root / "abacus-source" / "source"

            # 尝试多种路径
            candidates = [
                source_dir / f"module_{module_name}",
                source_dir / f"source_{module_name}",
                source_dir / f"source_{module_name.replace('_', '')}",
            ]

            for candidate in candidates:
                if candidate.exists():
                    # 收集该目录的关键文件内容
                    combined_content = ""
                    for f in candidate.rglob("*.h"):
                        combined_content += f.read_text(
                            encoding="utf-8", errors="ignore"
                        )[:2000]
                    return RawSource(
                        file_path=candidate,
                        content=combined_content,
                        source_type="source_code",
                    )

        return None

    def sample_pages(self) -> List[Path]:
        """抽样页面 - 优先 EXTRACTED"""
        all_pages = []
        extracted_pages = []
        inferred_pages = []

        for md_file in self.wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue

            claims = self.extract_claims_from_wiki(md_file)
            if claims:
                all_pages.append(md_file)

                # 按置信度分类
                has_extracted = any(c.confidence == "EXTRACTED" for c in claims)
                if has_extracted:
                    extracted_pages.append(md_file)
                else:
                    inferred_pages.append(md_file)

        # 优先 EXTRACTED 页面
        import random

        sampled = []

        if extracted_pages:
            n_extracted = min(len(extracted_pages), int(self.sample_size * 0.7))
            sampled.extend(random.sample(extracted_pages, n_extracted))

        remaining = self.sample_size - len(sampled)
        if inferred_pages and remaining > 0:
            n_inferred = min(len(inferred_pages), remaining)
            sampled.extend(random.sample(inferred_pages, n_inferred))

        return sampled

    def batch_compare(self, claims: List[Claim]) -> List[BatchResult]:
        """批量比对 - 快速扫描"""
        results = []

        wiki_claims_text = "\n".join(
            [
                f'- "{c.text}" ({c.confidence}) [{c.claim_type}]'
                for c in claims[:10]  # 最多10条
            ]
        )

        raw_sources_text = ""
        for claim in claims[:10]:
            source = self.find_raw_source(claim)
            if source:
                raw_sources_text += f"\n来源[{claim.claim_type}]: {source.file_path}\n"
                raw_sources_text += f"内容片段: {source.content[:500]}\n"
            else:
                raw_sources_text += f"\n来源[{claim.claim_type}]: 未找到\n"

        prompt = f"""请对以下 Wiki 断言与 Raw 来源进行快速一致性比对：

Wiki 断言：
{wiki_claims_text}

Raw 来源：
{raw_sources_text}

请对每个断言给出：
1. 评分 (0-10分)
2. 初步判断：一致 / 基本一致 / 不一致
3. 简要说明（一句话）

输出格式（JSON数组）：
[
  {"claim": "断言内容", "score": 8, "judgment": "基本一致", "note": "简要说明"},
  ...
]

只输出JSON，不要其他内容。"""

        try:
            response = self.llm_call(prompt)
            # 解析 JSON
            json_match = re.search(r"\[.*\]", response, re.DOTALL)
            if json_match:
                batch_scores = json.loads(json_match.group())

                for i, claim in enumerate(claims[:10]):
                    if i < len(batch_scores):
                        item = batch_scores[i]
                        source = self.find_raw_source(claim)
                        results.append(
                            BatchResult(
                                claim=claim,
                                raw_source=source
                                or RawSource(Path("not_found"), "", "unknown"),
                                preliminary_score=item.get("score", 0),
                                preliminary_judgment=item.get("judgment", "未知"),
                                brief_note=item.get("note", ""),
                            )
                        )
        except Exception as e:
            # 如果批量比对失败，逐条处理
            for claim in claims[:10]:
                results.append(
                    BatchResult(
                        claim=claim,
                        raw_source=self.find_raw_source(claim)
                        or RawSource(Path("not_found"), "", "unknown"),
                        preliminary_score=0,
                        preliminary_judgment="比对失败",
                        brief_note=str(e),
                    )
                )

        return results

    def deep_compare(self, batch_result: BatchResult) -> DeepResult:
        """深度比对 - 详细分析低分项目"""
        claim = batch_result.claim
        source = batch_result.raw_source

        threshold = self.thresholds.get_threshold(claim.confidence)

        wiki_content = claim.source_page.read_text(encoding="utf-8")
        wiki_section = self._extract_section_content(wiki_content, claim.source_section)

        prompt = f"""以下断言评分低于阈值，请详细分析不一致原因：

断言："{claim.text}"
置信度：{claim.confidence}
阈值：{threshold}分

Wiki 内容（相关段落）：
{wiki_section[:1000]}

Raw 来源内容：
{source.content[:1000] if source.content else "未找到来源"}

请输出：
1. 具体差异点（逐项列出，最多5条）
2. 可能原因（Wiki过时？理解偏差？来源缺失？）
3. 修复建议（具体如何修改）
4. 最终评分 (0-10)

输出格式（JSON）：
{
            "differences": ["差异1", "差异2"],
  "reason": "可能原因",
  "suggestion": "修复建议",
  "final_score": 7
}

只输出JSON。"""

        try:
            response = self.llm_call(prompt)
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())

                final_score = analysis.get(
                    "final_score", batch_result.preliminary_score
                )
                passed = final_score >= threshold

                return DeepResult(
                    claim=claim,
                    raw_source=source,
                    final_score=final_score,
                    passed=passed,
                    threshold=threshold,
                    differences=analysis.get("differences", []),
                    possible_reason=analysis.get("reason", ""),
                    fix_suggestion=analysis.get("suggestion", ""),
                )
        except Exception as e:
            return DeepResult(
                claim=claim,
                raw_source=source,
                final_score=batch_result.preliminary_score,
                passed=batch_result.preliminary_score >= threshold,
                threshold=threshold,
                differences=[f"分析失败: {e}"],
                possible_reason="未知",
                fix_suggestion="需人工检查",
            )

        return DeepResult(
            claim=claim,
            raw_source=source,
            final_score=batch_result.preliminary_score,
            passed=False,
            threshold=threshold,
            differences=["未能获取详细分析"],
            possible_reason="未知",
            fix_suggestion="需人工检查",
        )

    def _extract_section_content(self, content: str, section: str) -> str:
        """提取特定章节的内容"""
        lines = content.split("\n")
        section_content = []
        in_section = False

        for line in lines:
            if line.startswith("##"):
                if in_section:
                    break
                if section in line:
                    in_section = True
            elif in_section:
                section_content.append(line)

        return "\n".join(section_content)

    def verify(self) -> VerificationReport:
        """执行完整验证流程"""
        from datetime import datetime

        # Step 1: 抽样
        sampled_pages = self.sample_pages()

        # Step 2: 提取断言
        all_claims = []
        for page in sampled_pages:
            claims = self.extract_claims_from_wiki(page)
            all_claims.extend(claims)

        # Step 3: 批量比对
        batch_results = self.batch_compare(all_claims)

        # Step 4: 深度比对低分项
        deep_results = []
        passed_batch = []

        for batch in batch_results:
            threshold = self.thresholds.get_threshold(batch.claim.confidence)

            if batch.preliminary_score < threshold:
                deep = self.deep_compare(batch)
                deep_results.append(deep)
            else:
                passed_batch.append(batch)

        # Step 5: 统计
        total = len(batch_results)
        passed = sum(1 for d in deep_results if d.passed) + len(passed_batch)
        failed = total - passed

        avg_score = (
            sum(b.preliminary_score for b in batch_results) / total if total > 0 else 0
        )

        return VerificationReport(
            total_sampled=total,
            passed_count=passed,
            failed_count=failed,
            pass_rate=passed / total if total > 0 else 1.0,
            avg_score=avg_score,
            failed_items=deep_results,
            passed_items=passed_batch,
            timestamp=datetime.now().isoformat(),
        )

    # === 全量验证方法 ===

    def _collect_all_pages(self) -> List[Path]:
        """收集所有 Wiki 页面

        Returns:
            所有 .md 文件路径列表（排除 index, log, knowledge-map）
        """
        pages = []
        for md_file in self.wiki_root.rglob("*.md"):
            if md_file.stem in ("index", "log", "knowledge-map"):
                continue
            pages.append(md_file)
        return pages

    def _sort_by_confidence(self, pages: List[Path]) -> List[Path]:
        """按置信度排序：EXTRACTED > INFERRED > GUIDE

        Args:
            pages: Wiki 页面列表

        Returns:
            按置信度排序后的页面列表
        """
        extracted = []
        inferred = []
        guide = []

        for page in pages:
            try:
                content = page.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                guide.append(page)
                continue

            if "EXTRACTED" in content:
                extracted.append(page)
            elif "INFERRED" in content:
                inferred.append(page)
            else:
                guide.append(page)

        return extracted + inferred + guide

    def _batch_pages(self, pages: List[Path], batch_size: int = 10) -> List[List[Path]]:
        """分批处理页面

        Args:
            pages: Wiki 页面列表
            batch_size: 每批页面数

        Returns:
            分批后的页面列表
        """
        batches = []
        for i in range(0, len(pages), batch_size):
            batches.append(pages[i : i + batch_size])
        return batches

    def _build_batch_prompt(self, pages: List[Path], matcher=None) -> str:
        """构建批量验证 prompt

        Args:
            pages: 一批 Wiki 页面
            matcher: WikiSourceMatcher 实例（可选）

        Returns:
            用于 LLM 验证的 prompt 字符串
        """
        if matcher is None:
            from tests.helpers.wiki_source_matcher import WikiSourceMatcher

            matcher = WikiSourceMatcher()

        page_list = "\n".join([f"- {p}" for p in pages])

        wiki_contents = ""
        source_contents = ""

        for page in pages:
            try:
                content = page.read_text(encoding="utf-8", errors="ignore")
                wiki_contents += f"\n## Wiki: {page}\n{content[:2000]}\n"
            except Exception:
                wiki_contents += f"\n## Wiki: {page}\n[无法读取]\n"

            sources = matcher.match_wiki_to_source(page, self.raw_root)
            for src in sources[:3]:
                try:
                    src_content = src.read_text(encoding="utf-8", errors="ignore")
                    if src.suffix in (".cpp", ".h"):
                        keywords = [page.stem]
                        matched_lines = []
                        for line in src_content.split("\n"):
                            if any(kw.lower() in line.lower() for kw in keywords):
                                matched_lines.append(line)
                        if matched_lines:
                            snippet = "\n".join(matched_lines[:50])
                        else:
                            snippet = src_content[:2000]
                    else:
                        snippet = src_content[:2000]
                    source_contents += f"\n## Source: {src}\n{snippet}\n"
                except Exception:
                    source_contents += f"\n## Source: {src}\n[无法读取]\n"

        prompt = f"""请对以下 Wiki 页面与源码内容进行一致性验证：

## Wiki 页面列表
{page_list}

## Wiki 内容
{wiki_contents}

## 相关源码内容
{source_contents}

请对每个页面判断：
1. 参数默认值是否与源码一致？（如果有）
2. 功能描述是否与源码实际能力一致？
3. 引用的函数/类/模块是否存在？
4. 计算流程描述是否正确？

输出格式（JSON数组）：
[
  {{
    "page": "page_path",
    "consistency_score": 0-10,
    "issues": ["问题1", "问题2"],
    "confidence": "EXTRACTED/INFERRED/GUIDE",
    "needs_update": true/false
  }}
]

只输出JSON，不要其他内容。"""
        return prompt

    def _parse_batch_response(self, response: str, pages: List[Path]) -> List[Dict]:
        """解析 LLM 批量验证响应

        Args:
            response: LLM 响应字符串
            pages: 验证的页面列表

        Returns:
            验证结果列表
        """
        json_match = re.search(r"\[.*\]", response, re.DOTALL)
        if not json_match:
            return [
                {
                    "page": str(p),
                    "consistency_score": 0,
                    "issues": ["无法解析 LLM 响应"],
                    "confidence": self._get_page_confidence(p),
                }
                for p in pages
            ]

        try:
            results = json.loads(json_match.group())
            for r in results:
                r.setdefault("consistency_score", 0)
                r.setdefault("issues", [])
                r.setdefault("confidence", "UNKNOWN")
                r.setdefault("source_ref", "")
            return results
        except json.JSONDecodeError:
            return [
                {
                    "page": str(p),
                    "consistency_score": 0,
                    "issues": ["JSON 解析失败"],
                    "confidence": self._get_page_confidence(p),
                }
                for p in pages
            ]

    def _get_page_confidence(self, page: Path) -> str:
        """获取 Wiki 页面的置信度"""
        try:
            content = page.read_text(encoding="utf-8", errors="ignore")
            if "EXTRACTED" in content:
                return "EXTRACTED"
            elif "INFERRED" in content:
                return "INFERRED"
            else:
                return "GUIDE"
        except Exception:
            return "UNKNOWN"

    def verify_full(
        self,
        llm_call: Callable[[str], str],
        batch_size: int = 10,
        raw_commit: str = "",
    ) -> "ConsistencyReport":
        """全量 Wiki→Code 一致性验证

        Args:
            llm_call: LLM 调用函数
            batch_size: 每批处理的页面数
            raw_commit: Raw 源码 commit hash（可选）

        Returns:
            ConsistencyReport 验证报告
        """
        from tests.helpers.consistency_report import ConsistencyReport
        from tests.helpers.wiki_source_matcher import WikiSourceMatcher

        all_pages = self._collect_all_pages()
        sorted_pages = self._sort_by_confidence(all_pages)
        matcher = WikiSourceMatcher()

        all_results = []
        for page_batch in self._batch_pages(sorted_pages, batch_size=batch_size):
            prompt = self._build_batch_prompt(page_batch, matcher)
            response = llm_call(prompt)
            results = self._parse_batch_response(response, page_batch)
            all_results.extend(results)

        report = ConsistencyReport.from_results(all_results)
        report.raw_commit = raw_commit

        return report

    def generate_report_markdown(self, report: VerificationReport) -> str:
        """生成 Markdown 格式报告"""
        lines = [
            "# L5 知识一致性验证报告",
            "",
            f"> 时间: {report.timestamp}",
            "",
            "## 统计",
            "",
            f"| 指标 | 值 |",
            f"|------|-----|",
            f"| 总抽样 | {report.total_sampled} |",
            f"| 通过 | {report.passed_count} |",
            f"| 不通过 | {report.failed_count} |",
            f"| 通过率 | {report.pass_rate:.1%} |",
            f"| 平均评分 | {report.avg_score:.1f} |",
            "",
            "## 不一致详情",
            "",
        ]

        for i, item in enumerate(report.failed_items, 1):
            claim = item.claim
            lines.extend(
                [
                    f"### {i}. {claim.source_page.relative_to(self.wiki_root)}",
                    "",
                    f"**断言**: {claim.text}",
                    "",
                    f"- 置信度: {claim.confidence}",
                    f"- 评分: {item.final_score}",
                    f"- 阈值: {item.threshold}",
                    f"- 状态: ❌ 不通过",
                    "",
                    "**差异点**:",
                    "",
                ]
            )
            for diff in item.differences:
                lines.append(f"- {diff}")

            lines.extend(
                [
                    "",
                    f"**可能原因**: {item.possible_reason}",
                    "",
                    f"**修复建议**: {item.fix_suggestion}",
                    "",
                    "---",
                    "",
                ]
            )

        return "\n".join(lines)


def create_agent_verifier(
    wiki_root: str = "wiki",
    raw_root: str = "raw",
    llm_call: Callable[[str], str] = None,
    extracted_threshold: int = 9,
    inferred_threshold: int = 7,
    sample_size: int = 15,
) -> AgentKnowledgeVerifier:
    """创建 Agent 验证器

    Args:
        wiki_root: Wiki 根目录
        raw_root: Raw 根目录
        llm_call: Agent 的 LLM 调用函数
        extracted_threshold: EXTRACTED 类最低分阈值
        inferred_threshold: INFERRED 类最低分阈值
        sample_size: 抽样数量

    Returns:
        AgentKnowledgeVerifier 实例

    Example:
        verifier = create_agent_verifier(llm_call=my_agent_llm)
        report = verifier.verify()

        # 保存报告到临时文件夹
        report.save_to_file(Path(".test_reports"))
        report.save_json(Path(".test_reports"))
    """
    thresholds = ThresholdConfig(
        extracted_min=extracted_threshold,
        inferred_min=inferred_threshold,
    )

    return AgentKnowledgeVerifier(
        wiki_root=Path(wiki_root),
        raw_root=Path(raw_root),
        llm_call=llm_call,
        thresholds=thresholds,
        sample_size=sample_size,
    )


TEST_REPORTS_DIR = Path(".test_reports")


def get_test_reports_dir(project_root: Path = None) -> Path:
    """获取测试报告输出目录

    Args:
        project_root: 项目根目录（默认当前目录）

    Returns:
        .test_reports 目录路径

    Note:
        此目录不加入 git（已在 .gitignore 中配置）
    """
    if project_root is None:
        project_root = Path.cwd()
    return project_root / ".test_reports"


def run_and_save_report(
    llm_call: Callable[[str], str],
    wiki_root: str = "wiki",
    raw_root: str = "raw",
    output_dir: Path = None,
    extracted_threshold: int = 9,
    inferred_threshold: int = 7,
    sample_size: int = 15,
) -> Tuple[VerificationReport, Path, Path]:
    """运行验证并保存报告

    Args:
        llm_call: Agent 的 LLM 调用函数
        wiki_root: Wiki 目录
        raw_root: Raw 目录
        output_dir: 报告输出目录（默认 .test_reports/）
        extracted_threshold: EXTRACTED 阈值
        inferred_threshold: INFERRED 阈值
        sample_size: 抽样数量

    Returns:
        (report, md_path, json_path)

    Example:
        report, md_path, json_path = run_and_save_report(
            llm_call=my_agent_llm
        )
        print(f"报告已保存: {md_path}")
    """
    verifier = create_agent_verifier(
        wiki_root=wiki_root,
        raw_root=raw_root,
        llm_call=llm_call,
        extracted_threshold=extracted_threshold,
        inferred_threshold=inferred_threshold,
        sample_size=sample_size,
    )

    report = verifier.verify()

    if output_dir is None:
        output_dir = get_test_reports_dir()

    md_path = report.save_to_file(output_dir)
    json_path = report.save_json(output_dir)

    return report, md_path, json_path
