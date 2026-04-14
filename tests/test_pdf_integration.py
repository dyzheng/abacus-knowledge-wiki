"""代码真相 vs Wiki 集成测试

测试 CodeTruthExtractor, ConflictDetector, ConflictReport 的集成。
"""

import pytest
import json
from pathlib import Path
from tests.helpers.code_truth_extractor import CodeTruthExtractor
from tests.helpers.conflict_detector import ConflictDetector, Conflict
from tests.helpers.conflict_report import ConflictReport


class TestCodeTruthExtractor:
    """代码真相提取测试"""

    @pytest.fixture
    def extractor(self):
        return CodeTruthExtractor()

    def test_extract_from_real_source(self, extractor):
        """从实际源码提取参数"""
        raw_root = Path("raw/abacus-source")
        if not raw_root.exists():
            pytest.skip("raw/abacus-source not available")

        params = extractor.extract_all(raw_root)

        assert len(params) > 100
        assert "ecutwfc" in params
        assert params["ecutwfc"].default_value == "0"
        assert params["basis_type"].default_value == '"pw"'
        assert params["nspin"].default_value == "1"

    def test_param_type_inference(self, extractor):
        """参数类型推断"""
        assert extractor._infer_type("0") == "double"
        assert extractor._infer_type("true") == "bool"
        assert extractor._infer_type('"scf"') == "string"
        assert extractor._infer_type("{}") == "vector"


class TestConflictDetector:
    """冲突检测测试"""

    @pytest.fixture
    def detector(self):
        return ConflictDetector()

    def test_default_value_conflict(self, detector):
        """默认值冲突检测"""
        code_params = {"ecutwfc": "0"}
        wiki_params = {"ecutwfc": "50 Ry"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 1
        assert conflicts[0].param_name == "ecutwfc"
        assert conflicts[0].conflict_type == "default_value"
        assert conflicts[0].code_value == "0"
        assert conflicts[0].wiki_value == "50 Ry"
        assert conflicts[0].resolution == "code_wins"

    def test_no_conflict_same_values(self, detector):
        """值相同无冲突"""
        code_params = {"mixing_beta": "0.8"}
        wiki_params = {"mixing_beta": "0.8"}

        conflicts = detector.detect_all(code_params, wiki_params)
        assert len(conflicts) == 0

    def test_param_not_in_wiki(self, detector):
        """代码有参数，Wiki 无"""
        code_params = {"new_param": "value"}
        wiki_params = {}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 1
        assert conflicts[0].conflict_type == "param_not_in_wiki"
        assert conflicts[0].resolution == "wiki_supplement"

    def test_wiki_only(self, detector):
        """Wiki 有参数，代码无"""
        code_params = {}
        wiki_params = {"old_param": "value"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 1
        assert conflicts[0].conflict_type == "wiki_only"
        assert conflicts[0].resolution == "manual_review"


class TestConflictReport:
    """冲突报告测试"""

    def test_report_generation(self, tmp_path):
        """生成冲突报告"""
        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
            Conflict("relax_cg_thr", "default_value", "0.5", "0.1", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)

        assert report.summary["total"] == 2
        assert report.summary["conflicts"] == 2
        assert report.summary["code_wins"] == 2

    def test_save_markdown(self, tmp_path):
        """保存 Markdown 报告"""
        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)
        md_path = report.save_to_file(tmp_path)

        assert md_path.exists()
        content = md_path.read_text()
        assert "代码真相 vs Wiki 冲突报告" in content
        assert "ecutwfc" in content
        assert "50 Ry" in content

    def test_save_json(self, tmp_path):
        """保存 JSON 报告"""
        conflicts = [
            Conflict("ecutwfc", "default_value", "0", "50 Ry", "code_wins"),
        ]

        report = ConflictReport.from_conflicts(conflicts)
        json_path = report.save_json(tmp_path)

        data = json.loads(json_path.read_text())
        assert data["summary"]["total"] == 1
        assert len(data["conflicts"]) == 1


class TestCodeTruthIntegration:
    """代码真相集成测试"""

    def test_cli_help(self):
        """CLI 帮助信息"""
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "tests/run_code_truth_verification.py", "--help"],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "--wiki" in result.stdout
        assert "--raw" in result.stdout

    def test_full_run(self, tmp_path):
        """完整运行验证"""
        import subprocess
        import sys

        result = subprocess.run(
            [
                sys.executable,
                "tests/run_code_truth_verification.py",
                "--wiki", "wiki/",
                "--raw", "raw/abacus-source",
                "--output", str(tmp_path),
            ],
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent.parent),
        )
        assert result.returncode == 0
        assert "冲突检测" in result.stdout

        # 检查报告已生成
        reports = list(tmp_path.glob("code_truth_report_*.json"))
        assert len(reports) > 0
