"""Render the FluxPO evidence review (index.html) from data.collect().  python analysis/babel_prm/overview/build.py

Numbers come from data.py (result files); the prose interprets them. Re-run as runs land: rows marked pending fill in.
"""
from __future__ import annotations

import datetime as dt
import html
import os
import statistics as st

from data import QUOTED, collect, mean_of, series, win

E = html.escape
OUT = os.path.join(os.path.dirname(__file__), "index.html")


def n(x, p=1, sign=False):
    if x is None:
        return "—"
    return f"{x:+.{p}f}" if sign else f"{x:.{p}f}"


def ci(c, p=1):
    return "pending" if c is None else f"{c['d']:+.{p}f} <span class=ci>[{c['lo']:+.{p}f}, {c['hi']:+.{p}f}]</span>"


def frac(x, p=2):
    return "—" if x is None else (f"{x:.{p}f}" if isinstance(x, float) else E(str(x)))


def arrow(pair, p=2):
    a, b = pair
    return "—" if a is None or b is None else f"{a:.{p}f} → {b:.{p}f}"


def chip(kind, text=None):
    labels = {"sealed": "sealed · 3 seeds", "prereg": "pre-registered", "secondary": "sealed · secondary",
              "single": "1 seed · valid_seen", "offline": "offline · no training", "pending": "pending",
              "retired": "retire", "quoted": "quoted from report", "scope": "scope"}
    return f'<span class="chip chip-{kind}">{E(text or labels[kind])}</span>'


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table class="tbl {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def forest(rows, title, note=""):
    """rows: (label, cmp-or-None, emphasis-bool). Game-paired differences with 95% intervals, one x scale."""
    vals = [v for _, c, _ in rows if c for v in (c["lo"], c["hi"])] + [0]
    lo, hi = min(vals), max(vals)
    step = 10 if hi - lo > 25 else 5
    lo, hi = step * ((lo // step) - (1 if lo % step == 0 and lo < 0 else 0)), step * (-(-hi // step))
    lo, hi = min(lo, -step), max(hi, step)
    W, L, Rw, rh, top = 720, 250, 150, 28, 26
    pw = W - L - Rw
    x = lambda v: L + (v - lo) / (hi - lo) * pw
    H = top + rh * len(rows) + 18
    s = [f'<svg viewBox="0 0 {W} {H}" class="forest" role="img" aria-label="{E(title)}">']
    t = lo
    while t <= hi + 1e-9:
        s.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{top - 6}" y2="{H - 16}" class="{"fp-zero" if t == 0 else "fp-grid"}"/>')
        s.append(f'<text x="{x(t):.1f}" y="{top - 10}" class="fp-tick" text-anchor="middle">{t:+.0f}</text>')
        t += step
    for i, (label, c, em) in enumerate(rows):
        y = top + rh * i + rh / 2
        s.append(f'<text x="{L - 10}" y="{y + 4:.1f}" class="fp-lbl{" fp-em" if em else ""}" text-anchor="end">{E(label)}</text>')
        if c is None:
            s.append(f'<text x="{L + 6}" y="{y + 4:.1f}" class="fp-pend">pending</text>')
            continue
        s.append(f'<line x1="{x(c["lo"]):.1f}" x2="{x(c["hi"]):.1f}" y1="{y:.1f}" y2="{y:.1f}" class="fp-ci"/>')
        s.append(f'<circle cx="{x(c["d"]):.1f}" cy="{y:.1f}" r="5" class="{"fp-pt-em" if em else "fp-pt"}"/>')
        s.append(f'<text x="{W - 4}" y="{y + 4:.1f}" class="fp-val" text-anchor="end">{c["d"]:+.1f} [{c["lo"]:+.1f}, {c["hi"]:+.1f}]</text>')
    s.append(f'<text x="{L + pw / 2:.1f}" y="{H - 2}" class="fp-tick" text-anchor="middle">difference in success, points</text></svg>')
    return f'<figure class="fig"><figcaption><b>{E(title)}</b>{(" " + note) if note else ""}</figcaption><div class="scroll">{"".join(s)}</div></figure>'


def curve_chart(curves):
    W, H, L, B, T, Rr = 760, 300, 46, 34, 14, 245
    xs = [10, 20, 30, 40, 50]
    ymax = 10 * (-(-max(max(v["mean"]) for v in curves.values()) // 10))
    x = lambda s: L + (s - 10) / 40 * (W - L - Rr)
    y = lambda v: T + (1 - v / ymax) * (H - T - B)
    out = [f'<svg viewBox="0 0 {W} {H}" class="curves" role="img" aria-label="dev success over training">']
    for v in range(0, int(ymax) + 1, 10):
        out.append(f'<line x1="{L}" x2="{W - Rr}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="fp-grid"/>'
                   f'<text x="{L - 8}" y="{y(v) + 4:.1f}" class="fp-tick" text-anchor="end">{v}%</text>')
    for s in xs:
        out.append(f'<text x="{x(s):.1f}" y="{H - B + 18}" class="fp-tick" text-anchor="middle">{s}</text>')
    out.append(f'<text x="{(L + W - Rr) / 2:.1f}" y="{H - 4}" class="fp-tick" text-anchor="middle">training step</text>')
    ends = []
    for i, (arm, v) in enumerate(curves.items()):
        pts = " ".join(f"{x(s):.1f},{y(m):.1f}" for s, m in zip(v["steps"], v["mean"]))
        out.append(f'<polyline points="{pts}" class="ln ln{i}" fill="none"/>')
        for s, m in zip(v["steps"], v["mean"]):
            out.append(f'<circle cx="{x(s):.1f}" cy="{y(m):.1f}" r="3.2" class="dot{i}"/>')
        ends.append([y(v["mean"][-1]), arm, v["mean"][-1], i])
    ends.sort()
    for k in range(1, len(ends)):                       # keep end labels apart
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 15)
    for yy, arm, val, i in ends:
        out.append(f'<text x="{x(50) + 10:.1f}" y="{yy + 4:.1f}" class="endlbl lbl{i}">{E(arm)} {val:.0f}%</text>')
    out.append("</svg>")
    return "".join(out)


def spearman(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    ra, rb = rank(a), rank(b)
    return st.correlation(ra, rb) if len(a) > 2 else None


CSS = """
/* Layout: a reading column with a sticky contents rail on wide screens; tables and plots scroll in their own boxes. */
:root{
  --bg:#f5f7f6; --surface:#ffffff; --fg:#17201d; --muted:#5a6661; --rule:#d6ddda; --soft:#eaefec;
  --accent:#1d5fc4; --pos:#1b7a4c; --neg:#b3392d; --warn:#8f6400; --ci:#8b9590;
  --c0:#6b7571; --c1:#1d5fc4; --c2:#c25e0c; --c3:#1b7a4c; --c4:#7a3fb5;
  --display:"Space Grotesk",ui-sans-serif,system-ui,sans-serif; --body:"Inter",ui-sans-serif,system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#111614; --surface:#181e1b; --fg:#e4eae7; --muted:#9aa5a0; --rule:#2c3532; --soft:#1f2724;
  --accent:#7aa8ff; --pos:#56c98f; --neg:#f2857a; --warn:#e2b552; --ci:#6f7a75;
  --c0:#a3ada8; --c1:#7aa8ff; --c2:#f0a05a; --c3:#56c98f; --c4:#c39bf0; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#111614; --surface:#181e1b; --fg:#e4eae7; --muted:#9aa5a0; --rule:#2c3532; --soft:#1f2724;
  --accent:#7aa8ff; --pos:#56c98f; --neg:#f2857a; --warn:#e2b552; --ci:#6f7a75;
  --c0:#a3ada8; --c1:#7aa8ff; --c2:#f0a05a; --c3:#56c98f; --c4:#c39bf0; color-scheme:dark}
body{background:var(--bg); color:var(--fg); font:15px/1.6 var(--body);}
.wrap{display:grid; grid-template-columns:minmax(0,1fr); gap:2rem; max-width:1180px; margin:0 auto;
  padding-block:2rem 4rem; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px));}
@media (min-width:1000px){.wrap{grid-template-columns:220px minmax(0,1fr)} nav.toc{position:sticky; top:calc(env(safe-area-inset-top,0px) + 1rem); align-self:start}}
nav.toc{font-size:13px; line-height:1.5} nav.toc a{color:var(--muted); text-decoration:none; display:block; padding:2px 0}
nav.toc a:hover, nav.toc a:focus-visible{color:var(--accent)} nav.toc .sub{padding-left:12px}
main{min-width:0; max-width:900px}
h1,h2,h3{font-family:var(--display); text-wrap:balance; letter-spacing:-.01em; line-height:1.2}
h1{font-size:2.1rem; margin:.2rem 0 .4rem} h2{font-size:1.5rem; margin:3rem 0 .6rem; padding-top:.6rem; border-top:1px solid var(--rule)}
h3{font-size:1.12rem; margin:1.8rem 0 .4rem}
p,li{max-width:72ch} .lede{color:var(--muted); font-size:1.02rem}
.eyebrow{font:600 12px/1 var(--body); letter-spacing:.08em; text-transform:uppercase; color:var(--accent)}
a{color:var(--accent)}
code,.num,td{font-variant-numeric:tabular-nums} code{font-family:var(--mono); font-size:.86em; background:var(--soft); padding:1px 4px; border-radius:3px}
.scroll{overflow-x:auto; max-width:100%}
.tbl{border-collapse:collapse; width:100%; font-size:13.5px; margin:.6rem 0 1rem; background:var(--surface)}
.tbl th{font:600 12px/1.3 var(--body); text-align:left; color:var(--muted); border-bottom:1.5px solid var(--rule); padding:7px 9px; white-space:nowrap}
.tbl td{border-bottom:1px solid var(--rule); padding:6px 9px; vertical-align:top}
.tbl td:not(:first-child){font-family:var(--mono); font-size:12.5px; white-space:nowrap}
.tbl.prose td{font-family:var(--body); font-size:13.5px; white-space:normal}
.tbl.prose td:first-child{white-space:nowrap; font-weight:600}
.ci{color:var(--muted)}
.chip{display:inline-block; font:600 11px/1 var(--body); letter-spacing:.03em; padding:4px 7px; border-radius:999px; border:1px solid currentColor; vertical-align:2px; margin-left:4px; white-space:nowrap}
.chip-sealed,.chip-prereg{color:var(--pos)} .chip-secondary{color:var(--accent)} .chip-single{color:var(--warn)}
.chip-offline{color:var(--muted)} .chip-pending{color:var(--muted); border-style:dashed} .chip-retired{color:var(--neg)}
.chip-quoted{color:var(--muted)} .chip-scope{color:var(--accent)}
.summary{display:grid; gap:.7rem; margin:1.2rem 0}
.claim{background:var(--surface); border:1px solid var(--rule); border-radius:8px; padding:.8rem 1rem}
.claim b{font-family:var(--display); font-size:1.02rem}
.claim p{margin:.3rem 0 0; color:var(--fg)}
.read{border-left:3px solid var(--accent); padding:.2rem 0 .2rem .9rem; margin:1rem 0}
.read p{margin:.3rem 0}
.fig{margin:1rem 0 1.4rem} .fig figcaption{font-size:13.5px; color:var(--muted); margin-bottom:.3rem} .fig figcaption b{color:var(--fg)}
svg.forest,svg.curves{width:100%; min-width:620px; height:auto; display:block; background:var(--surface); border:1px solid var(--rule); border-radius:6px}
.fp-grid{stroke:var(--rule); stroke-width:1} .fp-zero{stroke:var(--muted); stroke-width:1.2}
.fp-tick{fill:var(--muted); font:11px var(--mono)} .fp-lbl{fill:var(--fg); font:12.5px var(--body)} .fp-em{font-weight:700}
.fp-val{fill:var(--muted); font:11.5px var(--mono)} .fp-pend{fill:var(--muted); font:italic 12px var(--body)}
.fp-ci{stroke:var(--ci); stroke-width:2.2} .fp-pt{fill:var(--fg)} .fp-pt-em{fill:var(--accent)}
.ln{stroke-width:2.2} .ln0{stroke:var(--c0); stroke-dasharray:5 4} .ln1{stroke:var(--c1)} .ln2{stroke:var(--c2)} .ln3{stroke:var(--c3)} .ln4{stroke:var(--c4)}
.dot0{fill:var(--c0)} .dot1{fill:var(--c1)} .dot2{fill:var(--c2)} .dot3{fill:var(--c3)} .dot4{fill:var(--c4)}
.endlbl{font:12px var(--body)} .lbl0{fill:var(--c0)} .lbl1{fill:var(--c1)} .lbl2{fill:var(--c2)} .lbl3{fill:var(--c3)} .lbl4{fill:var(--c4)}
.decide{background:var(--surface); border:1px solid var(--rule); border-radius:8px; padding:.9rem 1.1rem; margin:.9rem 0}
.decide h3{margin:0 0 .3rem} .decide ul{margin:.3rem 0 .2rem; padding-left:1.2rem} .decide .rec{color:var(--pos); font-weight:600}
.src{font-size:12px; color:var(--muted)}
.keyrow{display:flex; flex-wrap:wrap; gap:.4rem .6rem; align-items:center; font-size:13px; color:var(--muted)}
@media (prefers-reduced-motion: reduce){*{scroll-behavior:auto}}
"""


def page(d):
    s0, s1, s2, s3, s4, s5, C, beh, prm, cur = (d["stage0"], d["stage1"], d["stage2"], d["stage3"], d["stage4"], d["stage5"],
                                                 d["controls"]["cmp"], d["controls"]["beh"], d["prm"], d["curves"])
    q = QUOTED
    P = s2["primary"]; S = s2["secondary"]; SE = s5["sealed"]
    h1a, h1b, h2 = P["04_E3C1 - 01_C0"], P["04_E3C1 - 05_E3shufC1"], P["04_E3C1 - 11_E3C6l025"]
    n7, c1l, mvpo = SE["s5_N7_C0L - C0"], SE["s5_N4_C1L - C0"], SE["s5_B3_MVPO - C0"]
    sv, pr = C["seen"], C["probe"]
    noise = s2["mean_sd"]
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    o = []
    add = o.append

    # ---------------------------------------------------------------- header + summary
    add(f"""<header><div class="eyebrow">FluxPO · CMU 11-768 · evidence review</div>
<h1>What the FluxPO runs show so far</h1>
<p class="lede">Method, every result by research question, and the choices made for the report. Built {now} from the result
files in the repo (<code>analysis/babel_prm/overview/build.py</code>). Rebuild it as runs land; pending rows fill in.</p>
<div class="keyrow"><span>Evidence levels:</span>{chip("prereg")}{chip("sealed")}{chip("secondary")}{chip("single")}{chip("offline")}{chip("quoted")}{chip("pending")}</div>
<p class="src">Success is the share of episodes solved, averaged per game over attempts (and over seeds where pooled). Differences are in
percentage points, game-paired, with 95% bootstrap intervals over games. A single-seed interval covers game sampling only: across
the 3-seed Stage 2 comparisons, a difference moves by about ±{2 * noise:.0f} points from seed to seed, so treat single-seed gaps under
~10 points as noise.</p></header>""")

    add(f"""<h2 id="summary">Where the evidence stands</h2>
<p>In the order of the questions we set out to answer: does a progress reward help, what makes a dense reward help or fail,
and can we tell before training.</p>
<div class="summary">
<div class="claim"><b>1. A progress reward helps on held-out games, modestly, and its content matters.</b> {chip("prereg")}{chip("sealed")}
<p>Task-stage progress beats outcome-only GRPO by {h1a['d']:+.1f} and its own shuffled placebo by {h1b['d']:+.1f}, every seed positive,
and adds {q['progress_on_top_sealed']['d']:+.1f} on top of the revisit penalty (sealed, secondary).</p></div>
<div class="claim"><b>2. Our coupling is no better than existing ones.</b> {chip("prereg")}{chip("secondary")}
<p>Against the strongest pre-registered baseline it is {h2['d']:+.1f} [{h2['lo']:+.1f}, {h2['hi']:+.1f}] (null). GiGPO, which uses no progress
estimate, beats the progress arm by {S['13_GiGPOw1 - 04_E3C1']['d']:+.1f}. The most faithful coupling is not the one that trains best.</p></div>
<div class="claim"><b>3. What decides whether a dense reward helps is whether it charges for wasted moves.</b> {chip("prereg")}{chip("sealed")}
<p>A plain penalty on revisiting a state, with no progress signal, takes GRPO from {n7['b']:.1f}% to {n7['a']:.1f}% on sealed held-out games
({n7['d']:+.1f} points, Holm lower bound {n7['holm']:+.1f}), most of the best method's gain. It is a known idea (episodic novelty bonuses;
Dupty et al. 2026), tested here under controls.</p></div>
<div class="claim"><b>4. Targeting matters, and every route to waste must be closed.</b> {chip("single", "valid_seen · 1–3 seeds")}
<p>The same penalties on random turns gain {sv['shuf-C0']['d']:+.1f}. Penalizing only steps that change nothing gains
{sv['self-C0']['d']:+.1f}; penalizing only genuine returns loses {sv['ret-C0']['d']:+.1f}, because the agent learns to stand still; penalizing returns and “Nothing happens” but exempting look/examine loses {sv['rn-C0']['d']:+.1f}, because the agent
floods the exempt actions. The full penalty: {sv['N7-C0']['d']:+.1f}. Seed 0 at 30 steps; both halves replicate at seeds 1 and 2
at 50 steps (returns only below GRPO every time), and the gaps to the full penalty are 16–47 points.</p></div>
<div class="claim"><b>5. Before training, accuracy does not tell a working reward from a placebo.</b> {chip("offline")}
<p>On steps that change the state, a placebo that pays by turn number agrees with true progress more often than the real
estimator. Loop-closure error separates real potentials from placebos, but whether it predicts training outcomes rests on
single-seed runs.</p></div>
<div class="claim"><b>6. All of it is early training.</b> {chip("scope")}
<p>Outcome-only GRPO is at {h1a['b']:.1f}% after 50 steps; the same setup reached {q['gigpo_paper']['grpo']}% at 150 iterations in the
GiGPO paper. One conclusion already flipped between 30 and 50 steps. The 150-step runs land 12/7.</p></div>
</div>""")

    # ---------------------------------------------------------------- 1. setup
    m0 = s0["meta"]
    add(f"""<h2 id="setup">1 · Setup</h2>
<p>Everything trains Qwen2.5-1.5B-Instruct as a text agent in ALFWorld with verl-agent. Each training step plays 16 games with 8 attempts
each (a GRPO group of 8 per game), up to 50 turns per episode, then updates the policy on those episodes in mini-batches of 256 turns. Arms differ only in the per-turn advantage.</p>
<h3 id="data">Data and splits</h3>
{table(["split", "size", "what it is for", "who sees it"], [
 ["ALFWorld train → <code>rl_train</code>", "~94% of training task folders", "training games, drawn by a fixed seeded schedule", "training"],
 ["ALFWorld train → <code>dev</code>", "6% of task folders; 128 games", "in-training check every 10 steps (1 attempt, T = 0.4); split by folder, so no dev game repeats a training task", "all stages"],
 ["<code>valid_seen</code>", "140 games × 4 attempts", "screening and every exploratory comparison", "all stages, unsealed"],
 ["train probe", "128 <code>rl_train</code> games × 2", "secondary check on training games (seed 7, T = 0.4)", "all stages"],
 ["<code>valid_unseen</code>", "134 games × 4 attempts", "the pre-registered endpoint; read once per wave after a hash manifest is committed", "sealed (Stage 2, Stage 5 wave 2)"],
 ["WebShop", "dev goals 500–627 (128)", "Stage 4 only; standard test goals 0–499 never touched", "Stage 4"],
], "prose")}
<p>The base model is weak here. Stage 0 played {m0['n_traj']} episodes ({m0['n_groups']} games × 8) with the untrained model:
{m0['success']:.2f}% success, {m0['kinds']['all_fail']} of {m0['n_groups']} groups with no success at all, {m0['kinds']['mixed']} mixed.
In an all-fail group outcome-only GRPO has no learning signal, which is why dense rewards were plausible in the first place.</p>
<h3 id="training">Training and evaluation protocol</h3>
{table(["setting", "value"], [
 ["model", "Qwen2.5-1.5B-Instruct, full fine-tune, 2 GPUs per run"],
 ["optimiser", "lr 1e-6, KL loss 0.01 (low-var KL), PPO clip 0.2, mini-batch 256"],
 ["rollouts", "16 games × 8 attempts per step, ≤ 50 turns, ≤ 512 response tokens, ≤ 2048 prompt tokens"],
 ["invalid-action penalty", "off on the main line (pre-registered); verl-agent's default is on (−0.1); see the control in RQ4"],
 ["evaluation", "T = 0.4; success per game averaged over attempts; game-paired bootstrap (10k); Holm within each pre-registered family"],
], "prose")}
{table(["stage", "what", "steps", "seeds", "status"], [
 ["0", "offline audit of 7 estimators + placebos on 1024 base-model episodes", "—", "—", "done"],
 ["1", "screen: 14 arms", "30", "1", "done"],
 ["2", "pre-registered confirmation (H1a, H1b, H2) + secondary arms", "50", "3", "done, sealed read"],
 ["3", "error injection and β sweep", "30", "1 (+ seed 1 of two arms)", "done"],
 ["4", "WebShop", "40", "1", "done"],
 ["5", "2025–26 methods and fusions: wave 1 screen, wave 2 confirmation", "30 / 50", "1 / 3", "done, sealed read 12/4"],
 ["track", "critic rungs (E6·C1, PPO, Turn-PPO), controls, revisit-penalty split", "30 / 50", "1–2", "partly running"],
 ["D152", "150-step check", "150", "1", "running"],
], "prose")}""")

    # ---------------------------------------------------------------- 2. method recap
    add("""<h2 id="method">2 · What each arm computes</h2>
<p>Every arm is GRPO with a different per-turn advantage for the transition s<sub>t</sub> → s<sub>t+1</sub> of episode <i>i</i> in a group
of 8 attempts at the same game. The outcome part is shared: o<sub>i</sub> ∈ {0, 1} is success and
A<sub>out</sub> = o<sub>i</sub> − mean<sub>group</sub>(o). C0 (outcome-only GRPO) uses A<sub>out</sub> alone. Everything else adds a term.</p>
<h3 id="estimators">Progress estimators Φ(s)</h3>
<p>A progress estimator scores each state; its change d<sub>t</sub> = Φ(s<sub>t+1</sub>) − Φ(s<sub>t</sub>) is the progress signal.
A <i>state-based</i> Φ is a potential: any loop back to a state sums to zero (Ng et al. 1999). A history-based one can pay for loops.</p>""")
    add(table(["id", "what it reads", "state-based?", "note"], [
        ["E1", "exact PDDL planner distance h*(s)", "yes", "privileged; an instrument and a ceiling, not deployable"],
        ["E2", "ordered subgoals certified by the environment's confirmation sentences", "no", "never decreases; high precision, low recall"],
        ["E3", "hand-written task-stage rules on the parsed state (which stage of the task is done)", "yes", "no planner; the arm carried to the pre-registered test"],
        ["E4 / E4f", "hindsight: steps remaining to success in successful sibling attempts", "yes", "E4 covers only states a success visited (14%); E4f fills the rest"],
        ["E5", "group Monte-Carlo: success rate of attempts passing through the state", "yes", "the GiGPO direction"],
        ["E6", "ridge-regression ensemble on text features, fit online on earlier steps", "yes", "learned; used in the critic-free rung of the track"],
        ["E7", "frozen Qwen2.5-3B asked a yes/no progress question", "yes", "LLM judge"],
    ], "prose"))
    add("""<p><b>Placebos</b> keep a real estimator's numbers but scramble what they point at: <i>shuffle</i> permutes the per-step deltas within
each (group, outcome) stratum, so the multiset and the per-stratum sums are kept; <i>marginal</i> permutes across the whole batch;
<i>chrono</i> pays by turn index only; <i>noise</i> is Gaussian with the same mean and spread; <i>length</i> pays a constant per step.
Each placebo is re-integrated into a potential trace from Φ(s<sub>0</sub>).</p>
<h3 id="couplings">How the signal enters the advantage (couplings)</h3>""")
    add(table(["id", "advantage", "in words"], [
        ["C0", "A<sub>out</sub>", "outcome only (GRPO, mean-centred)"],
        ["C1", "A<sub>out</sub> + β p<sub>t</sub>, |p| ≤ 1, β &lt; ½", "bounded additive (FluxPO); β = .25 unless stated; order-preserving"],
        ["C2", "A<sub>out</sub> + η · centred rank of net progress", "tie-break within the same outcome only"],
        ["C5", "z(o + c Φ̃<sub>T</sub>) + return-to-go", "ProCredit-style reward-space shaping"],
        ["C6", "norm(o + λ clip(Φ̃<sub>T</sub>, 0, 1))", "Tev-style terminal potential; the pre-registered H2 baseline"],
        ["C8", "C2 in uniform-outcome groups, C1 in mixed", "hybrid"],
        ["GiGPO", "z(o) + ω · step advantage grouped by identical observation", "verl-agent's native method; no progress estimate"],
    ], "prose"))
    add("""<h3 id="stage5m">2025–26 methods and fusions (Stage 5)</h3>""")
    add(table(["arm", "what it does"], [
        ["GRAFT", "graph over states from all rollouts; Bellman values; graph GAE"],
        ["GACA", "mixes episode and step advantages by token surprisal (NLL)"],
        ["MVPO-style", "GiGPO step advantage where an anchor group is informative; otherwise a region potential (E3 milestones minus a loop fraction)"],
        ["TRCA-style", "rubric rewards from E3 stages with coverage (running max) and an invalid-action item"],
        ["GiGPO + TMN, DAPO-lite", "re-implemented baselines"],
        ["fusions N1–N6", "GRAFT with an E3 prior, gated FluxPO, GiGPO + E3·C1, C6 + C1, E3-max · C1"],
    ], "prose"))
    add("""<h3 id="antiloop">The revisit-penalty family</h3>
<p>All use A = A<sub>out</sub> + β p<sub>t</sub> − κ (x<sub>t</sub> − mean<sub>group</sub> x), κ = .15. The indicator x<sub>t</sub> marks which
turns pay. Centring within the group moves credit away from those turns instead of shifting every turn. β = 0 means no progress term.</p>""")
    add(table(["arm", "β", "x<sub>t</sub> = 1 when …", "status"], [
        ["C1L (N4): progress + revisit penalty", ".25", "s<sub>t+1</sub> was already visited in this episode (includes s<sub>t+1</sub> = s<sub>t</sub>)", "sealed, 3 seeds"],
        ["C0L (N7): revisit penalty only", "0", "same", "sealed, 3 seeds"],
        ["unchanged-state only (C1Lself)", "0", "the state key did not change (“Nothing happens”, look, examine, inventory, and clean/cool, which the key does not encode)", "seed 0 done; seeds 1–2 at 50 steps running"],
        ["genuine returns only (C1Lret)", "0", "the state changed, to one seen earlier", "seed 0 done; seeds 1–2 at 50 steps running"],
        ["returns + “Nothing happens” (C1Lrn)", "0", "a genuine return, or the environment answered “Nothing happens”", "running"],
        ["placebo (C1Lshuf)", "0", "C1L's own indicators permuted across the group's turns: same count, same mean, random turns", "seed 0 done"],
    ], "prose"))
    add("""<p>C1Lself and C1Lret split C1L's indicator exactly (their indicators add to C1L's, tested turn by turn), so the pair decomposes
the penalty.</p>
<h3 id="controls">Controls, injected errors, and the critic rungs</h3>""")
    add(table(["arm", "what it tests"], [
        ["C0 + invalid penalty", "A −= .15 (inv<sub>t</sub> − group mean): the revisit-penalty construction aimed at invalid actions. verl-agent's own flag is a silent no-op for these couplings, which never read the per-turn reward"],
        ["verl-agent GRPO as shipped", "native GRPO, std-normalised over all turns, with the standard −0.1 penalty: the literal standard baseline"],
        ["N7 + invalid penalty", "does the revisit penalty add anything once invalid actions are already penalised?"],
        ["E1 + errors (fn / fpi / fpb)", "the exact planner with injected errors: drop 75% of true progress (fn), pay 30% of inert steps (fpi), pay 30% of backward steps (fpb)"],
        ["E1 + 1.9% inert", "pays the same number of steps as the 30% backward arm (inert steps are 87.3% of transitions, backward 5.5%)"],
        ["E3·C1 β ∈ {.1, .25, .5, .75}", "progress weight sweep"],
        ["E6·C1, PPO, Turn-PPO", "the PRM track's rungs: a learned value as the potential; verl-agent's PPO with a critic; turn-level GAE"],
    ], "prose"))

    # ---------------------------------------------------------------- 3. results
    add("""<h2 id="results">3 · Results by research question</h2>""")
    # RQ1
    add(f"""<h3 id="rq1">RQ1 · Better: does a progress reward's content help, and does our coupling beat existing ones?</h3>
<p>The pre-registered Stage 2 test, sealed held-out games, 3 seeds, 50 steps, Holm over the three primary hypotheses
{chip("prereg")}{chip("sealed")}:</p>""")
    add(table(["hypothesis", "arms", "success", "difference [95% CI]", "Holm lower bound", "per seed"], [
        ["H1a", "E3·C1 vs C0", f"{h1a['a']:.1f} vs {h1a['b']:.1f}", ci(h1a), n(h1a['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in h1a['seeds'])],
        ["H1b", "E3·C1 vs E3~shuffle·C1", f"{h1b['a']:.1f} vs {h1b['b']:.1f}", ci(h1b), n(h1b['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in h1b['seeds'])],
        ["H2", "E3·C1 vs E3·C6 (strongest baseline)", f"{h2['a']:.1f} vs {h2['b']:.1f}", ci(h2), n(h2['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in h2['seeds'])],
    ]))
    sec_rows = []
    for k, lab in [("02_E1C1 - 01_C0", "E1·C1 vs C0"), ("04_E3C1 - 02_E1C1", "E3·C1 vs E1·C1"), ("13_GiGPOw1 - 01_C0", "GiGPO(1) vs C0"),
                   ("14_GiGPOw05 - 01_C0", "GiGPO(.5) vs C0"), ("13_GiGPOw1 - 04_E3C1", "GiGPO(1) vs E3·C1"),
                   ("14_GiGPOw05 - 04_E3C1", "GiGPO(.5) vs E3·C1"), ("04_E3C1 - 03_E1shufC1", "E3·C1 vs E1~shuffle"),
                   ("03_E1shufC1 - 01_C0", "E1~shuffle vs C0"), ("10_E3C5c025 - 01_C0", "E3·C5(.25) vs C0"), ("07_E3C8 - 01_C0", "E3·C8 vs C0")]:
        v = S.get(k)
        if v:
            sec_rows.append([lab, ci(v), ", ".join(str(x) for x in (v["seeds_used"] or []))])
    add(f"<p>Secondary sealed comparisons {chip('secondary')}; not in the Holm family, and some seeds were stopped early (D20):</p>")
    add(table(["comparison", "difference [95% CI]", "seeds"], sec_rows))
    add(f"""<p>Stage 5 adds the same question on top of the revisit penalty: progress + revisit penalty (C1L) vs revisit penalty only (N7) on sealed games,
{chip("secondary")}{chip("quoted")} {q['progress_on_top_sealed']['d']:+.1f} [{q['progress_on_top_sealed']['lo']:+.1f},
{q['progress_on_top_sealed']['hi']:+.1f}], seeds {", ".join(f"{x:+.1f}" for x in q['progress_on_top_sealed']['seeds'])}
(<span class="src">{E(q['progress_on_top_sealed']['src'])}</span>). The wave-1 screen at 30 steps on one seed showed
{q['progress_on_top_wave1']['d']:+.1f} [{q['progress_on_top_wave1']['lo']:+.1f}, {q['progress_on_top_wave1']['hi']:+.1f}].</p>""")
    add(forest([(r["label"], r["seen"], r["run"] in ("s1_04_E3C1", "s1_13_GiGPOw1")) for r in s1],
               "Stage 1 screen: each arm minus C0", "valid_seen, seed 0, 30 steps " + chip("single")))
    ws = s4
    add(f"""<p><b>WebShop</b> {chip("single", "1 seed · WebShop dev goals")}: the planner-free W3 progress signal beats outcome-only ({ci(ws['success:W3C1-C0'])}) but not its
placebos (vs chrono {ci(ws['success:W3C1-W3chronoC1'])}, vs shuffle {ci(ws['success:W3C1-W3shufC1'])}). There, the gain comes from
density, not content.</p>
<div class="read"><p><b>Reading.</b> On ALFWorld, task-stage progress has real content: it beats outcome-only and its own shuffled copy on
held-out games, every seed positive. The size is uncertain (H1a seeds range {min(h1a['seeds']):.1f}–{max(h1a['seeds']):.1f}). It does not beat the
Tev-style baseline (H2 null), and GiGPO, which uses no estimator, beats it ({ci(S['13_GiGPOw1 - 04_E3C1'])}). On WebShop, content does
not matter. The 30-step screen understated the progress term both times it was measured against the 50-step sealed result.</p></div>""")

    # RQ2
    add(f"""<h3 id="rq2">RQ2 · What makes a dense reward help or fail?</h3>
<p>The Stage 5 confirmation, sealed held-out games, 3 seeds, 50 steps, Holm over six comparisons {chip("prereg")}{chip("sealed")}:</p>""")
    add(table(["arm", "success", "vs C0 [95% CI]", "Holm lower bound", "per seed", "vs E3·C1"], [
        ["C0 (outcome only)", f"{n7['b']:.1f}", "", "", "", ""],
        ["revisit penalty only (N7)", f"{n7['a']:.1f}", ci(n7), n(n7['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in n7['seeds']), ci(SE['s5_N7_C0L - E3C1'])],
        ["progress + revisit penalty (C1L)", f"{c1l['a']:.1f}", ci(c1l), n(c1l['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in c1l['seeds']), ci(SE['s5_N4_C1L - E3C1'])],
        ["MVPO-style", f"{mvpo['a']:.1f}", ci(mvpo), n(mvpo['holm'], 1, True), " / ".join(f"{x:+.1f}" for x in mvpo['seeds']), ci(SE['s5_B3_MVPO - E3C1'])],
    ]))
    add(f"""<figure class="fig"><figcaption><b>In-training dev success, mean of 3 seeds.</b> 128 held-out training games, 1 attempt, every 10 steps.
Outcome-only GRPO is nearly flat; the revisit-penalty arms are still climbing at step 50.</figcaption><div class="scroll">{curve_chart(cur)}</div></figure>""")
    add(forest([("C0 + invalid penalty − C0", sv["C0inv-C0"], False), ("verl-agent GRPO as shipped − C0", sv["GRPOstd-C0"], False),
                ("full revisit penalty (N7) − C0", sv["N7-C0"], True), ("N7 + invalid − C0 + invalid", sv["N7inv-C0inv"], True),
                ("unchanged-state only − C0", sv["self-C0"], False), ("genuine returns only − C0", sv["ret-C0"], False),
                ("returns + Nothing happens − C0", sv["rn-C0"], False), ("placebo (random turns) − C0", sv["shuf-C0"], False)],
               "Mechanism arms against C0", "valid_seen, seed 0, 30 steps " + chip("single")))
    add(table(["comparison", "valid_seen", "train probe"], [
        [lab, ci(sv[k]), ci(pr[k])] for k, lab in [("N7inv-N7", "N7 + invalid − N7"), ("self-N7", "unchanged-state only − N7"),
                                                    ("ret-N7", "genuine returns only − N7"), ("rn-N7", "returns + Nothing happens − N7"),
                                                    ("shuf-N7", "placebo − N7")]]))
    seeds50 = [[f"{arm} seed {sd}, 50 steps", ci(sv.get(f"{key}_s{sd}-C0_s{sd}")), ci(sv.get(f"{key}_s{sd}-N7_s{sd}"))]
               for key, arm in (("C1Lself", "unchanged-state only"), ("C1Lret", "genuine returns only")) for sd in (1, 2)]
    add(f"<p>The split at the confirmed budget, against wave 2's own seeds (valid_seen, step 50) {chip('pending')}:</p>")
    add(table(["arm", "vs C0, same seed", "vs N7, same seed"], seeds50))
    add("<p>What training did to behaviour (mean of steps 0–4 → steps 25–29):</p>")
    add(table(["arm", "revisits", "no-ops", "invalid", "turns penalised", "zero-advantage steps", "valid_seen", "probe"], [
        [E(b["label"])] + (["pending"] * 7 if b.get("missing") else
                           [arrow(b["revisit"]), arrow(b["noop"]), arrow(b["invalid"]), arrow(b["pen"]),
                            frac(b["zero"][0]), frac(b["seen"], 3), frac(b["probe"], 3)]) for b in beh]))
    mc, mn = s5["mech"]["s1_01_C0"], s5["mech"]["s5_N7_C0L_s0"]
    add(f"""<p>What the penalty hits ({chip("single")}; <code>STAGE5_MECHANISM.md</code>): on C0's own trained policy, {mc['pen_share']:.1f}% of
transitions re-enter a state; of those, {mc['ineffective']:.1f}% are “Nothing happens”, {mc['information']:.1f}% information-gathering,
{mc['genuine']:.1f}% genuine returns. After revisit-penalty training, {mn['pen_share']:.1f}% are penalised, now {mn['ineffective']:.1f}% /
{mn['information']:.1f}% / {mn['genuine']:.1f}%. Only {mc['hstar_down']:.1f}% (C0) and {mn['hstar_down']:.1f}% (N7) of penalised steps
actually moved closer to the goal. On the untrained distribution the penalty almost never hits progress; on the trained policy about one
penalised step in seven was real progress, so it is blunt.</p>""")
    rows = sorted([r for r in s5["screen"] if r["seen"]], key=lambda r: -r["seen"]["d"])
    pl = [(r["per_loop"], r["seen"]["d"]) for r in rows if r["per_loop"] is not None]
    rho = spearman([a for a, _ in pl], [b for _, b in pl])
    add(f"<p>The Stage 5 wave-1 screen, with what each method pays per closed loop in its own advantage units {chip('single')}:</p>")
    add(table(["method", "kind", "valid_seen vs C0", "probe vs C0", "credit per loop"], [
        [E(r["label"]), E(r["kind"]), ci(r["seen"]), ci(r["probe"]), n(r["per_loop"], 2, True)] for r in rows]))
    add(f"""<p class="src">Rank correlation between credit per loop and the valid_seen gain across the {len(pl)} methods with both: ρ = {rho:+.2f}
(descriptive; one seed each).</p>
<div class="read"><p><b>Reading.</b> The penalty is the biggest effect in the project, and it is not a stand-in for something simpler.
It survives a baseline that already penalises invalid actions. It is not just more learning signal: the placebo fills every all-fail group
with signal of the same size and gains nothing. Neither half works alone, and neither does exempting information-gathering.
Penalizing only returns makes the agent stand still (no-ops and invalid actions rise during training, at seed 0 and seed 1);
penalizing returns and “Nothing happens” makes it flood look and examine (82% of steps by the end); penalizing only no-ops leaves
navigation loops. Each is learned specification gaming through the one route left open. The methods that train best all make a
closed loop cost credit.</p></div>""")

    # RQ3
    add(f"""<p><b>Learned critics do not close the gap</b> {chip("single")}: the PRM track's rungs (a learned value as the potential, verl-agent's
PPO with a critic, Turn-PPO with turn-level GAE) all land far below the revisit penalty.</p>""")
    add(table(["rung", "valid_seen", "vs C0", "vs E3·C1", "vs GiGPO(1)", "vs revisit penalty (N7)"], [
        [E(r["run"].replace("_step30", "")), f"{r['seen']['mean']:.1f}", ci(r["seen"]["vs"].get("C0")), ci(r["seen"]["vs"].get("E3·C1")),
         ci(r["seen"]["vs"].get("GiGPO(1)")), ci(r["seen"]["vs"].get("N7 anti-loop"))] for r in prm]))
    add(f"""<h3 id="rq3">RQ3 · Measurable: can we tell before training?</h3>
<p>Stage 0 audit of every estimator on {m0['n_traj']} base-model episodes, against the exact planner {chip("offline")}:</p>""")
    add(table(["estimator", "coverage", "sign agree, all", "sign agree, moving", "partial corr", "precision", "recall", "inert-pay", "loop-closure error"], [
        [E(r["est"]), frac(r["coverage_state"]), frac(r["sign_agreement"]), frac(r["sign_agreement_moving"]),
         frac(r["partial_corr_given_outcome"]), frac(r["event_precision"]), frac(r["event_recall"]),
         frac(r["event_inertpay"]), frac(r["cycle_violation_mean"])] for r in s0["rows"]]))
    add("""<p class="src"><i>Sign agree</i>: share of transitions where d has the true sign (all, or only those that change h*). <i>Partial corr</i>:
correlation with true progress given the outcome. <i>Inert-pay</i>: share of paid steps that made no progress. <i>Loop-closure error</i>:
mean |Φ(end) − Φ(start)| around closed loops of the true state, in delta units (0 for a potential).</p>""")
    st3 = sorted(s3["rows"], key=lambda r: -(r["seen"]["d"] if r["seen"] else -99))
    add(f"<p>Stage 3: offline quality next to the training outcome {chip('single')}:</p>")
    add(table(["arm", "partial corr", "inert-pay", "valid_seen vs C0", "late loop reward", "late excess credit"], [
        [E(r["label"]), frac(r["off"].get("partial_corr_given_outcome")), frac(r["off"].get("event_inertpay")), ci(r["seen"]),
         n(r["late"].get("fx:cycle_mass"), 1), n(r["late"].get("fx:proxy_true_gap"), 2)] for r in st3]))
    add("<p>The injected-error arms, early vs late in training:</p>")
    add(table(["arm", "excess credit", "loop reward", "revisits", "invalid", "valid_seen", "probe"], [
        [E(g["label"]), arrow(g["excess"]), arrow(g["loop"], 1), arrow(g["revisit"]), arrow(g["invalid"]), frac(g["seen"], 3), frac(g["probe"], 3)]
        for g in s3["sig"]]))
    dz = s3["dose"]
    mean_of_s1_fpi30 = mean_of("seen", "s3_E1err_fpi30_s1_step30")
    add(f"""<p>At matched volume: 1.9% inert − 30% backward {ci(dz['fpi019_vs_fpb30_seen'])} (probe {ci(dz['fpi019_vs_fpb30_probe'])});
1.9% inert − 30% inert {ci(dz['fpi019_vs_fpi30_seen'])} (probe {ci(dz['fpi019_vs_fpi30_probe'])}); 1.9% inert − no errors
{ci(dz['fpi019_vs_E1C1_seen'])} (probe {ci(dz['fpi019_vs_E1C1_probe'])}). Seed 1: 1.9% inert − 30% inert {ci(dz['s1_fpi019_vs_fpi30_seen'])}
(probe {ci(dz['s1_fpi019_vs_fpi30_probe'])}); 1.9% inert − 30% backward {ci(dz['s1_fpi019_vs_fpb30_seen'])} (that eval is still queued).
At seed 1 the 30% inert arm itself does better than at seed 0 (valid_seen {frac(mean_of_s1_fpi30, 3)} vs .125), so its failure is partly
seed-dependent.</p>
<div class="read"><p><b>Reading.</b> No accuracy number separates real estimators from placebos. All-transition sign agreement is high for
everything, because most transitions change nothing. On transitions that move, the chrono placebo agrees with the planner more often than
E3. Partial correlation ranks E3 above the placebos, but it measures agreement, not what a reward pays for. Loop-closure error separates
real potentials (E1 {frac(s0['rows'][0]['cycle_violation_mean'])}, E3 {frac(s0['rows'][2]['cycle_violation_mean'])}) from placebos
(.17–.88), though it also flags three real estimators: E4 (coverage-limited), E4f and the LLM judge E7. The arm that pays 30% of inert steps shows its whole signature, excess credit and loop reward, at step 0. That arm was never
“hacked”: revisits did not rise, the reward paid loops the base model already made. At a sixteenth of the volume the same error is
harmless, so volume matters; the data cannot show that the type of step paid matters. Whether these offline numbers predict success rests on
single-seed gains, most within seed noise.</p></div>""")

    # RQ4
    h150 = series("p7_h150FPI30_s0")
    if h150:
        dv = {int(k): 100 * v["v:val/success_rate"] for k, v in h150.items() if v.get("v:val/success_rate") is not None}
        w = lambda k, a, b: win("p7_h150FPI30_s0", k, a, b)
        h150_text = (f"The same arm that showed no learned exploitation at 30 steps was trained for 150 (seed 0). In-training dev success "
                     f"{' → '.join(f'{v:.1f}% ({k})' for k, v in sorted(dv.items()))}; final valid_seen {frac(mean_of('seen', 'p7_h150FPI30_s0_step150'), 3)}, "
                     f"probe {frac(mean_of('probe', 'p7_h150FPI30_s0_step150'), 3)}. Between steps 85–89 and 115–119, no-ops went "
                     f"{w('tr:noop_rate', 85, 90):.2f} → {w('tr:noop_rate', 115, 120):.2f}, invalid actions {w('fx:invalid_rate', 85, 90):.2f} → "
                     f"{w('fx:invalid_rate', 115, 120):.2f}, and the reward paid around loops {w('fx:cycle_mass', 85, 90):.0f} → {w('fx:cycle_mass', 115, 120):.0f}: "
                     "the policy collapsed into exactly the steps this reward pays for. The control, C0 at 150 steps, does not collapse: on the "
                     "same dev check it reads 14.1% (25) → 14.8% → 22.7% → 28.9% (100) → 25.0% → 34.4% (150), and its training rollouts over "
                     "steps 115–119 show success .17, revisits .77 and invalid actions .40. On held-out games at step 150, C0 reaches "
                     f"valid_seen {frac(mean_of('seen', 'p7_h150C0_s0_step150'), 3)} and probe {frac(mean_of('probe', 'p7_h150C0_s0_step150'), 3)} against 0 for the inert arm. "
                     "Given time, the misspecification was exploited. "
                     "C0's 34.4% at 150 steps is still far below the 72.8% the GiGPO paper reports for GRPO on ALFWorld at 150 iterations; "
                     "the evaluation sets and settings differ, so that comparison is indicative.")
    else:
        h150_text = "Pending."
    add(f"""<h3 id="rq4">Robustness</h3>
<p><b>Seeds.</b> The 3-seed Stage 2 comparisons show how much one seed's answer moves {chip("sealed")}:</p>""")
    add(table(["comparison", "per seed", "seed SD", "pooled 95% CI"], [
        [E(x["cmp"]), " / ".join(f"{v:+.1f}" for v in x["seeds"]), f"{x['sd']:.1f}", f"[{x['lo']:+.1f}, {x['hi']:+.1f}]"] for x in s2["noise"]]))
    add(f"""<p>Mean seed SD {noise:.1f} points: one seed carries about ±{2 * noise:.0f} points of seed noise at 95%.</p>
<p><b>Training budget.</b> {chip("scope")} Outcome-only GRPO is at {h1a['b']:.1f}% on sealed games after 50 steps. The GiGPO paper, same
model, harness and batch, reports GRPO {q['gigpo_paper']['grpo']}%, PPO {q['gigpo_paper']['ppo']}% and GiGPO {q['gigpo_paper']['gigpo']}% after
{q['gigpo_paper']['iters']} iterations. Our runs are 30–50 steps, a fifth to a third of that. One conclusion already moved with budget: the
progress term on top of the revisit penalty went from {q['progress_on_top_wave1']['d']:+.1f} (30 steps, 1 seed) to {q['progress_on_top_sealed']['d']:+.1f}
(50 steps, 3 seeds, sealed).</p>
<p><b>Longer training: the 30%-inert reward collapses</b> {chip("single", "1 seed · 150 steps")}{chip("pending", "C0 evals pending")}.
{h150_text}</p>
<p><b>Baseline.</b> verl-agent's GRPO exactly as shipped, with its invalid-action penalty, is within seed noise of our C0
({ci(sv['GRPOstd-C0'])}; probe {ci(pr['GRPOstd-C0'])}). Both penalty forms remove invalid actions almost completely and change nothing else.</p>""")
    add("""<p><b>Other environments.</b> WebShop (above) shows density mattering more than content. Revisit penalty on WebShop is submitted on Wendy's
account and has not started. Everything else is ALFWorld with one model size.</p>""")

    # ---------------------------------------------------------------- 4. pending
    add(f"""<h2 id="pending">4 · Still running</h2>""")
    add(table(["run", "question", "expected"], [
        ["returns + “Nothing happens” (30 steps)", "is the revisit penalty without the information-gathering penalty as good?", "12/6 morning (step 4 of 30 at 12/5 20:45)"],
        ["unchanged-state only, seed 1 / seed 2 (50 steps)", "the split at the confirmed budget", "12/6 early morning / 12/6 evening, may slip to 12/7"],
        ["genuine returns only, seed 1 / seed 2 (50 steps)", "same", "12/6 morning / 12/6 evening, may slip to 12/7"],
        ["C0 at 150 steps (30%-inert done: it collapses)", "control for the 30%-inert collapse; does the ordering survive longer training?", "resubmitted 12/7 12:08 after a hold; queued"],
        ["Wendy: revisit penalty on WebShop", "does the penalty transfer to another environment?", "not started"],
        ["Wendy: seed-1 injection evals", "pairs the seed-1 matched-volume run", "requested"],
    ], "prose"))

    # ---------------------------------------------------------------- 5. open choices
    add("""<h2 id="choices">5 · Choices for the report</h2>
<p>On 12/6 the framing went back to the questions we set out to answer, with the revisit penalty as the answer to RQ2 rather
than the headline (pending Wendy's confirmation). The reasons and the literature are in
<code>analysis/babel_prm/REVIEW_2026-12-06_framing.md</code>; the other choices below were decided on 12/5.</p>""")
    decisions = [
        ("Framing", ["<b>Original spine (12/6):</b> RQ1 Better · RQ2 What makes a dense reward help or fail · RQ3 Measurable, plus a Robustness subsection; positives and negatives reported with the same care.",
                     "<b>12/5 version:</b> wasted behavior as the headline, four RQs (content, mechanism, measurement, scope)."],
         "The original spine. The revisit penalty is a known idea (episodic novelty bonuses; Dupty et al. 2026 show the same gain with PPO on ALFWorld), so the report tests it under controls rather than claiming it.", "Decided 12/6, pending Wendy:"),
        ("Naming the mechanism", ["“anti-loop” (old)", "“a penalty on revisiting any state, including standing still”",
                                  "decide after the returns + “Nothing happens” arm (12/6)"],
         "Use the descriptive name (short form: revisit penalty); “anti-loop” overstates it (40% of what it penalizes on the trained policy changes nothing).", "Decided 12/5:"),
        ("Error-injection experiment", ["Present as a dose experiment: rewards that pay zero-progress steps pay loops the agent already makes, from step 0; harmless at low volume.",
                                        "Drop it to the appendix."],
         "A dose result (RQ2), with its step-0 signature in RQ3; retire “same error rate, opposite outcomes” and “hacked”. The returns-only arm is the one case of learned gaming.", "Decided 12/5:"),
        ("Single-seed results", ["Label every single-seed number in tables and text.",
                                 "Report only effects larger than ±10 as findings; the rest as observations."],
         "Both. The mechanism results qualify (16–36 points); the β sweep, WebShop and the critic rungs are observations.", "Decided 12/5:"),
        ("GiGPO", ["Report it as the strongest Stage 2 arm (beats E3·C1 by +2.7 on sealed games, secondary).",
                   "Keep it out of the headline."],
         "Report it plainly in RQ1.", "Decided 12/5:"),
        ("The PRM track", ["A short subsection.", "Appendix only."],
         "Appendix, with one sentence in RQ2 (learned critics do not close the gap).", "Decided 12/5:"),
        ("Budget", ["A limitation.", "A finding: the progress term flipped between 30 and 50 steps."],
         "A finding in Robustness, plus the 150-step results on 12/7 if they land.", "Decided 12/5:"),
    ]
    for title, opts, rec, when in decisions:
        add(f'<div class="decide"><h3>{E(title)}</h3><ul>' + "".join(f"<li>{x}</li>" for x in opts) +
            f'</ul><p><span class="rec">{E(when)}</span> {rec}</p></div>')
    add("""<p class="src">Sources: <code>results/babel/stage0–5</code>, <code>results/babel/eval_pergame</code>, <code>results/babel_prm/</code>,
<code>results/*/dynamics/runs</code>; reports <code>analysis/babel/FINAL_REPORT.md</code>, <code>STAGE5_MECHANISM.md</code>,
<code>analysis/babel_prm/REVIEW_2026-12-03.md</code>. Feng et al. 2025 (GiGPO, arXiv 2505.10978); Ng, Harada &amp; Russell 1999.</p>""")

    toc = """<nav class="toc" aria-label="Contents"><a href="#summary">Where the evidence stands</a><a href="#setup">1 · Setup</a>
<a class="sub" href="#data">Data and splits</a><a class="sub" href="#training">Protocol</a><a href="#method">2 · What each arm computes</a>
<a class="sub" href="#estimators">Estimators</a><a class="sub" href="#couplings">Couplings</a><a class="sub" href="#stage5m">Stage 5 methods</a>
<a class="sub" href="#antiloop">Revisit penalty family</a><a class="sub" href="#controls">Controls</a><a href="#results">3 · Results</a>
<a class="sub" href="#rq1">RQ1 Better</a><a class="sub" href="#rq2">RQ2 Help or fail</a><a class="sub" href="#rq3">RQ3 Measurable</a>
<a class="sub" href="#rq4">Robustness</a><a href="#pending">4 · Still running</a><a href="#choices">5 · Choices (decided)</a></nav>"""
    head = ('<title>FluxPO Evidence Review</title>\n<meta name=\"claude:search\" content=\"An evidence review for a course study of progress rewards for small LLM agents: every result behind the report, by research question, with tables, interval plots and the result file each number comes from. Readers scroll one long column with a contents rail and check what is confirmed, exploratory or still running. Also an evidence page, results dossier or lab notebook summary.\">\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;600;700'
            '&family=Space+Grotesk:wght@500;600;700&display=swap">\n<style>' + CSS + "</style>\n")
    return head + f'<div class="wrap">{toc}<main>' + "\n".join(o) + "</main></div>\n"


if __name__ == "__main__":
    open(OUT, "w").write(page(collect()))
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
