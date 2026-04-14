#!/usr/bin/env python3
"""Wiki→Code 全量一致性验证入口脚本

用法:
    python tests/run_full_consistency.py [选项]

选项:
    --pages wiki/          Wiki 根目录
    --raw raw/abacus-source  ABACUS 源码目录
    --output .test_reports/  报告输出目录
    --batch-size 10        每批处理页面数
    --llm-provider agent   LLM 提供者 (agent)
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

# Ensure project root is in Python path
_project_root = str(Path(__file__).parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="Wiki→Code 全量一致性验证",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用 Agent 内置 LLM
  python tests/run_full_consistency.py \\
    --llm-provider agent \\
    --output .test_reports/

  # 指定自定义目录
  python tests/run_full_consistency.py \\
    --pages wiki/ \\
    --raw raw/abacus-source \\
    --batch-size 5
        """,
    )
    parser.add_argument(
        "--pages",
        default="wiki/",
        help="Wiki 根目录 (默认: wiki/)",
    )
    parser.add_argument(
        "--raw",
        default="raw/abacus-source",
        help="ABACUS 源码目录 (默认: raw/abacus-source)",
    )
    parser.add_argument(
        "--output",
        default=".test_reports/",
        help="报告输出目录 (默认: .test_reports/)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10,
        help="每批处理页面数 (默认: 10)",
    )
    parser.add_argument(
        "--llm-provider",
        choices=["agent"],
        default="agent",
        help="LLM 提供者 (默认: agent)",
    )

    args = parser.parse_args()

    wiki_root = Path(args.pages)
    raw_root = Path(args.raw)
    output_dir = Path(args.output)

    print("=" * 60)
    print("Wiki→Code 全量一致性验证")
    print("=" * 60)
    print(f"  Wiki:     {wiki_root}")
    print(f"  Raw:      {raw_root}")
    print(f"  Output:   {output_dir}")
    print(f"  Batch:    {args.batch_size}")
    print(f"  Provider: {args.llm_provider}")
    print()

    if not wiki_root.exists():
        print(f"ERROR: Wiki 目录不存在: {wiki_root}")
        sys.exit(1)

    if not raw_root.exists():
        print(f"WARNING: Raw 目录不存在: {raw_root}")
        print("  将跳过源码内容比对，仅收集 Wiki 页面")

    from tests.helpers.agent_verifier import AgentKnowledgeVerifier

    print(f"收集 Wiki 页面...")
    verifier = AgentKnowledgeVerifier(
        wiki_root=wiki_root,
        raw_root=raw_root,
        llm_call=lambda x: "[]",
    )
    pages = verifier._collect_all_pages()
    print(f"  找到 {len(pages)} 个页面")
    print()

    if args.llm_provider == "agent":
        print("Agent 模式: 需要实际的 LLM 调用函数")
        print("  此脚本设计为在 Agent 环境中调用")
        print()
        print("  示例用法（在 Agent 中）:")
        print("    from tests.helpers.agent_verifier import AgentKnowledgeVerifier")
        print("    verifier = AgentKnowledgeVerifier(")
        print("        wiki_root=Path('wiki'),")
        print("        raw_root=Path('raw/abacus-source'),")
        print("        llm_call=my_llm_function,")
        print("    )")
        print("    report = verifier.verify_full(llm_call=my_llm_function)")
        print()
        print("  运行 dry-run 模式（仅收集页面，不调用 LLM）...")

        print(
            f"  EXTRACTED: {len([p for p in pages if 'extracted' in str(p).lower()])} 页面"
        )
        print(
            f"  INFERRED:  {len([p for p in pages if 'inferred' in str(p).lower()])} 页面"
        )
        print(
            f"  GUIDE:     {len([p for p in pages if 'guides' in str(p).lower()])} 页面"
        )

        from tests.helpers.consistency_report import ConsistencyReport

        report = ConsistencyReport(
            timestamp=datetime.now().isoformat(),
            raw_commit="",
            summary={
                "total": len(pages),
                "consistent": 0,
                "inconsistent": 0,
                "unverifiable": len(pages),
                "avg_score": 0.0,
            },
            issues=[],
        )
        report.raw_commit = "dry-run"

        md_path = report.save_to_file(output_dir)
        json_path = report.save_json(output_dir)

        print(f"\n报告已保存 (点击或复制路径打开):")
        print(f"  Markdown: {md_path}")
        print(f"  JSON:     {json_path}")
        print()
        print("提示: 在 Agent 环境中传入实际的 llm_call 函数以进行完整验证")
    else:
        print(f"ERROR: 不支持的 LLM 提供者: {args.llm_provider}")
        sys.exit(1)

    print()
    print("=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
