"""Build project_hours_slides.pptx (7-minute talk). Run: python3 build_slides.py"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

NAVY = RGBColor(0x1F, 0x2A, 0x44)
TEAL = RGBColor(0x0E, 0x7C, 0x86)
GREY = RGBColor(0xF1, 0xF4, 0xF8)
MID = RGBColor(0x5B, 0x66, 0x7A)
RED = RGBColor(0xB2, 0x3A, 0x48)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def text(slide, x, y, w, h, paras, size=18, color=NAVY, bold=False, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """paras: str or list of str / (str, dict) ; dict keys: size,bold,color,bullet"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        opt = {}
        if isinstance(p, tuple):
            p, opt = p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.space_after = Pt(opt.get("after", 6))
        bullet = opt.get("bullet", False)
        run = para.add_run()
        run.text = ("• " if bullet else "") + p
        run.font.size = Pt(opt.get("size", size))
        run.font.bold = opt.get("bold", bold)
        run.font.color.rgb = opt.get("color", color)
        run.font.name = "Calibri"
    return tb


def box(slide, x, y, w, h, fill=GREY, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.04
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def header(slide, tag, title, n):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = TEAL; bar.line.fill.background()
    text(slide, 0.5, 0.28, 8.0, 0.4, tag, size=14, color=TEAL, bold=True)
    text(slide, 0.5, 0.62, 12.3, 0.9, title, size=30, bold=True)
    text(slide, 12.2, 7.05, 0.8, 0.3, str(n), size=12, color=MID, align=PP_ALIGN.RIGHT)


def table(slide, x, y, w, rows, col_w, size=12, row_h=0.4, head_fill=NAVY):
    nrows, ncols = len(rows), len(rows[0])
    gs = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w), Inches(row_h * nrows))
    t = gs.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, r in enumerate(rows):
        for j, val in enumerate(r):
            c = t.cell(i, j)
            c.text = ""
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = val
            run.font.size = Pt(size)
            run.font.name = "Calibri"
            run.font.bold = (i == 0) or (j == 0)
            run.font.color.rgb = WHITE if i == 0 else NAVY
            c.fill.solid()
            c.fill.fore_color.rgb = head_fill if i == 0 else (GREY if i % 2 else WHITE)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
    return t


# ---------------------------------------------------------------- 1 title
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
text(s, 0.8, 1.7, 11.8, 1.6, "Can a Better Reward Make Small Agents Learn Better?", size=44, color=WHITE, bold=True)
text(s, 0.8, 3.5, 11.8, 1.2, "A better credit-assignment reward for agentic RL on small models: does it help stably, generalize, and avoid reward hacking?", size=24, color=RGBColor(0xBF, 0xE3, 0xE6))
text(s, 0.8, 5.5, 11.8, 1.2, ["11-768 AI Agents · Project Hours · Nov 5, 2026", "Team 30: Wendy Wu, Hanyu Zhou · TA: Aditya Soni"], size=18, color=WHITE)

# ---------------------------------------------------------------- 2 topic
s = prs.slides.add_slide(BLANK)
header(s, "1 · RESEARCH TOPIC", "Can a better reward make a small agent learn better, stably, without hacking?", 2)
box(s, 0.5, 1.9, 5.6, 4.7)
text(s, 0.75, 2.0, 5.2, 0.5, "Why it matters", size=24, bold=True, color=TEAL)
text(s, 0.75, 2.7, 5.2, 3.8, [
    ("One reward after tens to hundreds of turns: credit is the bottleneck", {"bullet": True, "after": 14}),
    ("Dense progress rewards are everywhere, but hard to compare and rarely tested for hacking", {"bullet": True, "after": 14}),
    ("Small models: cheap to repeat, sensitive to a bad signal", {"bullet": True}),
], size=21)
box(s, 6.4, 1.9, 6.45, 4.7, fill=RGBColor(0xE4, 0xF3, 0xF4))
text(s, 6.65, 2.0, 6.0, 0.5, "Five questions", size=24, bold=True, color=TEAL)
text(s, 6.65, 2.7, 6.0, 3.8, [
    ("1  Better? Beats outcome-only and published designs", {"after": 12}),
    ("2  Real signal? Content, not position", {"after": 12}),
    ("3  Not hacked? No loops, detours, proxy gaming", {"after": 12}),
    ("4  Learns better? Faster and steadier", {"after": 12}),
    ("5  Generalizes? Unseen games, other environment, size, optimizer", {}),
], size=20)

# ---------------------------------------------------------------- 3 related work: peer-reviewed
s = prs.slides.add_slide(BLANK)
header(s, "2 · RELATED WORK (PEER-REVIEWED)", "Credit assignment for agents: established work", 3)
table(s, 0.5, 1.9, 12.35, [
    ["Work", "Venue", "Idea"],
    ["SSA (poster 152187)", "NeurIPS 2026", "Value-aware state matching for step credit"],
    ["HiPER (2602.16165)", "ICML 2026", "Hierarchical policy with explicit credit"],
    ["BEACON (2605.06078)", "ICML 2026", "Milestones against credit misattribution"],
    ["IGPO (2510.14967)", "ICLR 2026", "Turn-level information-gain reward"],
    ["GiGPO (2505.10978)", "NeurIPS 2025", "State-grouped step credit; our main baseline"],
], [4.0, 2.4, 5.95], size=20, row_h=0.75)
text(s, 0.5, 6.5, 12.3, 0.4, "Venues as recorded in our literature index.", size=13, color=MID)

# ---------------------------------------------------------------- 3b related work: recent
s = prs.slides.add_slide(BLANK)
header(s, "2 · RELATED WORK (PREPRINTS)", "Recent preprints: closest to our idea", 4)
table(s, 0.5, 1.9, 12.35, [
    ["Work", "Idea", "Takeaway"],
    ["ProCredit (2609.27532)", "Turn reward = change in verifiable progress", "AppWorld 71.5 vs GRPO 66.3"],
    ["Tev (2610.18868)", "Exact-oracle progress at episode end", "Gains on science tasks"],
    ["Dark Room (2607.21273)", "Dense prediction reward under GRPO", "Collapses on ALFWorld; placebo ≈ real"],
    ["Credit Without Ground Truth (2608.19760)", "Audit of learned step credit", "Not better than a shuffled copy"],
], [4.4, 4.4, 3.55], size=19, row_h=0.8)
text(s, 0.5, 6.0, 12.3, 0.5, "Preprints with a controlled comparison; not yet peer-reviewed.", size=13, color=MID)

# ---------------------------------------------------------------- 4 gap
s = prs.slides.add_slide(BLANK)
header(s, "2 · RELATED WORK", "The gap: how to tell a reward really works", 5)
box(s, 0.5, 1.9, 6.0, 4.7)
text(s, 0.75, 2.0, 5.6, 0.5, "Unsettled", size=24, bold=True, color=RED)
text(s, 0.75, 2.7, 5.6, 3.8, [
    ("No matched comparison on one oracle and one budget", {"bullet": True, "after": 14}),
    ("No placebo test for an exact planner signal", {"bullet": True, "after": 14}),
    ("Hacking and training dynamics rarely measured", {"bullet": True}),
], size=21)
box(s, 6.8, 1.9, 6.05, 4.7, fill=RGBColor(0xE4, 0xF3, 0xF4))
text(s, 7.05, 2.0, 5.6, 0.5, "Our contribution", size=24, bold=True, color=TEAL)
text(s, 7.05, 2.7, 5.6, 3.8, [
    ("A more effective way to measure whether a reward works", {"bullet": True, "after": 14}),
    ("Placebos, guard ablations, held-out and cross-environment tests", {"bullet": True, "after": 14}),
    ("Tests the Dark Room collapse directly", {"bullet": True}),
], size=21)

# ---------------------------------------------------------------- 5 approach
s = prs.slides.add_slide(BLANK)
header(s, "3 · PROPOSED APPROACH", "Candidate reward: outcome first, progress as a bounded term", 6)
box(s, 0.5, 1.9, 12.35, 1.5, fill=NAVY)
text(s, 0.8, 2.0, 11.8, 1.3, [
    ("A  =  A_outcome  +  β · progress ,      β < 1/2", {"size": 30, "bold": True, "color": WHITE}),
    ("progress = change in planner distance to the goal", {"size": 18, "color": RGBColor(0xBF, 0xE3, 0xE6)}),
], size=18)
text(s, 0.5, 3.65, 12.3, 2.3, [
    ("Success always stays above failure", {"bullet": True, "after": 12}),
    ("Loops earn nothing: a closed cycle sums to zero", {"bullet": True, "after": 12}),
    ("Missing label: fall back to outcome-only", {"bullet": True}),
], size=24)
text(s, 0.5, 5.95, 12.3, 0.5, "Ablate:  content · placement · coupling · guard · optimizer (GRPO, DAPO, GSPO)", size=18, color=TEAL, bold=True)
text(s, 0.5, 6.5, 12.3, 0.5, "Credit rule shared with ProCredit and Tev. The reward may evolve (v1 → v2).", size=16, color=RED)

# ---------------------------------------------------------------- 6 key experiment
s = prs.slides.add_slide(BLANK)
header(s, "3 · PROPOSED APPROACH", "The experiment: one oracle, matched budget, placebos and rivals", 7)
table(s, 0.5, 1.9, 7.3, [
    ["Arm", "What it is", "Tests"],
    ["A0", "Outcome-only GRPO", "floor"],
    ["A1", "Candidate reward", "treatment"],
    ["A5", "Shuffled progress", "content vs magnitude"],
    ["A7", "Turn index only", "position"],
    ["A2 · A3", "ProCredit-style · Tev-style", "rival designs"],
    ["A4", "GiGPO", "baseline"],
], [1.2, 3.4, 2.7], size=18, row_h=0.62)
box(s, 8.1, 1.9, 4.75, 4.6)
text(s, 8.3, 2.0, 4.4, 0.5, "A real improvement", size=22, bold=True, color=TEAL)
text(s, 8.3, 2.6, 4.4, 3.8, [
    ("Beats outcome-only on held-out games", {"bullet": True, "after": 10}),
    ("Beats the placebos", {"bullet": True, "after": 10}),
    ("No hacking signal", {"bullet": True, "after": 10}),
    ("Holds on another environment, size, optimizer", {"bullet": True}),
], size=18)

# ---------------------------------------------------------------- 7 experimental plan
s = prs.slides.add_slide(BLANK)
header(s, "4 · EXPERIMENTAL PLAN", "Tasks, baselines and metrics (prone to change)", 8)
cols = [
    ("Tasks and models", ["ALFWorld (main, exact planner)", "ScienceWorld, Sokoban; WebShop if feasible", "Qwen2.5-3B, 1.5B for sweeps", "Progress signal: exact planner first; estimated progress if compute allows"]),
    ("Baselines", ["Outcome-only GRPO", "GiGPO, ProCredit, Tev", "GRPO vs DAPO vs GSPO", "At least 3 seeds"]),
    ("Metrics", ["Held-out success, paired CI", "Hacking: cycles, backtracking, proxy vs true", "Dynamics: entropy, length, zero-advantage fraction"]),
]
for i, (h, items) in enumerate(cols):
    x = 0.5 + i * 4.15
    box(s, x, 1.9, 4.0, 4.7)
    text(s, x + 0.2, 2.0, 3.6, 0.5, h, size=22, bold=True, color=TEAL)
    text(s, x + 0.2, 2.7, 3.6, 3.8, [(t, {"bullet": True, "after": 12}) for t in items], size=18)

# ---------------------------------------------------------------- 8 compute
s = prs.slides.add_slide(BLANK)
header(s, "4 · EXPERIMENTAL PLAN", "Budget fit and timeline", 9)
table(s, 0.5, 1.9, 7.4, [
    ["Tier", "Content", "Runs"],
    ["P0", "4 arms × 3 seeds on ALFWorld 3B", "12"],
    ["P1", "Other arms, hacking, ScienceWorld, optimizers", "32"],
    ["P2", "Estimated progress, WebShop, larger model (cut first)", "23"],
], [1.0, 5.4, 1.0], size=18, row_h=0.7)
text(s, 0.5, 4.9, 7.4, 1.8, [
    ("Babel: up to 8 GPUs per node, resumable jobs", {"bullet": True, "after": 10}),
    ("Training uses no API", {"bullet": True, "after": 10}),
    ("Cost per run measured in week 1", {"bullet": True}),
], size=18)
box(s, 8.2, 1.9, 4.65, 4.7)
text(s, 8.4, 2.0, 4.3, 0.5, "Timeline", size=22, bold=True, color=TEAL)
text(s, 8.4, 2.6, 4.3, 3.9, [
    ("Nov 5–11  setup, smoke test", {"after": 10}),
    ("Nov 12–18  main runs", {"after": 10}),
    ("Nov 19–25  more arms, figures", {"after": 10}),
    ("Nov 26–Dec 1  freeze, poster", {"after": 14}),
    ("Wendy: method, training. Hanyu: environments, evaluation.", {"bold": True, "size": 16}),
], size=18)

# ---------------------------------------------------------------- speaker notes from SPEAKER_SCRIPT.md
import re, os
script = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SPEAKER_SCRIPT.md"), encoding="utf-8").read()
sections = re.split(r"\n## Slide (\d+)", script)
for k in range(1, len(sections), 2):
    n = int(sections[k]); body = sections[k + 1]
    en = re.search(r"\*\*EN:\*\*(.*?)\n\n", body, re.S)
    zh = re.search(r"\*\*中:\*\*(.*?)\n\n", body, re.S)
    if not en:
        continue
    notes = prs.slides[n - 1].notes_slide.notes_text_frame
    notes.text = en.group(1).strip()

prs.save("project_hours_slides.pptx")
print("saved")
