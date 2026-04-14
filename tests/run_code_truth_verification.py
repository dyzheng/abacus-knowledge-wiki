#!/usr/bin/env python3
"""代码真相 vs Wiki 冲突验证入口脚本

从源码提取参数真相，与现有 Wiki 页面比对，生成冲突报告。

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


def extract_wiki_params(wiki_root: Path) -> dict:
    """从 Wiki 页面提取参数默认值"""
    params = {}

    for md_file in wiki_root.rglob("*.md"):
        if md_file.stem in ("index", "log", "knowledge-map"):
            continue

        content = md_file.read_text(encoding="utf-8", errors="ignore")
        # 提取默认值
        default_match = re.search(r'\*\*默认值\*\*\s*\|\s*(.+?)\s*\|', content)
        if default_match:
            params[md_file.stem] = default_match.group(1).strip()

    return params


def main():
    parser = argparse.ArgumentParser(description="代码真相 vs Wiki 冲突验证")
    parser.add_argument("--wiki", default="wiki/", help="Wiki 根目录")
    parser.add_argument("--raw", default="raw/abacus-source", help="ABACUS 源码目录")
    parser.add_argument("--output", default=".test_reports/", help="报告输出目录")

    args = parser.parse_args()

    wiki_root = Path(args.wiki)
    raw_root = Path(args.raw)
    output_dir = Path(args.output)

    print("=" * 60)
    print("代码真相 vs Wiki 冲突验证")
    print("=" * 60)
    print(f"  Wiki:  {wiki_root}")
    print(f"  Raw:   {raw_root}")
    print(f"  Output: {output_dir}")
    print()

    from tests.helpers.code_truth_extractor import CodeTruthExtractor
    from tests.helpers.conflict_detector import ConflictDetector
    from tests.helpers.conflict_report import ConflictReport

    # 1. 从源码提取真相
    extractor = CodeTruthExtractor()
    code_params_raw = extractor.extract_all(raw_root)
    code_params = {name: param.default_value for name, param in code_params_raw.items()}
    print(f"代码真相提取: {len(code_params)} 个参数")

    # 2. 从 Wiki 提取参数值
    wiki_params = extract_wiki_params(wiki_root)
    print(f"Wiki 参数提取: {len(wiki_params)} 个参数")
    print()

    # 3. 检测冲突
    detector = ConflictDetector()
    conflicts = detector.detect_all(code_params, wiki_params)
    print(f"冲突检测: {len(conflicts)} 条")

    # 统计
    code_wins = sum(1 for c in conflicts if c.resolution == "code_wins")
    wiki_supplement = sum(1 for c in conflicts if c.resolution == "wiki_supplement")
    manual_review = sum(1 for c in conflicts if c.resolution == "manual_review")
    consistent = len(wiki_params) - code_wins - manual_review

    print(f"  默认值冲突: {code_wins}")
    print(f"  Wiki 需补充: {wiki_supplement}")
    print(f"  需人工审核: {manual_review}")
    print(f"  一致: {consistent}")
    print()

    # 4. 生成报告
    report = ConflictReport.from_conflicts(conflicts)
    md_path = report.save_to_file(output_dir)
    json_path = report.save_json(output_dir)

    print(f"报告已保存 (点击或复制路径打开):")
    print(f"  Markdown: {md_path}")
    print(f"  JSON:     {json_path}")

    # 5. 输出冲突摘要
    if code_wins > 0:
        print(f"\n默认值冲突（以代码为准）:")
        for c in conflicts:
            if c.conflict_type == "default_value":
                print(f"  ❌ {c.param_name}: Wiki={c.wiki_value}, Code={c.code_value}")

    if wiki_supplement > 0:
        print(f"\n代码有但 Wiki 未记录（前 20 个）:")
        for c in conflicts[:20]:
            if c.conflict_type == "param_not_in_wiki":
                print(f"  + {c.param_name}: {c.code_value}")

    if manual_review > 0:
        print(f"\nWiki 有但代码未找到:")
        for c in conflicts:
            if c.conflict_type == "wiki_only":
                print(f"  ? {c.param_name}: Wiki={c.wiki_value}")

    print()
    print("=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
