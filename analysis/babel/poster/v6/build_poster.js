// FluxPO poster v4_e4 — 48 x 36 in landscape, one slide. v3's content, tightened for reading at poster distance:
//  * ~700 words, body 26-28 pt, captions and chart labels 21-24 pt;
//  * the error-injection experiment is the anchor (row A, two columns wide) with the strength check beside it;
//  * from Wendy's poster: kicker line, one-sentence thesis, "measure these three" box, the gate scatter, the forest
//    plot that reports the null, the coverage trap, and the setup / honesty / limits footer;
//  * kept from v3: problem and RQs, an evidence label on every result, intervals; one name per quantity.
// Data: poster_data.json (extract_data.py); charts: figures/*.png (make_figure_pngs.py).
//   NODE_PATH=<dir with pptxgenjs> node analysis/babel_prm/poster/v4_e4/build_poster.js <out.pptx> <apply_theme.js path>
const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "poster_data.json"), "utf8"));
const OUT = process.argv[2];
const { applyTheme } = require(process.argv[3]);

const HEX = { red: "C41230", ink: "1F1F1F", iron: "6D6E71", card: "F3F3F3", sky: "007BC0", gray: "A7A8AA",
              dark: "3C3C3E", tint: "FBE9EC", line: "D9D9D9", white: "FFFFFF", teal: "008F91" };
const FONT = "Open Sans";
const THEME = { name: "CMU Poster v4", headFontFace: FONT, bodyFontFace: FONT,
  colors: { dk1: HEX.ink, lt1: HEX.white, dk2: HEX.iron, lt2: HEX.card, accent1: HEX.red, accent2: HEX.sky, accent3: HEX.teal,
            accent4: HEX.iron, accent5: HEX.gray, accent6: "043673", hlink: HEX.sky, folHlink: "043673" } };

const pres = new pptxgen();
pres.defineLayout({ name: "POSTER_48x36", width: 48, height: 36 });
pres.layout = "POSTER_48x36";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Designing Progress Rewards: Which Ones Help, Which Get Hacked — FluxPO poster";
pres.author = "Hanyu Zhou, Wendy Wu";
pres.company = "Carnegie Mellon University";
const C = pres.SchemeColor;

const M = 0.75, COLW = 15.0, GUT = 0.75, COLX = [M, M + COLW + GUT, M + 2 * (COLW + GUT)];
const GAP = 0.4, PAD = 0.45, FULLW = 48 - 2 * M;

pres.defineSlideMaster({ title: "POSTER", background: { color: HEX.white }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: M, y: 0.92, w: 30.6, h: 2.45, fontSize: 76, bold: true,
    color: C.accent1, align: "left", valign: "top", margin: 0, lineSpacingMultiple: 0.95 }, text: "" } } ] });
pres.addSection({ title: "Poster" });
const s = pres.addSlide({ masterName: "POSTER", sectionTitle: "Poster" });

let n = 0; const nm = (b) => `${b}_${++n}`;
const text = (runs, x, y, w, h, o = {}) => s.addText(runs, Object.assign({ x, y, w, h, fontSize: 28, color: C.text1,
  valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 6, objectName: nm("text") }, o));
const rect = (x, y, w, h, fill, o = {}) => s.addShape(o.shape || pres.shapes.ROUNDED_RECTANGLE, Object.assign({ x, y, w, h,
  rectRadius: o.r ?? 0.15, fill: { color: fill }, line: o.line || { color: fill, width: 0 }, objectName: nm(o.name || "box") }, o.extra || {}));
function figure(file, x, y) {                    // a chart image at its own size (300 dpi), read from the PNG header
  const p = path.join(__dirname, "figures", file), b = fs.readFileSync(p);
  const w = b.readUInt32BE(16) / 300, h = b.readUInt32BE(20) / 300;
  s.addImage({ path: p, x, y, w, h, objectName: nm("figure") });
  return { w, h };
}
function card(x, w, y, h, num, heading, o = {}) {
  rect(x, y, w, h, o.fill || C.background2, { r: 0.25, name: `card${num ?? "C"}` });
  let hx = x + PAD;
  if (num !== null) {
    s.addShape(pres.shapes.OVAL, { x: x + PAD - 0.05, y: y + 0.33, w: 0.86, h: 0.86, fill: { color: C.accent1 },
      line: { color: C.accent1, width: 0 }, objectName: nm("badge") });
    s.addText(String(num), { x: x + PAD - 0.05, y: y + 0.33, w: 0.86, h: 0.86, fontSize: 32, bold: true, color: C.background1,
      align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: nm("badgeNum") });
    hx = x + PAD + 1.05;
  }
  s.addText(heading, { x: hx, y: y + 0.28, w: x + w - PAD - hx, h: 0.95, fontSize: 38, bold: true,
    color: o.headColor || C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: nm("heading") });
  return { x: x + PAD, y: y + 1.5, w: w - 2 * PAD, bottom: y + h - 0.35 };
}
const EVID = { confirm: HEX.teal, explore: HEX.iron, offline: HEX.iron };
function evidence(c, kind, msg) {               // filled dot = preregistered, open dot = exploratory, square = offline
  const col = EVID[kind], d = 0.3, yy = c.y - 0.14;
  s.addShape(kind === "offline" ? pres.shapes.RECTANGLE : pres.shapes.OVAL, { x: c.x, y: yy + 0.1, w: d, h: d,
    fill: { color: kind === "explore" ? HEX.white : col }, line: { color: col, width: 2.5 }, objectName: nm("evidenceMark") });
  text(msg, c.x + d + 0.2, yy, c.w - d - 0.2, 0.52, { fontSize: 22, bold: true, color: col, valign: "middle", objectName: nm("evidence") });
  return c.y + 0.55;
}
function takeaway(c, y, h, msg) {
  rect(c.x, y, c.w, h, HEX.tint, { r: 0.12, name: "takeawayBox" });
  text([{ text: "Takeaway  ", options: { bold: true, color: C.accent1 } }, { text: msg }], c.x + 0.3, y + 0.1, c.w - 0.6, h - 0.2,
       { fontSize: 27, valign: "middle", objectName: nm("takeaway") });
}
function tile(x, y, w, h, big, label) {
  rect(x, y, w, h, C.background1, { r: 0.12, name: "tile" });
  s.addText(big, { x: x + 0.2, y: y + 0.1, w: w - 0.4, h: h * 0.47, fontSize: 52, bold: true, color: C.accent1,
    valign: "middle", margin: 0, isTextBox: true, fit: "none", objectName: nm("tileBig") });
  s.addText(label, { x: x + 0.2, y: y + 0.1 + h * 0.47, w: w - 0.4, h: h * 0.53 - 0.2, fontSize: 22, color: C.text1,
    valign: "top", margin: 0, isTextBox: true, objectName: nm("tileLabel") });
}
const sg = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(1);
const B = (t, o = {}) => ({ text: t, options: Object.assign({ bold: true }, o) });
const T = (t, o = {}) => ({ text: t, options: o });

// ======================================================================== HEADER
text("PROGRESS REWARDS FOR A 1.5B LLM AGENT  ·  ALFWORLD  ·  MAIN TEST PREREGISTERED", M, 0.38, 30.6, 0.5,
     { fontSize: 22, bold: true, color: C.accent1, charSpacing: 2, valign: "middle" });
s.addText("Designing Progress Rewards:\nWhich Ones Help, Which Get Hacked", { placeholder: "title" });
text([B("Hanyu Zhou  ·  Wendy Wu"), T("      Carnegie Mellon University  ·  11-768 AI Agents", { color: C.text2 })],
     M, 3.45, 30.6, 0.65, { fontSize: 30, valign: "middle" });
// "measure these three" (adapted from Wendy's header)
const bx = COLX[2], by = 0.4, bh = 3.95;
rect(bx, by, COLW, bh, C.accent1, { r: 0.2, name: "measureBox" });
text("MEASURE THESE THREE, BEFORE TRAINING", bx + 0.45, by + 0.25, COLW - 0.9, 0.5,
     { fontSize: 22, bold: true, color: C.background1, charSpacing: 2, valign: "middle" });
const MEAS = [["Inert-pay", "does it pay steps that don't change the distance to the goal?", 5.4],
              ["Recall", "how much real progress does it pay for?", 4.2], ["Loop closure", "does its score return after a loop?", 4.0]];
let mx = bx + 0.45;
MEAS.forEach(([k, v, w]) => {
  text(k, mx, by + 0.8, w, 0.62, { fontSize: 34, bold: true, color: C.background1, valign: "middle" });
  text(v, mx, by + 1.45, w, 0.95, { fontSize: 24, color: C.background1 });
  mx += w + 0.25;
});
text([B("Accuracy is not one of them. "), T("All three are measured on a sample of episodes against a reference for true "
      + "progress (here, an exact planner).", { bold: false })], bx + 0.45, by + 2.5, COLW - 0.9, 1.3,
     { fontSize: 22, italic: true, color: C.background1, valign: "middle" });
s.addShape(pres.shapes.RECTANGLE, { x: M, y: 4.55, w: FULLW, h: 0.06, fill: { color: C.accent1 }, line: { color: C.accent1, width: 0 }, objectName: "rule" });
// "same error rate" does not hold: the two injections corrupt 30% of different populations, and inert
// transitions are 87% of the total against 5.5% backward, so one arm corrupts 26% of all steps and the
// other 1.7%. What separates them is which steps they pay for, which is what the banner now says.
text([T("Two corrupted progress rewards had opposite outcomes: one helped, the other "), B("paid for standing still", { color: C.accent1 }), T(". "),
      T("Three numbers measured before training predicted which; accuracy did not.", { color: C.text2 })],
     M, 4.7, FULLW, 0.8, { fontSize: 32, valign: "middle" });

const TOP = 5.75, HA = 13.95, YB = TOP + HA + GAP, FOOT = 33.9, HB = FOOT - 0.35 - YB;

// ======================================================================== ROW A
// 1 Problem (column 1, top)
const HP = 7.2;
let c = card(COLX[0], COLW, TOP, HP, 1, "Problem");
text("A small LLM agent rarely succeeds on long tasks, so outcome-only RL (GRPO [1]) gets almost no signal. "
     + "Dense progress rewards [2, 3] add one, but can be gamed.", c.x, c.y - 0.08, c.w, 1.15, { fontSize: 26 });
const tw = (c.w - 0.6) / 3, mo = D.motivation, ty = c.y + 1.2;
tile(c.x, ty, tw, 1.9, `${Math.round(100 * D.motivation.base_success)}%`, [{ text: "base success of", options: { breakLine: true } }, { text: "Qwen2.5-1.5B" }]);
tile(c.x + tw + 0.3, ty, tw, 1.9, `${mo.allfail}%`, "of task groups fail all 8 attempts");
tile(c.x + 2 * (tw + 0.3), ty, tw, 1.9, `${mo.zero_adv}%`, "of turns get zero learning signal");
const rqy = ty + 2.05;
rect(c.x, rqy, c.w, c.bottom - rqy, C.background1, { r: 0.12, name: "rqBox" });
text([
  B("RQ1  ", { color: C.accent1 }), T("Does a progress reward help on unseen games?", { breakLine: true }),
  B("RQ2  ", { color: C.accent1 }), T("What makes one help, or get gamed?", { breakLine: true }),
  B("RQ3  ", { color: C.accent1 }), T("Can we tell before training?"),
], c.x + 0.3, rqy + 0.05, c.w - 0.6, c.bottom - rqy - 0.1, { fontSize: 26, valign: "middle", paraSpaceAfter: 8 });

// 2 Approach & setup (column 1, below the problem): what a progress reward is, and how it was tested
const yAp = TOP + HP + GAP;
c = card(COLX[0], COLW, yAp, HA - HP - GAP, 2, "Approach & setup");
const fbw = (c.w - 3 * 0.42) / 4, fbh = 1.4;
[["Rollouts", "8 attempts per task"], ["Progress Φ(s)", "estimated per state"], ["Coupling", "into each turn's advantage"],
 ["GRPO update", "policy gradient"]].forEach(([t1, t2], i) => {
  const fx = c.x + i * (fbw + 0.42);
  rect(fx, c.y - 0.1, fbw, fbh, C.background1, { r: 0.1, name: "flowBox", line: { color: i === 1 || i === 2 ? C.accent1 : C.text2, width: 2.5 } });
  s.addText([{ text: t1, options: { bold: true, fontSize: 22, breakLine: true } }, { text: t2, options: { fontSize: 22, color: C.text2 } }],
    { x: fx + 0.06, y: c.y - 0.06, w: fbw - 0.12, h: fbh - 0.08, align: "center", valign: "middle", margin: 0, isTextBox: true,
      color: C.text1, objectName: nm("flowText") });
  if (i < 3) s.addShape(pres.shapes.LINE, { x: fx + fbw + 0.04, y: c.y - 0.1 + fbh / 2, w: 0.34, h: 0, objectName: nm("arrow"),
    line: { color: C.text2, width: 3, endArrowType: "triangle" } });
});
text([B("Compared: "), T("7 estimators, from stage rules to a frozen LLM judge (all audited offline, 4 trained), 6 couplings, "
      + "shuffled placebos, and an exact planner with injected errors.")], c.x, c.y + fbh + 0.1, c.w, 0.82, { fontSize: 22 });
// the three tiers of evidence; their marks are the legend for the label under every result heading
const py = c.y + fbh + 0.95, pw = (c.w - 2 * 0.42) / 3, ph = 1.55;
[["offline", "Offline audit", "1,024 attempts, no training"], ["explore", "Exploratory", "dev games, 1 seed × 30 steps"],
 ["confirm", "Preregistered", "134 held-out games, 3 seeds × 50 steps"]].forEach(([k, t1, t2], i) => {
  const px = c.x + i * (pw + 0.42), col = EVID[k], d = 0.28;
  rect(px, py, pw, ph, C.background1, { r: 0.1, name: "stageBox", line: { color: col, width: 2 } });
  s.addShape(k === "offline" ? pres.shapes.RECTANGLE : pres.shapes.OVAL, { x: px + 0.18, y: py + 0.2, w: d, h: d,
    fill: { color: k === "explore" ? HEX.white : col }, line: { color: col, width: 2.5 }, objectName: nm("stageMark") });
  text(t1, px + 0.58, py + 0.08, pw - 0.66, 0.5, { fontSize: 22, bold: true, color: col, valign: "middle" });
  text(t2, px + 0.18, py + 0.6, pw - 0.3, 0.9, { fontSize: 22 });
  if (i < 2) s.addShape(pres.shapes.LINE, { x: px + pw + 0.04, y: py + ph / 2, w: 0.34, h: 0, objectName: nm("arrow"),
    line: { color: C.text2, width: 3, endArrowType: "triangle" } });
});
text("Qwen2.5-1.5B-Instruct · GRPO in verl-agent [4] · ALFWorld [5] · WebShop [6]", c.x, py + ph + 0.08, c.w, 0.45,
     { fontSize: 22, color: C.text2, valign: "middle" });

// 2 Anchor: the experiment, two columns wide
const AX = COLX[1], AW = COLX[2] + COLW - COLX[1];
// "gamed"/"farmed" both say the policy LEARNED to exploit. It did not: on the inert arm the excess
// credit is 2.37 at step 0 and 2.22 by step 29, the loop reward HALVES (158 -> 72) and the revisit
// rate is flat (.794 -> .774). The reward pays for loops the base policy already makes. That is a
// mis-specified reward, visible before training - which is the better story anyway, since it is what
// makes an offline check possible.
c = card(AX, AW, TOP, HA, 3, "Where the error lands decides whether the reward is usable");
let yy = evidence(c, "explore", "Exploratory · dev games · 1 seed × 30 steps");
// worked example (adapted from Wendy's poster, D145): one real episode with the exact planner's distance after each step
text([T("One real episode, with the exact planner's distance to the goal after each step, and what two rewards would pay for it. "),
      B("Only the one with low inert-pay skips the inert step.")], c.x, yy - 0.02, c.w, 0.5, { fontSize: 23, valign: "middle" });
const STEPS = [["open drawer 1", 8, 8], ["take cd 3", 8, 7], ["go to desk 1", 7, 6], ["move cd 3 to desk 1", 6, 5], ["go to drawer 1", 5, 4]];
const LBW = 3.6, TOTW = 1.1, chg = 0.25;
const chw = (c.w - LBW - 0.2 - TOTW - 0.2 - 4 * chg) / 5, chy = yy + 0.55, chh = 0.72, chx0 = c.x + LBW + 0.2;
const rowh = 0.42, r1 = chy + chh + 0.06, r2 = r1 + rowh;
text("step · distance to goal", c.x, chy, LBW, chh, { fontSize: 22, color: C.text2, valign: "middle" });
text("exact planner pays", c.x, r1, LBW, rowh, { fontSize: 22, bold: true, color: HEX.sky, valign: "middle" });
text("high inert-pay pays", c.x, r2, LBW, rowh, { fontSize: 22, bold: true, color: HEX.red, valign: "middle" });
const totx = chx0 + 5 * chw + 4 * chg + 0.2;
text("total", totx, chy, TOTW, chh, { fontSize: 22, color: C.text2, align: "center", valign: "middle" });
text(String(STEPS.filter(([, a, b]) => b < a).length), totx, r1, TOTW, rowh, { fontSize: 22, bold: true, color: HEX.sky, align: "center", valign: "middle" });
text(String(STEPS.length), totx, r2, TOTW, rowh, { fontSize: 22, bold: true, color: HEX.red, align: "center", valign: "middle" });
STEPS.forEach(([act, d0, d1], i) => {
  const inert = d0 === d1, col = inert ? HEX.red : HEX.sky, cx = chx0 + i * (chw + chg);
  // credit: the exact planner pays the drop in distance; the illustrative high-inert-pay reward also pays the inert step
  text(inert ? "0" : `+${d0 - d1}`, cx, r1, chw, rowh, { fontSize: 22, bold: true, color: inert ? C.text2 : HEX.sky, align: "center", valign: "middle" });
  text("+1", cx, r2, chw, rowh, { fontSize: 22, bold: true, color: inert ? HEX.red : C.text2, align: "center", valign: "middle" });
  rect(cx, chy, chw, chh, HEX.white, { r: 0.1, name: "stepChip", line: { color: col, width: 3 } });
  s.addText([T(act + "   "), B(`${d0} `, { color: col }), { text: "→", options: { fontFace: "Arial", bold: true, color: col } },
             B(` ${d1}`, { color: col }), ...(inert ? [B("   inert", { color: col })] : [])],
    { x: cx + 0.08, y: chy, w: chw - 0.16, h: chh, fontSize: 22, color: C.text1, align: "center", valign: "middle", margin: 0,
      isTextBox: true, objectName: nm("stepText") });
});
text([T("Below, one kind of error at a time is injected into the exact planner. "), B("Loop reward: "), T("credit earned on closed loops. "),
      B("Excess credit: "), T("reported minus true progress.")], c.x, r2 + rowh + 0.1, c.w, 0.55, { fontSize: 23, color: C.text2, valign: "middle" });
const fy = r2 + rowh + 0.7;
let fg = figure("fig_injection.png", c.x - 0.15, fy);
const ix = c.x - 0.15 + fg.w;
text("Is it the reward's strength?", ix + 0.55, fy - 0.12, AX + AW - PAD - ix - 0.55, 0.55, { fontSize: 25, bold: true, valign: "middle" });
figure("fig_beta.png", ix, fy + 0.45);
takeaway(c, fy + fg.h + 0.15, c.bottom - (fy + fg.h + 0.15),
  "Over-paying real moves is tolerated. Paying for inert steps pays for loops the base policy already "
  + "makes \u2014 2.37 excess credit at step 0, before any training \u2014 and the arm never recovers. "
  + "Task-stage rules stay clean up to \u03b2\u00a0=\u00a0.75.");

// ======================================================================== ROW B
// 3 The rule
c = card(COLX[0], COLW, YB, HB, 4, "Three offline numbers sort the rewards");
yy = evidence(c, "offline", "Before training · checked on dev games, 1 seed");
const lw = 2.7, cw2 = (c.w - lw - 0.2) / 2, hh = 0.45, rh = 1.0;
text("recall high", c.x + lw + 0.1, yy, cw2, hh, { fontSize: 22, bold: true, align: "center", color: C.text2, valign: "middle" });
text("recall low", c.x + lw + 0.2 + cw2, yy, cw2, hh, { fontSize: 22, bold: true, align: "center", color: C.text2, valign: "middle" });
[["inert-pay ≈ 0", [["WORKS", HEX.sky, HEX.white, "stage rules · exact · back-pay"], ["SAFE, USELESS", HEX.gray, HEX.ink, "misses 75% · detects 25%"]]],
 ["inert-pay high", [["PAYS LOOPS", HEX.red, HEX.white, "pays inert steps*"], ["HARMFUL", HEX.dark, HEX.white, "shuffled placebos"]]]]
  .forEach(([rl, cs], ri) => {
    const ry = yy + hh + 0.08 + ri * (rh + 0.1);
    text(rl, c.x, ry, lw, rh, { fontSize: 22, bold: true, color: C.text2, valign: "middle" });
    cs.forEach(([lab, fill, ink, ex], k) => {
      const cx = c.x + lw + 0.1 + k * (cw2 + 0.1);
      rect(cx, ry, cw2, rh, fill, { r: 0.1, name: "ruleCell" });
      s.addText([{ text: lab, options: { bold: true, fontSize: 22, breakLine: true } }, { text: ex, options: { fontSize: 22 } }],
        { x: cx + 0.15, y: ry + 0.04, w: cw2 - 0.3, h: rh - 0.08, color: ink, valign: "middle", margin: 0, isTextBox: true, objectName: nm("ruleText") });
    });
  });
const ry2 = yy + hh + 0.08 + 2 * (rh + 0.1) + 0.1;
fg = figure("fig_rule.png", c.x - 0.15, ry2);
text("* Unless its errors cancel around loops (teal): loop closure separates them.", c.x, ry2 + fg.h, c.w, 0.5, { fontSize: 22, color: C.text2 });
takeaway(c, ry2 + fg.h + 0.6, c.bottom - (ry2 + fg.h + 0.6),
  "Together the three sort all 10 trained rewards. The untrained LLM judge is predicted weak but harmless.");

// 4 Accuracy is a gate
c = card(COLX[1], COLW, YB, HB, 5, "Accuracy is a gate, not a dial");
yy = evidence(c, "offline", "Offline audit · gains: dev games, 1 seed");
fg = figure("fig_gate.png", c.x - 0.15, yy - 0.05);
const ag = Object.fromEntries(D.agreement.map((r) => [r.spec, r]));
const f2 = (v) => v.toFixed(2).replace(/^0\./, ".");
text([B("Score only steps that move. "), T(`Over all transitions the shuffled placebos agree ${f2(ag["E1~shuffle"].all)} / ${f2(ag["E3~shuffle"].all)}, `
      + `near task-stage rules' ${f2(ag.E3.all)}; where progress changes: ${f2(ag["E1~shuffle"].moving)} / ${f2(ag["E3~shuffle"].moving)} vs ${f2(ag.E3.moving)}.`)],
     c.x, yy + fg.h + 0.05, c.w, 1.2, { fontSize: 23 });
text([B("Report coverage. "), T(`Hindsight distance scores ${f2(ag.E4.moving)}, but on only ${Math.round(100 * ag.E4.coverage)}% of states; `
      + `made to score all, ${f2(ag.E4f.moving)}.`)], c.x, yy + fg.h + 1.3, c.w, 0.85, { fontSize: 23 });
takeaway(c, yy + fg.h + 2.25, c.bottom - (yy + fg.h + 2.25), "Agreement only screens out signals with no content. Never use it to rank rewards.");

// 5 Held-out test + lessons
const H5 = 8.9;
c = card(COLX[2], COLW, YB, H5, 6, "It holds on unseen games");
yy = evidence(c, "confirm", `Preregistered · ${134} held-out games · 3 seeds × 50 steps`);
// The arm was never named on the poster, so a reader could not tell the confirmed result runs on a
// hand-written rule rather than the planner - which is the study's most useful practical claim.

fg = figure("fig_forest.png", c.x - 0.15, yy - 0.05);
const ho = D.heldout, aq = D.acquisition, ws = D.webshop;
text([B("Arm: task-stage rules", { color: HEX.sky }), T(", no planner. ", { color: C.text1 }), T("Beats its shuffled copy on all 3 seeds. "), T(`Secondary: ${sg(aq.v)} pts on probe games the untrained model never solved. `),
      T(`WebShop (exploratory): ${sg(ws.vs_c0.v)} vs outcome-only, ${sg(ws.vs_chrono.v)} vs a pay-per-turn placebo.`, { color: C.text2 })],
     c.x, yy + fg.h + 0.05, c.w, 1.55, { fontSize: 25 });
takeaway(c, yy + fg.h + 1.65, c.bottom - (yy + fg.h + 1.65),
  `A real signal helps; shuffled, it hurts (${sg(ho.shuffle_vs_base.v)}). Our coupling does not beat the strongest baseline: null, reported as null.`);
const yL = YB + H5 + GAP;
c = card(COLX[2], COLW, yL, FOOT - 0.35 - yL, null, "Lessons", { fill: C.accent1, headColor: C.background1 });
text([
  B("1  Better: "), T("a progress reward helps on unseen games, if its content is real.", { breakLine: true }),
  B("2  Stably: "), T("what breaks a reward is which steps it pays, not its error rate or its strength.", { breakLine: true }),
  B("3  Measurable: "), T("check inert-pay, recall and loop closure before training."),
], c.x, c.y - 0.2, c.w, c.bottom - c.y + 0.2, { fontSize: 27, color: C.background1, paraSpaceAfter: 10, valign: "middle" });

// ======================================================================== FOOTER (adapted from Wendy's)
s.addShape(pres.shapes.RECTANGLE, { x: M, y: FOOT, w: FULLW, h: 0.04, fill: { color: C.text1 }, line: { color: C.text1, width: 0 }, objectName: "footRule" });
const FT = [
  [B("References. "), T("[1] Shao et al. 2024 (GRPO)  [2] Ma et al. 2026 (ProCredit), arXiv:2609.27532  [3] Hu et al. 2026 (Tev), "
     + "arXiv:2610.18868  [4] Feng et al. 2025 (GiGPO, verl-agent)  [5] Shridhar et al. 2021 (ALFWorld)  [6] Yao et al. 2022 (WebShop)")],
  [B("How we kept ourselves honest. "), T("Comparisons, win conditions and exclusion rules were committed before any held-out "
     + "number was read; held-out results were sealed and opened once. The test against the strongest baseline came out null and is reported as null.")],
  // GiGPO beat the primary arm on the same sealed set and was excluded from the pre-registered family by the
  // Stage 1 rule, not by its result. Leaving that out of the poster lets "strongest baseline" read as
  // "nothing beat us", which is not what happened.
  [B("Limits. "), T("One model size, one main environment, 30–50 training steps (prior work: 150–300). Error injection, strength and the "
     + "rule are one seed on dev games; the rule is fit on 10 rewards. The three numbers need a reference for true progress. "),
   B("Native GiGPO, a secondary arm, beats the primary arm on the same sealed set.", { color: C.text1 })],
];
FT.forEach((runs, i) => text(runs, COLX[i], FOOT + 0.12, COLW, 1.75, { fontSize: 22, color: C.text2 }));

pres.writeFile({ fileName: OUT }).then(async () => {
  await applyTheme(OUT, THEME);
  fs.writeFileSync(path.join(path.dirname(OUT), "errbars_v4.json"), "[]");
  console.log("written", OUT);
});
