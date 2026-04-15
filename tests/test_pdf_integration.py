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

    def test_extract_defaults_from_real_source(self, extractor):
        """提取完整默认值信息（含条件默认值）"""
        raw_root = Path("raw/abacus-source")
        if not raw_root.exists():
            pytest.skip("raw/abacus-source not available")

        defaults = extractor.extract_defaults(raw_root)

        assert len(defaults) > 100
        assert "ecutwfc" in defaults
        assert defaults["ecutwfc"].initial == "0"
        # ecutwfc has conditional defaults: 50 for PW, 100 for LCAO
        assert len(defaults["ecutwfc"].conditions) > 0
        assert "50" in defaults["ecutwfc"].actual

        assert "mixing_beta" in defaults
        assert defaults["mixing_beta"].initial == "-1.0"
        # mixing_beta has conditional defaults: 0.8 for nspin=1, 0.4 for nspin=2/4
        assert "0.8" in defaults["mixing_beta"].actual

        assert "relax_cg_thr" in defaults
        assert defaults["relax_cg_thr"].initial == "0.5"
        # relax_cg_thr has no conditional override
        assert defaults["relax_cg_thr"].actual == "0.5"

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

    def test_code_default_info_conflict(self, detector):
        """CodeDefaultInfo 对象冲突检测"""
        from tests.helpers.code_truth_extractor import CodeDefaultInfo

        code_params = {
            "ecutwfc": CodeDefaultInfo(
                name="ecutwfc", initial="0", actual="50 (PW) / 100 (LCAO)"
            )
        }
        wiki_params = {"ecutwfc": "50 Ry"}

        conflicts = detector.detect_all(code_params, wiki_params)

        # Wiki value 50 matches one of the conditional values, so no conflict
        assert len(conflicts) == 0

    def test_code_default_info_no_match(self, detector):
        """CodeDefaultInfo 不匹配 Wiki 值"""
        from tests.helpers.code_truth_extractor import CodeDefaultInfo

        code_params = {
            "relax_cg_thr": CodeDefaultInfo(
                name="relax_cg_thr", initial="0.5", actual="0.5"
            )
        }
        wiki_params = {"relax_cg_thr": "0.1"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 1
        assert conflicts[0].param_name == "relax_cg_thr"
        assert conflicts[0].conflict_type == "default_value"
        assert conflicts[0].code_value == "0.5"

    def test_conditional_defaults_ecutwfc_no_conflict(self, detector):
        """ecutwfc: Wiki条件描述与代码条件描述一致 → 无冲突"""
        code_params = {"ecutwfc": "50 (PW) / 100 (LCAO)"}
        wiki_params = {"ecutwfc": "50 Ry（PW基组）/ 100 Ry（LCAO基组）"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 0

    def test_conditional_defaults_mixing_beta_no_conflict(self, detector):
        """mixing_beta: Wiki说"自动"，代码有条件值 → 无冲突"""
        code_params = {"mixing_beta": "0.8 (nspin == 1) / 0.4 (nspin == 2)"}
        wiki_params = {"mixing_beta": "自动（见下表）"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 0

    def test_concrete_values_differ_relax_cg_thr_conflict(self, detector):
        """relax_cg_thr: 两者都是具体值且不同 → 冲突"""
        code_params = {"relax_cg_thr": "0.5"}
        wiki_params = {"relax_cg_thr": "0.1"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 1
        assert conflicts[0].param_name == "relax_cg_thr"
        assert conflicts[0].conflict_type == "default_value"

    def test_same_concrete_values_no_conflict(self, detector):
        """basis_type: 两者都是具体值且相同 → 无冲突"""
        code_params = {"basis_type": "pw"}
        wiki_params = {"basis_type": "pw"}

        conflicts = detector.detect_all(code_params, wiki_params)

        assert len(conflicts) == 0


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
                "--wiki",
                "wiki/",
                "--raw",
                "raw/abacus-source",
                "--output",
                str(tmp_path),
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
