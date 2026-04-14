#!/usr/bin/env python3
"""代码为真相源 + PDF 增量补充验证入口脚本

用法:
    python tests/run_code_truth_verification.py [选项]
"""

import sys
from pathlib import Path

# Ensure project root is in Python path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import argparse
import re
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="代码为真相源 + PDF 增量补充验证")
    parser.add_argument("--wiki", default="wiki/", help="Wiki 根目录")
    parser.add_argument(
        "--pdf",
        default="raw/docs/_ABACUS_Developer_V0p2_full.txt",
        help="PDF 全文提取文本",
    )
    parser.add_argument("--output", default=".test_reports/", help="报告输出目录")
    parser.add_argument("--dry-run", action="store_true", help="仅收集，不写入")

    args = parser.parse_args()

    wiki_root = Path(args.wiki)
    pdf_file = Path(args.pdf)
    output_dir = Path(args.output)

    print("=" * 60)
    print("代码为真相源 + PDF 增量补充验证")
    print("=" * 60)
    print(f"  Wiki:   {wiki_root}")
    print(f"  PDF:    {pdf_file}")
    print(f"  Output: {output_dir}")
    print()

    from tests.helpers.pdf_extractor import PdfExtractor
    from tests.helpers.conflict_detector import ConflictDetector
    from tests.helpers.conflict_report import ConflictReport

    # 加载 PDF 文本
    if not pdf_file.exists():
        print(f"WARNING: PDF 文本文件不存在: {pdf_file}")
        pdf_text = ""
    else:
        pdf_text = pdf_file.read_text(encoding="utf-8", errors="ignore")
        print(f"PDF 文本加载: {len(pdf_text)} 字符")

    # 提取 PDF 知识并匹配
    extractor = PdfExtractor()
    pdf_knowledges = extractor.extract_and_match(pdf_text, wiki_root)
    print(f"PDF 知识匹配: {len(pdf_knowledges)} 条")

    # 检测冲突
    detector = ConflictDetector()
    all_conflicts = []
    for knowledge in pdf_knowledges:
        # 从 Wiki 页面提取代码值
        code_value = None
        if knowledge.wiki_page.exists():
            content = knowledge.wiki_page.read_text(encoding="utf-8", errors="ignore")
            # 简单提取：查找"默认值"或"值"
            val_match = re.search(r"(?:默认值|值)\s*[:：]\s*(.+)", content)
            if val_match:
                code_value = val_match.group(1).strip()

        conflicts = detector.detect(knowledge.param_name, code_value, knowledge.value)
        all_conflicts.extend(conflicts)

    print(f"冲突检测: {len(all_conflicts)} 条")

    # 生成报告
    if not args.dry_run and all_conflicts:
        report = ConflictReport.from_conflicts(all_conflicts)
        md_path = report.save_to_file(output_dir)
        json_path = report.save_json(output_dir)

        print(f"\n报告已保存 (点击或复制路径打开):")
        print(f"  Markdown: {md_path}")
        print(f"  JSON:     {json_path}")

    # 输出摘要
    if all_conflicts:
        print(f"\n冲突摘要:")
        for conflict in all_conflicts:
            print(
                f"  ❌ {conflict.param_name}: PDF={conflict.pdf_value}, Code={conflict.code_value}"
            )
    else:
        print(f"\n✅ 无冲突发现")

    print()
    print("=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
