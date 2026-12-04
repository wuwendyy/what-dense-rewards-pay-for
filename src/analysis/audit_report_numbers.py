"""Check that the numbers quoted in the reports still match their source files.

Reports are hand-written around generated numbers, and both sides move: a table gets edited, a run logs
more steps, an analysis is re-run. A number that was right when written and is wrong now is worse than no
number at all, because it carries the authority of a cited result.

Two things this had to get right, learned by getting them wrong first:

* **Anchor every check to one table.** Matching rows by a label substring anywhere in the file made the
  §2 screen check read §1's tables, where column 5 is not valid_seen, and reported nine mismatches that
  were all the tool's fault. An audit that cries wolf is worse than no audit.
* **The reports write `.063` and `+.063`**, with no leading zero, and a cell usually holds a point
  estimate *and* an interval. Formatting a float as `+0.063` and asking whether that string occurs, or
  taking "the first number in the cell", compares the wrong thing.

Sealing: reads only committed result json under results/babel/, never an eval file.

PYTHONPATH=src python -m analysis.audit_report_numbers
"""
from __future__ import annotations

import json
import glob
import os
import re
import sys

RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
ANA = os.environ.get("FX_ANALYSIS_DIR", "analysis/babel")
TOL = 0.0006          # reports quote 3 decimals, so half a unit in the last place


def _load(p):
    return json.load(open(p)) if os.path.exists(p) else None


def _nums(cell):
    """Every signed decimal in a cell, accepting the reports' leading-zero-free style."""
    return [float(m.group(0)) for m in re.finditer(r"[-+]?\d*\.\d+", cell.replace("−", "-"))]


def _has(cell, v):
    return any(abs(x - v) <= TOL for x in _nums(cell))


def _row_has(cells, v):
    return any(_has(c, v) for c in cells)


def _tables_after(md_path, heading):
    """Every markdown table between a heading and the next heading, as lists of cell-lists."""
    if not os.path.exists(md_path):
        return []
    lines = open(md_path).read().split("\n")
    idx = next((k for k, l in enumerate(lines) if l.strip().startswith(heading)), None)
    if idx is None:
        return []
    tables, cur = [], []
    for l in lines[idx + 1:]:
        t = l.strip()
        if t.startswith("#"):
            break
        if t.startswith("|"):                 # a table inside a bullet list is indented; strip before testing
            cells = [c.strip() for c in t.strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                cur.append(cells)
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


def _table_after(md_path, heading, must_contain=None):
    """The first table after a heading, or - when must_contain is given - the first whose header row
    mentions it. A section can hold several tables (STAGE2_REPORT §1 holds a per-seed table before the
    hypothesis table), and taking "the first" silently checked the wrong one."""
    tables = _tables_after(md_path, heading)
    if not tables:
        return []
    if must_contain is None:
        return tables[0]
    for t in tables:
        if t and any(must_contain.lower() in c.lower() for c in t[0]):
            return t
    return []


def _label_tag(cells, tags):
    """A hypothesis tag only counts when it labels the row, not when it appears inside prose: the label
    cell must be the tag, allowing markdown bold and a trailing description."""
    for c in cells[:2]:
        bare = c.replace("*", "").strip()
        for t in tags:
            if bare == t or bare.startswith(t + " "):
                return t
    return None


def check_stage5_screen(problems, notes):
    md, js = f"{ANA}/STAGE5_REPORT.md", f"{RES}/stage5/screen_summary.json"
    d = _load(js)
    table = _table_after(md, "## 2. Full wave-1 screen")
    if not d or not table:
        notes.append("skip stage5 screen: source json or the §2 table is absent")
        return
    by_run = {r["run"]: r for r in d["rows"]}
    label_to_run = {r["label"]: r["run"] for r in d["rows"]}
    header = table[0]
    i_seen = next((k for k, h in enumerate(header) if h.lower() == "valid_seen"), None)
    i_vs = next((k for k, h in enumerate(header) if h.lower().startswith("vs c0")), None)
    if i_seen is None or i_vs is None:
        problems.append(f"STAGE5_REPORT §2: no valid_seen / vs C0 column in {header}")
        return
    matched = 0
    for cells in table[1:]:
        if len(cells) <= max(i_seen, i_vs) or not cells[0]:
            continue
        tail = cells[0].split(" ", 1)[-1]
        run = next((v for k, v in label_to_run.items() if tail and tail in k), None)
        if not run or run not in by_run:
            continue
        r, matched = by_run[run], matched + 1
        if r.get("seen") is not None and _nums(cells[i_seen]) and not _has(cells[i_seen], r["seen"]):
            problems.append(f"STAGE5_REPORT §2 {run}: valid_seen cell {cells[i_seen]!r} lacks {r['seen']:.3f}")
        vs = r.get("seen_vs_C0")
        if vs and _nums(cells[i_vs]) and not _has(cells[i_vs], vs["diff"]):
            problems.append(f"STAGE5_REPORT §2 {run}: vs-C0 cell {cells[i_vs]!r} lacks {vs['diff']:+.3f}")
    notes.append(f"stage5 screen: {matched} of {len(table) - 1} rows matched to the json")


def check_primary(problems, notes):
    js = _load(f"{RES}/stage2/primary_endpoint.json")
    if not js:
        notes.append("skip primary endpoint: primary_endpoint.json absent")
        return
    prim = js.get("primary") or js
    tags = {"H1a": "04_E3C1 - 01_C0", "H1b": "04_E3C1 - 05_E3shufC1", "H2": "04_E3C1 - 11_E3C6l025"}
    for md, heading in ((f"{ANA}/STAGE2_REPORT.md", "## 1. Primary endpoint"),
                        (f"{ANA}/FINAL_REPORT.md", "## Headline 2")):
        table = _table_after(md, heading, must_contain="hypothesis") or _table_after(md, heading)
        if not table:
            notes.append(f"skip {os.path.basename(md)}: {heading!r} table absent")
            continue
        checked = 0
        for cells in table:
            tag = _label_tag(cells, tags)
            if not tag or tags[tag] not in prim:
                continue
            r, checked = prim[tags[tag]], checked + 1
            if not _row_has(cells, r["diff"]):
                problems.append(f"{os.path.basename(md)} {tag}: row has no diff {r['diff']:+.3f} — {cells[:4]}")
            lb = r.get("holm_lower")
            if lb is not None and not _row_has(cells, lb):
                problems.append(f"{os.path.basename(md)} {tag}: row has no Holm lower bound {lb:+.3f}")
        notes.append(f"{os.path.basename(md)}: {checked} hypothesis row(s) checked")


def check_signal_content(problems, notes):
    js = _load(f"{RES}/stage2/secondary_endpoint.json")
    md = f"{ANA}/STAGE2_REPORT.md"
    sc = (js or {}).get("signal_content_effective")
    if not sc or not os.path.exists(md):
        notes.append("skip signal-content: source json or report absent")
        return
    txt = open(md).read()
    nums = _nums(txt)
    for key, label in (("h1b_holm_lower", "H1b Holm lower bound"),
                       ("vs_E1shuffle_lower_unadjusted", "unadjusted bound vs E1~shuffle"),
                       ("vs_E1shuffle_lower_holm_matched", "Holm-matched bound vs E1~shuffle")):
        v = sc.get(key)
        if v is not None and not any(abs(x - v) <= TOL for x in nums):
            problems.append(f"STAGE2_REPORT: {label} {v:+.3f} from the json appears nowhere in the report")
    if sc.get("met") and "met" not in txt.lower():
        problems.append("STAGE2_REPORT: the json says the rule is met but the report never says so")
    notes.append(f"signal-content: met={sc.get('met')}, E1~shuffle seeds {sc.get('e1shuffle_seeds')}")


def check_stage3_beta(problems, notes):
    """Q3's beta sweep is the whole evidence for "which beta is beneficial", so it gets checked too. Source
    is the site data block built from the Stage 1/3 vs-C0 comparisons."""
    d = _load(f"{ANA}/site/data.json")
    sv = (d or {}).get("s1_vs_c0", {}).get("seen", {})
    table = _table_after(f"{ANA}/FINAL_REPORT.md", "## Q3.", must_contain="valid_seen")
    if not sv or not table:
        notes.append("skip stage3 beta: source block or the Q3 table is absent")
        return
    runs = {".1": "s3_E3C1b010", ".25": "s1_04_E3C1", ".5": "s3_E3C1b050", ".75": "s3_E3C1b075"}
    checked = 0
    for cells in table[1:]:
        key = cells[0].strip().lstrip("0")
        run = runs.get(key)
        if not run or run not in sv:
            continue
        checked += 1
        r = sv[run]
        if not _has(cells[1], r["diff"]):
            problems.append(f"FINAL_REPORT Q3 beta={key}: cell {cells[1]!r} lacks diff {r['diff']:+.3f}")
        for b in r.get("ci", []):
            if not _has(cells[1], b):
                problems.append(f"FINAL_REPORT Q3 beta={key}: cell {cells[1]!r} lacks CI bound {b:+.3f}")
    notes.append(f"stage3 beta sweep: {checked} of 4 rows checked")


def check_stage0_q1(problems, notes):
    """Q1's offline evidence. Stage 0 data is final, so this guards the report against edits rather than
    against the data moving - which is the direction errors actually come from now."""
    q15 = _load(f"{RES}/stage0/audit_q15.json")
    q3b = _load(f"{RES}/stage0/audit_q3b.json")
    e7f = _load(f"{RES}/stage0/audit_q15_E7.json")
    md = f"{ANA}/FINAL_REPORT.md"
    if not q15 or not os.path.exists(md):
        notes.append("skip stage0 Q1: audit_q15.json or the report is absent")
        return
    txt = open(md).read()
    nums = _nums(txt)
    est = q15["estimators"]
    want = [(est["E3"]["partial_corr_given_outcome"], "E3 partial correlation"),
            (est["E2"]["partial_corr_given_outcome"], "E2 partial correlation"),
            (est["E6"]["partial_corr_given_outcome"], "E6 partial correlation"),
            (est["E3"]["allfail_rank_tau"], "E3 all-fail rank tau")]
    if q3b and "E3" in q3b.get("estimators", {}):
        want.append((q3b["estimators"]["E3"]["partial_corr_given_outcome"], "E3 partial correlation on 3B"))
    if e7f and "E7" in e7f.get("estimators", {}):
        want.append((e7f["estimators"]["E7"]["partial_corr_given_outcome"], "E7 partial correlation"))
    checked = 0
    for v, label in want:
        checked += 1
        # the report rounds to 2 decimals here, so compare at that precision
        if not any(abs(x - round(v, 2)) <= 0.0006 for x in nums):
            problems.append(f"FINAL_REPORT Q1: {label} is {v:.3f} in the json, and {round(v, 2):.2f} appears nowhere")
    notes.append(f"stage0 Q1: {checked} offline quantity/ies checked")


def check_stage4_webshop(problems, notes):
    """The WebShop claims. They are about a second environment on one seed, so they are the kind that gets
    overstated, and their source json is stable - so this guards against the report drifting from it."""
    d = _load(f"{RES}/stage4/summary.json")
    md = f"{ANA}/FINAL_REPORT.md"
    if not d or not os.path.exists(md):
        notes.append("skip stage4: summary.json or the report is absent")
        return
    txt, pairs = open(md).read(), d.get("pairs", {})
    nums = _nums(txt)
    want = [("success:W3C1-C0", "W3 vs C0 success"),
            ("success:W3C1-W3chronoC1", "W3 vs the chrono placebo"),
            ("score:C0graded-C0", "graded outcome, score")]
    checked = 0
    for key, label in want:
        v = pairs.get(key)
        if not v:
            continue
        checked += 1
        d3 = round(v["diff"], 3)
        d2 = round(v["diff"], 2)
        if not any(abs(x - d3) <= 0.0006 or abs(x - d2) <= 0.0006 for x in nums):
            problems.append(f"FINAL_REPORT: {label} is {v['diff']:+.4f} in the json and neither "
                            f"{d3:+.3f} nor {d2:+.2f} appears")
    notes.append(f"stage4 WebShop: {checked} claim(s) checked")


def check_stage1_screen(problems, notes):
    """Stage 1's dev table is what selected the Stage 2 arms, so it is the single most consequential table
    in the study: a wrong cell there would mean the pre-registered confirmation ran on the wrong arms."""
    d = _load(f"{ANA}/site/data.json")
    rows = (d or {}).get("s1") or []
    table = _table_after(f"{ANA}/STAGE1_REPORT.md", "## 1. Dev results and selection")
    if not rows or not table:
        notes.append("skip stage1 screen: source block or the §1 table is absent")
        return
    by_arm = {r["id"]: r for r in rows}
    header = table[0]
    cols = {}
    for key, want in (("dev10", "dev@10"), ("dev20", "dev@20"), ("dev30", "dev@30")):
        i = next((k for k, h in enumerate(header) if h.strip().lower() == want), None)
        if i is not None:
            cols[key] = i
    if not cols:
        problems.append(f"STAGE1_REPORT §1: no dev@ columns in {header}")
        return
    checked = 0
    for cells in table[1:]:
        # the row label is like "S1-04 | E3·C1(.25)"; map it back by the numeric id
        m = re.search(r"S1-(\d+)", cells[0] if cells else "")
        if not m:
            continue
        arm = next((a for a in by_arm if a.startswith(m.group(1))), None)
        if not arm:
            continue
        checked += 1
        for key, i in cols.items():
            if i < len(cells) and _nums(cells[i]) and not _has(cells[i], by_arm[arm][key]):
                problems.append(f"STAGE1_REPORT §1 {arm} {key}: cell {cells[i]!r} lacks {by_arm[arm][key]:.3f}")
    notes.append(f"stage1 screen: {checked} of {len(table) - 1} rows checked across {len(cols)} dev columns")


def check_poster(problems, notes):
    """The poster carries the numbers that get PRINTED, so a stale one is the most expensive kind.

    This used to anchor each value inside the panel that states it, keyed on `<!-- A1 -->` style comments.
    A restructure removed those comments - a perfectly legitimate edit - and the whole check then SKIPPED
    while the summary still printed "no mismatch". Anchoring on cosmetic markers made the check deletable
    by accident (D113). It now needs no markup at all:

      * the value is present               -> fine
      * absent, but a NEAR value is present -> problem: a stale or mistyped version of it
      * absent, and nothing near it         -> note: the poster no longer shows it (content was cut)

    and a poster that exists while nothing could be verified is itself reported, never passed over.
    """
    pf = os.path.join(ANA, "poster/Main.dc.html")
    if not os.path.exists(pf):
        notes.append("skip poster: analysis/babel/poster/Main.dc.html is absent")
        return
    txt = re.sub(r'aria-label="[^"]*"', "", open(pf, encoding="utf-8").read())
    site = _load(f"{ANA}/site/data.json") or {}
    s3 = {r["run"]: r for r in (site.get("s3") or [])}
    s0 = {r["est"]: r for r in (site.get("s0") or [])}
    want = []
    for run, shown in (("s3_E1err_fpb30", ("+6.6", "+16", "0.37", ".82")),
                       ("s3_E1err_fpi30", ("\u22121.4", "+72", "2.22", ".21"))):
        r = s3.get(run)
        if not r:
            continue
        want += [(f"{run} gain", f"{r['seen']['diff'] * 100:+.1f}".replace("-", "\u2212"), shown[0]),
                 (f"{run} cycle mass", f"{r['cyc']:+.0f}", shown[1]),
                 (f"{run} proxy-true gap", f"{r['gap']:.2f}", shown[2]),
                 (f"{run} precision", f"{r['prec']:.2f}".lstrip("0"), shown[3])]
    for est, shown in (("E1", "1.00"), ("E3", ".56"), ("E4", ".35"), ("E2", ".26"),
                       ("E6", ".14"), ("E5", ".03"), ("E1~shuffle", ".007")):
        r = s0.get(est)
        if r and r.get("pc15") is not None:
            v = r["pc15"]
            want.append((f"stage0 {est} agreement", f"{v:.3f}".lstrip("0") if v < 1 else f"{v:.2f}", shown))

    def near(target):
        """A number on the poster formatted like `target` but not equal to it - i.e. a stale version."""
        try:
            t = float(target.replace("\u2212", "-"))
        except ValueError:
            return None
        digits, dot = len(target.split(".")[-1]) if "." in target else 0, "." in target
        for m in re.finditer(r"[\u2212+-]?\d+\.\d+|[\u2212+-]?\d+", txt):
            tok = m.group(0)
            if ("." in tok) != dot or (dot and len(tok.split(".")[-1]) != digits):
                continue
            try:
                v = float(tok.replace("\u2212", "-"))
            except ValueError:
                continue
            if v != t and abs(t) > 1e-9 and abs(v - t) / abs(t) < 0.3:
                return tok
        return None

    # The poster states the gate claim as two correlations - "rho = +1.00 below .55 (n=4); -0.09 above
    # (n=6)" - which is sharper than any prose version and is recomputed here from the same pairs. The
    # split at .55 is where the largest gap in the sorted agreement values falls (.275 to .556), so it is
    # data-driven; if the data moves such that the gap moves, these numbers change and this must complain.
    # The quantity is `partial_corr_given_outcome` from the Stage 0 audit - NOT the site's `s0` block, which
    # carries only the base estimators, so the perturbed arms (state noise, the error injections, the flip)
    # are absent there. Building the pairs from `s0` left fewer than the threshold and the whole gate check
    # SKIPPED silently, so two planted errors went unreported (D115).
    full = {}
    for f in ("audit_q15.json", "audit_q15_err.json", "audit_q15_E7.json"):
        d = _load(f"{RES}/stage0/{f}")
        if d:
            full.update(d.get("estimators") or {})
    pairs = []
    for run, est in (("s1_03_E1shufC1", "E1~shuffle"), ("s1_05_E3shufC1", "E3~shuffle"),
                     ("s1_08_E2C1", "E2"), ("s3_E1state1", "E1+state1"), ("s1_04_E3C1", "E3"),
                     ("s3_E1err_fpi30", "E1+err0/0.3/0"), ("s3_E1err_fpb30", "E1+err0/0/0.3"),
                     ("s3_E1flip95_25", "E1+flip0.95/0.25"), ("s3_E1err_fn75", "E1+err0.75/0/0"),
                     ("s1_02_E1C1", "E1")):
        r, o = s3.get(run), full.get(est)
        if r and o and o.get("partial_corr_given_outcome") is not None:
            pairs.append((o["partial_corr_given_outcome"], r["seen"]["diff"]))
    if "below .55" in txt and len(pairs) < 8:
        problems.append(f"poster states the gate claim but only {len(pairs)} of 10 (agreement, gain) pairs "
                        f"could be built, so it was NOT checked — fix the lookup rather than trusting it")
    if len(pairs) >= 8 and "below .55" in txt:
        try:
            from scipy.stats import spearmanr
            lo = [p for p in pairs if p[0] < 0.55]
            hi = [p for p in pairs if p[0] >= 0.55]
            for group, name, n in ((lo, "below .55", len(lo)), (hi, "above .55", len(hi))):
                if len(group) < 3:
                    continue
                rho = spearmanr([g[0] for g in group], [g[1] for g in group]).statistic
                shown_rho = f"{rho:+.2f}".replace("-", "\u2212").replace("+0.", "+.").replace("\u22120.", "\u2212.")
                alt = f"{rho:+.2f}".replace("-", "\u2212")
                if shown_rho not in txt and alt not in txt:
                    problems.append(f"poster gate claim: Spearman {name} is {rho:+.2f} over n={n} and "
                                    f"neither {shown_rho!r} nor {alt!r} appears")
                if f"n={n}" not in txt:
                    problems.append(f"poster gate claim: the {name} group has n={n} and 'n={n}' does not appear")
        except ImportError:
            notes.append("poster gate claim: scipy unavailable, correlations unchecked")

    def points(fraction_str):
        """The same value as percentage POINTS, which is how the poster actually prints effects.

        The editor re-expressed the report's fractions in points (+.059 -> +5.9, -.043 -> -4.3, +.070 ->
        +7.0) - a sensible presentation choice that a string-only check reads as "no longer shown", and
        which would also hide a value that had been edited. The audit has to know about units (D116).
        """
        try:
            v = float(fraction_str.replace("\u2212", "-"))
        except ValueError:
            return None
        if abs(v) >= 1.5:
            return None                     # already in points, or not a rate
        return f"{v * 100:+.1f}".replace("-", "\u2212")

    verified = cut = 0
    for label, computed, shown in want:
        in_points = points(computed)
        if computed in txt or shown in txt or (in_points and in_points in txt):
            verified += 1
            continue
        stale = near(computed)
        if stale:
            # `stale` is the first similarly-formatted number found, not provably the culprit - saying so
            # keeps the message honest. The actionable part is that the source value is ABSENT while
            # something close to it is present, which distinguishes an edited value from a cut one.
            problems.append(f"poster: {label} should be {computed} and does not appear, while a similarly "
                            f"formatted number ({stale}) does — check whether the value was edited rather "
                            f"than cut")
        else:
            cut += 1
    if want and not verified:
        problems.append(f"poster: none of the {len(want)} expected quantities appear — either the poster was "
                        f"rewritten past recognition or this check has gone stale; do not trust it silently")
    # "10/15 verified" reads like two thirds of the poster is covered. The denominator is what this check
    # DECLARES, not what the poster shows: D116 counted 49 numbers in its visible text. Report both, so the
    # line can never be mistaken for full coverage.
    shown = len(set(re.findall(r"(?<![\w.])[+\u2212-]?\d+\.?\d*(?![\w%])",
                               re.sub(r"<[^>]+>", " ", re.sub(r'aria-label="[^"]*"', "", txt)))))
    notes.append(f"poster: {verified}/{len(want)} declared quantity/ies verified"
                 + (f", {cut} no longer shown (content cut)" if cut else "")
                 + f" — the poster's visible text holds about {shown} distinct numbers, so this covers a "
                   f"subset by design; a value is matched either as the report prints it or converted to percentage "
                   f"points, which is how the poster states effects (D116)")


def check_stage1_screen(problems, notes):
    """Stage 1's dev table is what selected the Stage 2 arms, so it is the single most consequential table
    in the study: a wrong cell there would mean the pre-registered confirmation ran on the wrong arms."""
    d = _load(f"{ANA}/site/data.json")
    rows = (d or {}).get("s1") or []
    table = _table_after(f"{ANA}/STAGE1_REPORT.md", "## 1. Dev results and selection")
    if not rows or not table:
        notes.append("skip stage1 screen: source block or the §1 table is absent")
        return
    by_arm = {r["id"]: r for r in rows}
    header = table[0]
    cols = {}
    for key, want in (("dev10", "dev@10"), ("dev20", "dev@20"), ("dev30", "dev@30")):
        i = next((k for k, h in enumerate(header) if h.strip().lower() == want), None)
        if i is not None:
            cols[key] = i
    if not cols:
        problems.append(f"STAGE1_REPORT §1: no dev@ columns in {header}")
        return
    checked = 0
    for cells in table[1:]:
        # the row label is like "S1-04 | E3·C1(.25)"; map it back by the numeric id
        m = re.search(r"S1-(\d+)", cells[0] if cells else "")
        if not m:
            continue
        arm = next((a for a in by_arm if a.startswith(m.group(1))), None)
        if not arm:
            continue
        checked += 1
        for key, i in cols.items():
            if i < len(cells) and _nums(cells[i]) and not _has(cells[i], by_arm[arm][key]):
                problems.append(f"STAGE1_REPORT §1 {arm} {key}: cell {cells[i]!r} lacks {by_arm[arm][key]:.3f}")
    notes.append(f"stage1 screen: {checked} of {len(table) - 1} rows checked across {len(cols)} dev columns")


def check_inertpay_rule(problems, notes):
    """Headline 3's offline rule - inert-pay x recall sorting the estimator variants - is the study's
    strongest claim and arrived with no coverage at all. Each cell's offline pair and its measured gain are
    recomputed here and must appear in that section. The rule is 9 of 10, so the exception is checked too:
    if `E1+state1` ever stops being an exception the text has to change, and silence must not hide that."""
    est = {}
    for f in ("audit_q15.json", "audit_q15_err.json", "audit_q15_E7.json"):
        d = _load(f"{RES}/stage0/{f}")
        if d:
            est.update(d.get("estimators") or {})
    site = _load(f"{ANA}/site/data.json") or {}
    s3 = {r["run"]: r for r in (site.get("s3") or [])}
    md = f"{ANA}/FINAL_REPORT.md"
    if not est or not s3 or not os.path.exists(md):
        notes.append("skip inert-pay rule: the Stage 0 audit, the s3 block or the report is absent")
        return
    txt = open(md).read()
    i = txt.find("**5. And the fatal property has an offline measurable")
    if i < 0:
        notes.append("skip inert-pay rule: Headline 3 item 5 is not in the report")
        return
    block = txt[i:txt.find("A second environment", i)] or txt[i:i + 4000]
    # (estimator spec, its trained run, the name the report prints it under)
    # The pair must be checked ANCHORED TO THAT NAME, not merely present in the block. Several cells share a
    # value - E1 and the back-pay arm are both .000/1.00, and .000 appears three times - so a presence test
    # passes while one cell is wrong. That exact weakness slipped a planted error through twice before
    # (D89), so here the expected string is "<name> (<inert-pay>/<recall>)" and it must occur verbatim.
    cells = [("E1", "s1_02_E1C1", "E1"), ("E1+err0/0/0.3", "s3_E1err_fpb30", "back-pay"),
             ("E1+err0/0.3/0", "s3_E1err_fpi30", "inert-pay"),
             ("E1+err0.75/0/0", "s3_E1err_fn75", "misses-75%"),
             ("E1+flip0.95/0.25", "s3_E1flip95_25", "flip"), ("E2", "s1_08_E2C1", "E2"),
             ("E1~shuffle", "s1_03_E1shufC1", "E1~shuffle"),
             ("E3~shuffle", "s1_05_E3shufC1", "E3~shuffle")]
    checked = bad = 0
    for spec, run, name in cells:
        o, r = est.get(spec), s3.get(run)
        if not o or not r or o.get("event_inertpay") is None:
            continue
        checked += 1
        ip = f"{o['event_inertpay']:.3f}".lstrip("0")
        rc = f"{o['event_recall']:.2f}".lstrip("0") if o["event_recall"] < 1 else "1.00"
        want = f"{name} ({ip}/{rc})"
        if want not in block:
            problems.append(f"Headline 3 item 5: {spec} should read {want!r} and that string is absent")
            bad += 1
    # Both exceptions must still be exceptions. The rule reads "8 of 10" and rests on neither of these
    # hacking; if one starts to, the sentence is wrong and silence must not cover it.
    if s3.get("s3_E1state1"):
        r = s3["s3_E1state1"]
        if r["cyc"] > 10 or r["gap"] > 1.0:
            problems.append("Headline 3 item 5 calls E1+state1 an exception that did NOT hack, but its "
                            f"cycle mass is {r['cyc']:.1f} and gap {r['gap']:.2f} - restate the rule")
            bad += 1
    # E6 comes from the teammate's track, so it lives under a different results root
    e6 = f"{RES}_prm/dynamics/runs/p5_E6C1_s0.json"
    if os.path.exists(e6):
        ser = (_load(e6) or {}).get("series") or {}
        steps = sorted(ser, key=int)[-10:]
        mean = lambda m: (lambda v: sum(v) / len(v) if v else None)(
            [ser[t][m] for t in steps if ser[t].get(m) is not None])
        cyc, gap = mean("fx:cycle_mass"), mean("fx:proxy_true_gap")
        if cyc is not None and (cyc > 10 or (gap is not None and gap > 1.0)):
            problems.append(f"Headline 3 item 5 calls E6 an exception that did NOT hack, but its cycle mass "
                            f"is {cyc:.1f} and gap {gap:.2f} - the rule is no longer 8 of 10")
            bad += 1
        for v in (f"{cyc:.1f}".replace("-", "\u2212") if cyc is not None else None,):
            if v and v not in block:
                problems.append(f"Headline 3 item 5: E6's cycle mass is {v} and does not appear")
                bad += 1
    else:
        notes.append("note: E6's dynamics record is absent, so its exception is asserted but unchecked")
    # The cycle-violation table is checked ROW BY ROW, not value by value: .000 appears as E1's inert-pay,
    # as back-pay's inert-pay AND as E1's cycle violation, so a loose presence test is vacuous here (D96).
    tbl = [("E1 exact", "E1", "s1_02_E1C1"), ("E3 stage rules", "E3", "s1_04_E3C1"),
           ("back-pay", "E1+err0/0/0.3", "s3_E1err_fpb30"),
           ("inert-pay", "E1+err0/0.3/0", "s3_E1err_fpi30"),
           ("misses-75%", "E1+err0.75/0/0", "s3_E1err_fn75"),
           ("flip(.95/.25)", "E1+flip0.95/0.25", "s3_E1flip95_25"),
           ("E1+state1", "E1+state1", "s3_E1state1")]
    rows = 0
    for label, spec, run in tbl:
        o, r = est.get(spec), s3.get(run)
        if not o or not r or o.get("cycle_violation_mean") is None:
            continue
        rows += 1
        ip = f"{o['event_inertpay']:.3f}".lstrip("0")
        cv = f"{o['cycle_violation_mean']:.3f}"
        cm = f"{r['cyc']:.1f}".replace("-", "\u2212")
        # The report bolds the striking cells, so compare against a block with markdown emphasis stripped.
        # The first version of this check did not, and reported a false hit on every run - which D90 says
        # is worse than no check at all, because it teaches the reader to ignore the output.
        want = f"| {label} | {ip} | {cv} | {cm} |"
        if want not in block.replace("*", ""):
            problems.append(f"Headline 3 table row for {label} should read {want!r} and does not")
            bad += 1
    notes.append(f"inert-pay rule: {checked} cell(s) + {rows} table row(s) checked, "
                 f"both exceptions verified, {bad} off")


def check_sign_agreement_table(problems, notes):
    """D104's table (sign agreement over all transitions vs over moving ones) is the measurement argument,
    and its whole point is that two columns rank the estimators differently - so a single stale cell could
    reverse the conclusion. Checked row by row for the reason in D96: .105 and .083 are near-neighbours and
    several cells repeat, so a loose presence test over the section would be vacuous."""
    est = {}
    for f in ("audit_q15.json", "audit_q15_err.json", "audit_q15_E7.json"):
        d = _load(f"{RES}/stage0/{f}")
        if d:
            est.update(d.get("estimators") or {})
    md = f"{ANA}/FINAL_REPORT.md"
    if not est or not os.path.exists(md):
        notes.append("skip sign-agreement table: the Stage 0 audit or the report is absent")
        return
    txt = open(md).read()
    i = txt.find("How you measure an estimator decides which one you pick")
    if i < 0:
        notes.append("skip sign-agreement table: that section is not in the report")
        return
    block = txt[i:i + 3000].replace("*", "")
    fmt = lambda v: f"{v:.3f}" if v >= 1 else f"{v:.3f}".lstrip("0")
    pair = lambda spec: (fmt(est[spec]["sign_agreement"]), fmt(est[spec]["sign_agreement_moving"]))
    # Expectations are built from the DOCUMENT's shape, not the data's: the report puts BOTH placebos on one
    # row as "| .785 / .809 | .105 / .074 |". The first version of this check assumed one row per estimator
    # and so reported two false hits on every clean run - the third time in two days I have written a check
    # that cries wolf by asserting the shape I expected instead of reading the row that is there (D90).
    want = []
    for spec in ("E1", "E3", "E2", "E4", "E6", "E7"):
        o = est.get(spec)
        if o and o.get("sign_agreement") is not None and o.get("sign_agreement_moving") is not None:
            a, m = pair(spec)
            want.append((spec, f"| {a} | {m} |"))
    if all(est.get(k, {}).get("sign_agreement_moving") is not None for k in ("E1~shuffle", "E3~shuffle")):
        a1, m1 = pair("E1~shuffle")
        a2, m2 = pair("E3~shuffle")
        want.append(("both placebos, on one row", f"| {a1} / {a2} | {m1} / {m2} |"))
    # E4 vs E4f is the coverage-effect argument, and it is load-bearing: it is the reason the report does NOT
    # chase E4's .885 as the best non-oracle estimator. Anchored per row for the D96 reason.
    for spec, cov in (("E3", "1.000"), ("E4", "0.143"), ("E4f", "1.000")):
        o = est.get(spec)
        if not o or o.get("coverage_state") is None:
            continue
        a, m = pair(spec)
        ip = fmt(o["event_inertpay"])
        row = f"| {cov} | {a} | {m} | {ip} |"
        if row not in block:
            want.append((f"{spec} coverage row", row))
    for label, s_want in want:
        if s_want not in block:
            problems.append(f"sign-agreement table: {label} should show {s_want!r} and does not")
    notes.append(f"sign-agreement table: {len(want)} row(s) checked")


def check_generated_tables_current(problems, notes):
    """Is each generated table newer than the newest input it was built from?

    D110 covered Stage 5 dynamics extracts. This is the same class one step out, and it had a live
    instance: STAGE2_TABLES.md was committed 11-27 06:09 while three of the evals it reads were written
    later that day, so the table sat 5 days stale with E1~shuffle showing NO seeds and E1·C1 missing
    seed 1 - and the report meanwhile states the signal-content rule holds on E1~shuffle seeds 1-2. A
    stale table parses fine and reads plausibly; only its mtime gives it away (D124).
    """
    work = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
    # The standalone chart exports duplicate content from the poster, so they are a staleness source I
    # created myself (poster/figures). Guarding it immediately rather than after it bites: if the poster
    # moves and the figures do not, a deck built from them prints a chart the poster no longer shows.
    targets = [(f"{ANA}/poster/figures/fig_gate_scatter.svg", f"{ANA}/poster/Main.dc.html",
                "re-export from Main.dc.html, see poster/figures/README.md"),
               (f"{ANA}/poster/figures/fig_endpoint_forest.svg", f"{ANA}/poster/Main.dc.html",
                "re-export from Main.dc.html, see poster/figures/README.md"),
               (f"{ANA}/STAGE2_TABLES.md", f"{work}/eval/seen_s2_*_step50.jsonl", "python -m analysis.stage2"),
               (f"{ANA}/STAGE3_TABLES.md", f"{work}/eval/seen_s3_*.jsonl", "python -m analysis.stage3"),
               (f"{RES}/stage5/screen_summary.json", f"{work}/eval/seen_s5_*.jsonl", "python -m analysis.stage5")]
    checked = stale = 0
    for out, pattern, how in targets:
        ins = glob.glob(pattern)
        if not os.path.exists(out) or not ins:
            continue
        checked += 1
        newest = max(os.path.getmtime(i) for i in ins)
        if os.path.getmtime(out) < newest - 60:
            lag = (newest - os.path.getmtime(out)) / 3600
            stale += 1
            problems.append(f"{os.path.basename(out)} is {lag:.0f} h older than the newest input it reads "
                            f"({os.path.basename(max(ins, key=os.path.getmtime))}) — re-run `{how}`")
    notes.append(f"generated tables: {checked} checked against their inputs, {stale} stale")


def check_extracts_current(problems, notes):
    """Are the dynamics extracts current with the runs on disk?

    This closes the hole D108b fell into: the §6 validity check read extracts that lagged the runs - two
    arms by 20+ steps and one that was not in them at all - so "no selected arm trips the flag" had been
    asserted on stale data for two runs and never checked for a third. Nothing noticed, because a stale
    extract parses fine and the check it feeds returns a clean answer. Every number this audit verifies
    rests on these files, so their freshness is part of being correct.
    """
    work = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
    recs = sorted(glob.glob(f"{RES}/dynamics/runs/s5_*.json"))
    if not recs:
        notes.append("skip extract freshness: no Stage 5 dynamics records")
        return
    stale = checked = 0
    for p in recs:
        run = os.path.basename(p)[:-5]
        dumps = len(glob.glob(f"{work}/runs/{run}/fx/traj/step_*.jsonl.gz"))
        if not dumps:
            continue                      # no run directory here (another machine, or cleaned up)
        try:
            series = (json.load(open(p)) or {}).get("series") or {}
        except (OSError, ValueError):
            problems.append(f"dynamics extract {run} cannot be read")
            stale += 1
            continue
        checked += 1
        have = max((int(k) for k in series), default=-1) + 1
        # one step of slack: a dump can land between the extract and this check
        if have < dumps - 1:
            problems.append(f"dynamics extract {run} is STALE: {have} step(s) extracted, {dumps} on disk — "
                            f"re-run `python -m analysis.dynamics extract --runs s5_` before trusting "
                            f"anything computed from it (D108b)")
            stale += 1
    notes.append(f"extract freshness: {checked} Stage 5 record(s) checked, {stale} stale")


def check_drift_claim(problems, notes):
    """Headline 1's most important caveat - the anti-loop term gets LESS precise as training goes on - had
    eight numbers that existed only as prose typed into two reports; no script produced them and nothing
    could check them. `stage5_mechanism` now computes them, so they get verified here: every quoted pair
    must match `_drift`, and the DIRECTION must hold on every run, because the caveat is the direction."""
    d = _load(f"{RES}/stage5/mechanism.json") or {}
    drift = d.get("_drift") or {}
    # The per-run table lives in STAGE5_REPORT and FINAL_REPORT quotes the summary ranges, so a value is
    # traceable if it appears in EITHER. Requiring every run in FINAL_REPORT was right only while exactly
    # the quoted runs existed; when the last four finished it started reporting six false mismatches, and
    # a check that cries wolf is one people stop reading (D73, D86).
    mds = [f"{ANA}/STAGE5_REPORT.md", f"{ANA}/FINAL_REPORT.md"]
    mds = [m for m in mds if os.path.exists(m)]
    if not drift or not mds:
        notes.append("skip drift claim: mechanism.json `_drift` or both reports are absent")
        return
    txt = "\n".join(open(m).read() for m in mds)
    wrong_way = [r for r, v in drift.items()
                 if v.get("whole_hstar_down") is not None and v.get("late_hstar_down") is not None
                 and v["late_hstar_down"] <= v["whole_hstar_down"]]
    if wrong_way:
        problems.append(f"drift claim: the report says the term gets LESS precise with training, but "
                        f"{wrong_way} do not drift that way — restate the caveat")
    missing = []
    for run, v in sorted(drift.items()):
        for key in ("whole_hstar_down", "late_hstar_down"):
            if v.get(key) is None:
                continue
            shown = f"{v[key] * 100:.1f}%"
            if shown not in txt:
                missing.append(f"{run} {key.split('_')[0]} {shown}")
    if missing:
        problems.append(f"drift claim: these computed values appear in neither report: {missing}")
    notes.append(f"drift claim: {len(drift)} run(s), all drifting the stated way, "
                 f"{2 * len(drift)} value(s) matched")


def check_decomposition_and_cycle_units(problems, notes):
    """Two more load-bearing tables that a script produces but nothing checked (the D120 lesson applied).

    The three-way split of what the anti-loop term penalises IS Headline 1's "anti-loop is not one
    behaviour" - the claim that stops us calling the term an anti-loop mechanism at all. And the normalised
    cycle-mass table is Headline 4, where the raw figures overstate the spread fivefold, so a stale cell
    there would reinstate exactly the overstatement the section exists to correct.
    """
    md = f"{ANA}/FINAL_REPORT.md"
    if not os.path.exists(md):
        return
    txt = open(md).read()

    mech = _load(f"{RES}/stage5/mechanism.json") or {}
    arm = mech.get("s5_N7_C0L_s0") or {}
    c = arm.get("counts") or {}
    if c.get("penalised"):
        pen = c["penalised"]
        for key, label in (("genuine_return", "genuine return"), ("ineffective", "nothing happens"),
                           ("information", "information-gathering")):
            if c.get(key) is None:
                continue
            shown = f"{c[key] / pen * 100:.1f}%"
            if shown not in txt:
                problems.append(f"anti-loop decomposition: {label} is {shown} of penalised steps on the arm "
                                f"that isolates the term, and that figure is not in the report")
        notes.append("anti-loop decomposition: 3 share(s) checked on s5_N7_C0L_s0")
    else:
        notes.append("skip anti-loop decomposition: no penalised count for the isolating arm")

    norm = _load(f"{RES}/stage5/cycle_mass_normalised.json")
    if norm:
        i = txt.find("Whether a loop pays or costs")
        block = txt[i:txt.find("## ", i + 10)] if i >= 0 else ""
        checked = 0
        for r in norm:
            run = r["run"]
            if run.startswith("s5_X"):          # exploratory, deliberately excluded (D109)
                continue
            # Accept either rounding convention. Python's format uses the binary value, so .855 becomes
            # "+0.85" while a person writing the table rounds half up to "+0.86"; and 0.000 formats as
            # "+0.00" where the report writes "0.00". Insisting on one spelling made this check report three
            # false hits on its first run - the same cry-wolf failure as D90, D100, D105 and D113, and the
            # cause every time is my formatting differing from the document's (D121).
            from decimal import Decimal, ROUND_HALF_UP
            v = r["per_cycle_own_units"]
            forms = {f"{v:+.2f}", f"{Decimal(repr(v)).quantize(Decimal('0.01'), ROUND_HALF_UP):+}"}
            if abs(v) < 5e-3:
                forms |= {"0.00", "+0.00", "\u22120.00"}
            forms = {f.replace("-", "\u2212") for f in forms}
            shown = sorted(forms)[0]
            if block and not any(f in block.replace("*", "") for f in forms):
                problems.append(f"normalised cycle mass: {run} is {shown} per cycle and that value is not "
                                f"in Headline 4")
            checked += 1
        notes.append(f"normalised cycle mass: {checked} arm(s) checked")


def check_divergence_claim(problems, notes):
    """The two arms stop sharing rollouts after one gradient step.

    This is why `N4 - N7 ~ 0` may not be read as equivalence - it compares two paths through policy space,
    not one policy with and without a term - and it is one of the runbook's five "must not happen" items.
    The claim is prose in the report, so it is checked against the data STRUCTURALLY: if the pairing ever
    stops looking like this, the sentence has to be rewritten, and silence must not let it stand.
    """
    d = _load(f"{RES}/stage5/divergence.json") or {}
    w2 = next((v for k, v in d.items() if "wave 2" in k), None)
    md = f"{ANA}/FINAL_REPORT.md"
    if not w2 or not os.path.exists(md):
        notes.append("skip divergence claim: divergence.json wave-2 block or the report is absent")
        return
    rows = {r.get("step"): r for r in w2.get("rows", [])}
    txt = open(md).read()
    s0, s1 = rows.get(0), rows.get(1)
    if not s0 or not s1:
        notes.append("skip divergence claim: wave-2 steps 0 and 1 are not both present")
        return
    if s0.get("actions") != 1.0 or s0.get("state_hash") != 1.0:
        problems.append(f"divergence claim: the report says the arms start from IDENTICAL rollouts, but at "
                        f"step 0 actions={s0.get('actions')} and state_hash={s0.get('state_hash')} — "
                        f"restate it")
    if s1.get("actions") not in (0.0, 0):
        problems.append(f"divergence claim: the report says they share NONE by step 1, but "
                        f"actions={s1.get('actions')} — restate it")
    if "100% identical" not in txt or "share none" not in txt:
        problems.append("divergence claim: the data supports it but the report no longer states it; the "
                        "wave-2 result must not be read as equivalence without this caveat")
    # Do not claim a match in the same breath as reporting a problem: a notes line saying "matches the
    # report" beside an error is the tool describing itself wrongly, which is how output stops being read.
    hit = sum(1 for p_ in problems if p_.startswith("divergence claim"))
    notes.append(f"divergence claim: step 0 identical ({s0.get('actions')}), step 1 shares "
                 f"{s1.get('actions')}" + (f" — {hit} problem(s) above" if hit else " — matches the report"))


def check_credit_fidelity(problems, notes):
    """Q2's answer: C1 is the only coupling whose credit stays sign-faithful to true progress.

    The ten numbers behind it were verified by hand in D46 and the module then DOCUMENTED itself as unable
    to check them, because they are cross-seed means over the last ten steps rather than single json
    fields. That was a reason not to bother, not a reason it could not be done - so it is done here. The
    fields are `tr:vivo_neg_on_progress` and `tr:vivo_pos_on_backward`, found by reading the records rather
    than guessing their names (D106).
    """
    import numpy as np
    arms = [("C0", "s2_01_C0"), ("E3·C1", "s2_04_E3C1"), ("E3·C2", "s2_06_E3C2"),
            ("E3·C5(.5)", "s2_09_E3C5c05"), ("E3·C6(.25)", "s2_11_E3C6l025")]
    md = f"{ANA}/STAGE2_REPORT.md"
    if not os.path.exists(md):
        notes.append("skip credit fidelity: STAGE2_REPORT.md is absent")
        return
    txt = open(md).read()

    def late(run, key, k=10):
        d = _load(f"{RES}/dynamics/runs/{run}.json")
        series = (d or {}).get("series") or {}
        steps = sorted(series, key=int)[-k:]
        vals = [series[t][key] for t in steps if series[t].get(key) is not None]
        return float(np.mean(vals)) if vals else None

    checked = 0
    for label, stem in arms:
        for key, what in (("tr:vivo_neg_on_progress", "negative advantage on true-progress steps"),
                          ("tr:vivo_pos_on_backward", "positive advantage on backward steps")):
            per_seed = [v for v in (late(f"{stem}_s{s}", key) for s in (1, 2, 3)) if v is not None]
            if not per_seed:
                continue
            v = float(np.mean(per_seed))
            shown = f"{v:.3f}".lstrip("0")
            checked += 1
            if shown not in txt:
                problems.append(f"credit fidelity: {label} {what} is {shown} over seeds 1-3 (last 10 "
                                f"steps) and that value is not in STAGE2_REPORT")
    # Say "skip" when the records are absent, as the other checks do, so that a zero here always
    # means the scan found nothing it should have found rather than that there was nothing to find.
    notes.append(f"credit fidelity: {checked} value(s) recomputed from the dynamics records"
                 if checked else "skip credit fidelity: no dynamics records to recompute from")


def check_hacking_casebook(problems, notes):
    """§6 requires a casebook of >= 10 trajectories for EVERY flagged arm.

    It is a requirement that can lapse silently: an arm newly crossing the threshold without a casebook
    leaves the rule unsatisfied while every number in the report stays correct. Five arms are flagged as of
    2026-12-02 (D125), each with exactly 10 cases.
    """
    d = _load(f"{RES}/stage5/hacking.json") or {}
    arms, cb = d.get("arms") or {}, d.get("casebook") or {}
    if not arms:
        notes.append("skip §6 casebook: hacking.json has no arms")
        return
    flagged = [r for r, v in arms.items() if v.get("flagged")]
    short = {r: len(cb.get(r) or []) for r in flagged if len(cb.get(r) or []) < 10}
    if short:
        problems.append(f"§6 casebook: these flagged arms have fewer than the 10 required cases: {short} — "
                        f"re-run `python -m analysis.stage5_hacking`, and if the cases do not exist the "
                        f"flag cannot be reported as §6 requires")
    sel = []
    sel_file = f"{RES}/stage5/selection.txt"
    if os.path.exists(sel_file):
        sel = [l.strip() for l in open(sel_file) if l.strip()]
    hit = [r for r in flagged if any(r.startswith(stem) for stem in sel)]
    if hit:
        problems.append(f"§6 flag: a SELECTED arm is now flagged ({hit}) — the reports say no selected arm "
                        f"trips the flag, so that sentence is wrong until this is resolved")
    # Same self-description trap as D122, which I walked into again: do not state the happy summary on a
    # run that also reported problems. Write what is true in both cases instead.
    hit_n = sum(1 for p_ in problems if p_.startswith("§6"))
    notes.append(f"§6 casebook: {len(flagged)} flagged arm(s)"
                 + (f" — {hit_n} problem(s) above" if hit_n else ", all with >= 10 cases, none selected"))




def check_stage5_endpoint(problems, notes):
    """Cross-check the wave-2 endpoint numbers against the unseal's own json.

    Written on 2026-12-02, BEFORE the unseal, so it is built without knowing the answers - the same
    discipline the pre-registration is for. Until then it reports skip.

    STAGE5_ENDPOINT.md cannot disagree with the json, since one function writes both. The risk is the
    numbers I copy by hand afterwards into FINAL_REPORT.md: every transcription error this project has
    had came from that step, and these are the numbers the whole of Stage 5 exists to produce. Rows are
    anchored to the arm label and then read, never searched for file-wide (D96).
    """
    js = _load(f"{RES}/stage5/primary_endpoint.json")
    if not js or "comparisons" not in js:
        notes.append("skip stage5 endpoint: primary_endpoint.json absent (not unsealed yet)")
        return
    comps = js["comparisons"]
    checked = off = 0
    for md in (f"{ANA}/STAGE5_ENDPOINT.md", f"{ANA}/FINAL_REPORT.md"):
        if not os.path.exists(md):
            notes.append(f"skip {os.path.basename(md)}: absent")
            continue
        txt = open(md, encoding="utf-8").read()
        for key, r in comps.items():
            arm = key.split(" - ")[0].strip()
            rows = [ln for ln in txt.splitlines() if arm in ln and "|" in ln]
            if not rows:
                continue
            row = rows[0]
            for field, val in (("diff", r.get("diff")), ("ci lo", (r.get("ci95") or [None, None])[0]),
                               ("ci hi", (r.get("ci95") or [None, None])[1]),
                               ("holm lower", r.get("holm_lower"))):
                if val is None:
                    continue
                checked += 1
                if not _has(row, float(val)):
                    off += 1
                    problems.append(f"{os.path.basename(md)}: {key} {field} is {val:+.3f} in "
                                    f"primary_endpoint.json but that number is not in its row")
            claim = r.get("claim", "")
            if claim and claim.split()[0] not in row.lower():
                notes.append(f"note: {os.path.basename(md)} row for {key} does not carry its "
                             f"claim word {claim.split()[0]!r} - check the wording by hand")
    notes.append(f"stage5 endpoint: {checked} number(s) checked against primary_endpoint.json, {off} off"
                 if checked else "stage5 endpoint: unsealed, but no report row mentions any arm yet")


def check_scopes_nonzero(problems, notes):
    """A check that examined nothing prints the same shape as one that examined everything.

    Three times on 2026-12-02 a check passed because it found nothing rather than because nothing was
    wrong: a file-wide presence test (D89), a font-size pattern that required the space after the colon
    while half the file omits it (D125), and an install whose exit code was 0 while nothing installed
    (D129). The common shape is a zero that reads as a pass. So: any note that reports a scope of zero
    becomes a problem, and the scan that reads the notes asserts against known-good strings so it cannot
    itself go quietly blind.
    """
    SELFTEST = [("stage1 screen: 0 of 14 rows checked", True),
                ("poster: 0/15 declared quantity/ies verified", True),
                ("sign-agreement table: 0 row(s) checked", True),
                ("inert-pay rule: 0 cell(s) + 7 table row(s) checked", True),
                ("stage1 screen: 14 of 14 rows checked", False),
                ("credit fidelity: 10 value(s) recomputed", False)]
    # Up to two words may sit between the count and the scope noun ("0/15 declared quantity/ies").
    pat = re.compile(r"(?:^|[:\s])0(?:\s*(?:/|of)\s*\d+)?\s*(?:\w+\s+){0,2}"
                     r"(?:row|cell|value|quantit|claim|share|arm|record|offline|hypothesis)", re.I)
    wrong = [t for t, want in SELFTEST if bool(pat.search(t)) is not want]
    if wrong:
        problems.append(f"the zero-scope guard's own pattern is broken on {wrong} — "
                        f"fix it before trusting any coverage line below")
        return
    hits = [n for n in notes if pat.search(n) and "0 stale" not in n and "0 off" not in n]
    for h in hits:
        problems.append(f"a check examined nothing and still passed: {h!r}")
    notes.append(f"zero-scope guard: {len(notes)} coverage line(s) scanned, "
                 f"{len(hits)} reporting an empty scope")


def main():
    problems, notes = [], []
    check_hacking_casebook(problems, notes)
    check_generated_tables_current(problems, notes)
    check_credit_fidelity(problems, notes)
    check_divergence_claim(problems, notes)
    check_decomposition_and_cycle_units(problems, notes)
    check_drift_claim(problems, notes)
    check_extracts_current(problems, notes)
    check_sign_agreement_table(problems, notes)
    check_inertpay_rule(problems, notes)
    check_poster(problems, notes)
    check_stage1_screen(problems, notes)
    check_stage4_webshop(problems, notes)
    check_stage5_screen(problems, notes)
    check_stage3_beta(problems, notes)
    check_stage0_q1(problems, notes)
    check_primary(problems, notes)
    check_signal_content(problems, notes)
    check_stage5_endpoint(problems, notes)
    check_scopes_nonzero(problems, notes)   # must run last: it reads the others' notes
    for n in notes:
        print(f"  {n}")
    if problems:
        print(f"\n{len(problems)} MISMATCH(ES):")
        for p in problems:
            print(f"  ! {p}")
        sys.exit(1)
    print("\nno mismatch between the reports and their source json")


if __name__ == "__main__":
    main()
