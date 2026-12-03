"""The report-number audit must catch a planted mismatch, not just print "no mismatch".

"No mismatch" is worthless unless the checker would have failed on a wrong number - the same trap as a
sealed-manifest verify that reports success over zero files. Each test plants one error and requires it to
be found, then confirms the clean copy passes.
"""
import importlib
import json
import os
import pathlib

import pytest


@pytest.fixture()
def audit(tmp_path, monkeypatch):
    res, ana = tmp_path / "res", tmp_path / "ana"
    (res / "stage5").mkdir(parents=True)
    (res / "stage2").mkdir(parents=True)
    ana.mkdir()
    json.dump({"rows": [{"run": "s5_A_s0", "label": "A-style", "seen": 0.452,
                         "seen_vs_C0": {"diff": 0.312, "ci95": [0.255, 0.368], "se": 0.029}}]},
              open(res / "stage5" / "screen_summary.json", "w"))
    json.dump({"primary": {"04_E3C1 - 01_C0": {"diff": 0.0709, "holm_lower": 0.0398}}},
              open(res / "stage2" / "primary_endpoint.json", "w"))
    json.dump({"signal_content_effective": {"h1b_holm_lower": 0.0634, "met": True, "e1shuffle_seeds": [1, 2]}},
              open(res / "stage2" / "secondary_endpoint.json", "w"))
    (ana / "STAGE5_REPORT.md").write_text(
        "## 2. Full wave-1 screen\n\n"
        "| arm | kind | valid_seen | vs C0 [95% CI] |\n|---|---|---|---|\n"
        "| B3 A-style | baseline | .452 | **+.312 [+.255, +.368]** |\n\n")
    (ana / "STAGE2_REPORT.md").write_text(
        "## 1. Primary endpoint (sealed)\n\n"
        "| arm | seed 1 |\n|---|---|\n| C0 | .119 |\n\n"
        "| hypothesis | diff | Holm lower bound |\n|---|---|---|\n"
        "| **H1a** E3·C1 - C0 | **+.071** | **+.040** |\n\n"
        "The rule is met; H1b Holm lower bound +.063.\n")
    (ana / "FINAL_REPORT.md").write_text("## Headline 2\n\n| | hypothesis | diff | Holm lower bound |\n"
                                         "|---|---|---|---|\n| H1a | E3·C1 - C0 | +.071 | +.040 |\n\n")
    monkeypatch.setenv("FX_RESULTS_DIR", str(res))
    monkeypatch.setenv("FX_ANALYSIS_DIR", str(ana))
    import analysis.audit_report_numbers as a
    return importlib.reload(a), ana


def test_clean_reports_pass(audit, capsys):
    a, _ = audit
    a.main()
    out = capsys.readouterr().out
    assert "no mismatch" in out
    assert "1 of 1 rows matched" in out          # it really did compare the screen row
    assert "1 hypothesis row(s) checked" in out  # and really did compare H1a


def test_a_wrong_screen_number_is_caught(audit, capsys):
    a, ana = audit
    p = ana / "STAGE5_REPORT.md"
    p.write_text(p.read_text().replace("| .452 |", "| .999 |"))
    with pytest.raises(SystemExit):
        a.main()
    assert "valid_seen cell" in capsys.readouterr().out


def test_a_wrong_hypothesis_diff_is_caught(audit, capsys):
    a, ana = audit
    p = ana / "STAGE2_REPORT.md"
    p.write_text(p.read_text().replace("**+.071**", "**+.171**"))
    with pytest.raises(SystemExit):
        a.main()
    assert "has no diff" in capsys.readouterr().out


def test_a_missing_holm_bound_is_caught(audit, capsys):
    a, ana = audit
    p = ana / "STAGE2_REPORT.md"
    p.write_text(p.read_text().replace("| **+.040** |", "| — |"))
    with pytest.raises(SystemExit):
        a.main()
    assert "Holm lower bound" in capsys.readouterr().out


def test_a_bound_absent_from_the_signal_content_text_is_caught(audit, capsys):
    a, ana = audit
    p = ana / "STAGE2_REPORT.md"
    p.write_text(p.read_text().replace("+.063", "+.999"))
    with pytest.raises(SystemExit):
        a.main()
    assert "appears nowhere in the report" in capsys.readouterr().out


def test_prose_mentioning_a_tag_is_not_treated_as_a_hypothesis_row(audit, capsys):
    """A row describing the rule in prose mentions H1b; counting it as the H1b row produced a false
    mismatch before the label match was tightened."""
    a, ana = audit
    p = ana / "FINAL_REPORT.md"
    p.write_text(p.read_text().replace(
        "| H1a | E3·C1 - C0 | +.071 | +.040 |\n",
        "| H1a | E3·C1 - C0 | +.071 | +.040 |\n| — | \"signal content\" (H1b and vs E1~shuffle) | bounds +.063 and +.040 | |\n"))
    a.main()
    assert "no mismatch" in capsys.readouterr().out


def test_an_indented_table_is_found(audit, capsys):
    """Q3's beta table sits inside a bullet list and is therefore indented. The parser tested for a line
    starting with "|", so it found nothing and the whole check was skipped - a silent pass, which is the
    failure mode this module exists to avoid."""
    a, ana = audit
    p = ana / "FINAL_REPORT.md"
    p.write_text(p.read_text() + "\n## Q3. beta\n\n- sweep, valid_seen vs C0:\n\n"
                 "  | β | valid_seen − C0 [95% CI] |\n  |---|---|\n  | .25 | +.071 [+.046, +.096] |\n\n")
    import json as _j
    (ana / "site").mkdir(exist_ok=True)
    _j.dump({"s1_vs_c0": {"seen": {"s1_04_E3C1": {"diff": 0.0709, "ci": [0.046, 0.096]}}}},
            open(ana / "site" / "data.json", "w"))
    a.main()
    out = capsys.readouterr().out
    assert "stage3 beta sweep: 1 of 4 rows checked" in out
    assert "no mismatch" in out


def test_a_wrong_number_in_the_indented_table_is_caught(audit, capsys):
    a, ana = audit
    p = ana / "FINAL_REPORT.md"
    p.write_text(p.read_text() + "\n## Q3. beta\n\n- sweep, valid_seen vs C0:\n\n"
                 "  | β | valid_seen − C0 [95% CI] |\n  |---|---|\n  | .25 | +.999 [+.046, +.096] |\n\n")
    import json as _j
    (ana / "site").mkdir(exist_ok=True)
    _j.dump({"s1_vs_c0": {"seen": {"s1_04_E3C1": {"diff": 0.0709, "ci": [0.046, 0.096]}}}},
            open(ana / "site" / "data.json", "w"))
    with pytest.raises(SystemExit):
        a.main()
    assert "lacks diff" in capsys.readouterr().out


def test_stage0_q1_numbers_are_checked_and_a_wrong_one_is_caught(audit, capsys):
    """Q1's offline evidence. Stage 0 data is final, so the risk is an edit to the report, not drift in the
    data - which is why the check compares at the 2 decimals the report actually quotes."""
    import json as _j
    a, ana = audit
    s0 = ana.parent / "res" / "stage0"
    s0.mkdir(parents=True, exist_ok=True)
    _j.dump({"estimators": {"E3": {"partial_corr_given_outcome": 0.556, "allfail_rank_tau": 0.752},
                            "E2": {"partial_corr_given_outcome": 0.264},
                            "E6": {"partial_corr_given_outcome": 0.138}}}, open(s0 / "audit_q15.json", "w"))
    p = ana / "FINAL_REPORT.md"
    p.write_text(p.read_text() + "\n## Q1\n\nE3 .56, E2 .26, E6 .14, all-fail tau .75.\n")
    a.main()
    out = capsys.readouterr().out
    assert "stage0 Q1: 4 offline" in out and "no mismatch" in out
    p.write_text(p.read_text().replace("E3 .56", "E3 .99"))
    with pytest.raises(SystemExit):
        a.main()
    assert "E3 partial correlation" in capsys.readouterr().out


def test_stage1_table_is_checked_and_a_wrong_dev_cell_is_caught(audit, capsys):
    """Stage 1's dev table selected the Stage 2 arms, so a wrong cell there would mean the pre-registered
    confirmation ran on the wrong arms. It is the most consequential table in the study."""
    import json as _j
    a, ana = audit
    (ana / "site").mkdir(exist_ok=True)
    _j.dump({"s1": [{"id": "04_E3C1", "dev10": 0.141, "dev20": 0.164, "dev30": 0.156}]},
            open(ana / "site" / "data.json", "w"))
    (ana / "STAGE1_REPORT.md").write_text(
        "## 1. Dev results and selection\n\n"
        "| ID | Arm | dev@10 | dev@20 | dev@30 |\n|---|---|---|---|---|\n"
        "| S1-04 | E3·C1(.25) | .141 | .164 | .156 |\n\n")
    a.main()
    out = capsys.readouterr().out
    assert "stage1 screen: 1 of 1 rows checked across 3 dev columns" in out and "no mismatch" in out
    p = ana / "STAGE1_REPORT.md"
    p.write_text(p.read_text().replace("| .164 |", "| .999 |"))
    with pytest.raises(SystemExit):
        a.main()
    assert "dev20" in capsys.readouterr().out


def _stage5_endpoint(ana, res, diff_in_report="+1.42"):
    """A synthetic unseal output plus the report row that quotes it."""
    json.dump({"comparisons": {"s5_N4_C1L - C0": {
        "diff": 1.42, "ci95": [-0.31, 3.15], "holm_lower": -0.55,
        "seed_level": [{"seed": 1, "diff": 2.0}, {"seed": 2, "diff": 0.8}],
        "beneficial": False, "seed_dependent": False, "claim": "null"}}},
        open(res / "stage5" / "primary_endpoint.json", "w"))
    (ana / "STAGE5_ENDPOINT.md").write_text(
        "## 1. Primary endpoint\n\n| comparison | diff | 95% CI | Holm lb | claim |\n|---|---|---|---|---|\n"
        f"| **s5_N4_C1L** - C0 | {diff_in_report} | [-0.31, +3.15] | -0.55 | null |\n\n")


def test_stage5_endpoint_numbers_are_checked_against_the_unseal_json(audit, capsys):
    """Written before the unseal exists, so it is built without knowing the answers."""
    a, ana = audit
    _stage5_endpoint(ana, pathlib.Path(os.environ["FX_RESULTS_DIR"]))
    a.main()
    out = capsys.readouterr().out
    assert "no mismatch" in out
    assert "stage5 endpoint: 4 number(s) checked" in out


def test_a_mistyped_endpoint_number_is_caught(audit, capsys):
    a, ana = audit
    _stage5_endpoint(ana, pathlib.Path(os.environ["FX_RESULTS_DIR"]), diff_in_report="+1.24")
    with pytest.raises(SystemExit):
        a.main()
    out = capsys.readouterr().out
    assert "diff is +1.420 in primary_endpoint.json" in out


def test_the_endpoint_check_says_skip_before_the_unseal(audit, capsys):
    a, _ = audit
    a.main()
    assert "skip stage5 endpoint" in capsys.readouterr().out
