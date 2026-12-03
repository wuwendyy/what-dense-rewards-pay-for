"""Where Stage 5 wave 2 stands, and what the next action is — one command, no guessing.

The path from "runs are training" to "primary endpoint reported" has several gates, each of which can be the
one that is blocking: steps reached, the merged actor, the unsealed evals, every selected arm x seed finished
(PREREG_v2 §5.1 lets no sealed eval start before that), the committed manifest, hash verification, and only
then the one-shot unseal. This prints the state of each gate per run and names the single next action, so a
hand-over — to Wendy, to another session, or to this one after a break — costs one command instead of an
archaeology session.

It reads queue state, run directories and eval *file existence*. It never opens a sealed eval's contents.

PYTHONPATH=src python -m analysis.stage5_status
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import subprocess

RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
SEL_TXT = f"{RES}/stage5/selection.txt"
MAN = f"{RES}/stage5/sealed_manifest.json"
ENDPOINT = f"{RES}/stage5/primary_endpoint.json"
ALL = "\0all"          # key under which queue() keeps every row, since job names are not unique
SEEDS = (1, 2, 3)
TOTAL_STEPS = 50


def queue():
    try:
        out = subprocess.run(["squeue", "-u", os.environ.get("USER", ""), "-h", "-o", "%j|%T|%N|%M|%i"],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return {}
    # Keyed by job name for the per-run lookup, but several jobs can share a name - the two autopilots do -
    # and a dict would silently keep only the last. ALL keeps every row so counts are right.
    q = {}
    q[ALL] = rows = []
    for line in out.strip().split("\n"):
        if line.count("|") == 4:
            j, st, n, t, jid = line.split("|")
            q[j] = (st, n, t, jid)
            rows.append((j, st, n, t, jid))
    return q


def selected():
    if not os.path.exists(SEL_TXT):
        return []
    return [l.strip() for l in open(SEL_TXT) if l.strip()]


def rate_min_per_step(run):
    """Minutes per training step, measured from this run's own step dumps rather than assumed. Per-step time
    is set by the node (D29, D35, D51), so a rate from another run is not transferable."""
    xs = sorted(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"), key=os.path.getmtime)
    if len(xs) < 3:
        return None
    ts = [os.path.getmtime(x) for x in xs]
    # Measure only the CURRENT contiguous segment. A preempted run sits idle for hours and then resumes
    # from its checkpoint; averaging across that gap charges the stall to the steps. On 2026-12-02
    # s5_B3_MVPO_s3 was reported at 238 min/step and "WILL MISS THE CUT" while it was actually running at
    # 37 - the gap between 12-01 and its 21:31 restart was being divided among the steps. Acting on that
    # number means resubmitting or writing off a healthy run (D56 is the opposite error, and both are
    # expensive). A gap over 6x the local median starts a new segment.
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    if not gaps:
        return None
    med = sorted(gaps)[len(gaps) // 2]
    cut = 0
    for i in range(len(gaps) - 1, -1, -1):
        if med > 0 and gaps[i] > 6 * med:
            cut = i + 1
            break
    seg = ts[cut:]
    if len(seg) < 2:
        seg = ts[-2:]
    span = seg[-1] - seg[0]
    return (span / (len(seg) - 1)) / 60 if span > 0 else None


def stale_exclude_lines(q):
    """Jobs whose frozen --exclude predates the current one.

    `scontrol requeue` re-runs the SAME job, and a job's --exclude is fixed when it is submitted, so adding
    a bad node to submit_arm.sh does nothing for a job already in flight: every requeue can land on that
    node again, forever. s5_B3_MVPO_s3 burned two days that way, landing back on babel-m5-32 on its fourth
    launch although the node had been excluded since D56. The `!!` requeue flag did name the node, and I
    read it as history rather than as a live hazard - so the tool now says which nodes a job is NOT
    protected against, and the only fixes are `scontrol update JobId=<id> ExcNodeList=...` or a resubmit.
    """
    cur = set()
    try:
        for line in open("src/train/submit_arm.sh"):
            m = re.search(r"--exclude=\$\{EXCLUDE:-([^}]*)\}", line)
            if m:
                cur = {x for x in m.group(1).split(",") if x}
                break
    except OSError:
        return
    if not cur:
        return
    out = []
    for name, st, node, el, jid in q.get(ALL, []):
        if not name.startswith("fx_s5_") or not jid:
            continue
        try:
            txt = subprocess.run(["scontrol", "show", "job", jid], capture_output=True, text=True,
                                 timeout=20).stdout
        except Exception:
            continue
        m = re.search(r"ExcNodeList=(\S+)", txt)
        if not m:
            continue
        # scontrol collapses ranges: babel-p5-[16,24] -> expand enough to compare membership
        got = m.group(1)
        missing = sorted(n for n in cur if not _covered(n, got))
        if missing:
            out.append(f"  {name[3:]:24} job {jid} is NOT excluded from {', '.join(missing)}")
    if out:
        print("\nstale node excludes (a job keeps the --exclude it was submitted with, across every requeue):")
        print("\n".join(out))
        print("  fix in place: scontrol update JobId=<id> ExcNodeList=<current list>   (or cancel and resubmit)")


def _covered(node, exc):
    """Is `node` (babel-m5-32) inside an scontrol-collapsed list (babel-m5-[16,32],babel-p5-24)?"""
    if node in exc:
        return True
    m = re.match(r"(.*?)-(\d+)$", node)
    if not m:
        return False
    stem, num = m.group(1), m.group(2)
    for grp in re.finditer(re.escape(stem) + r"-\[([^\]]*)\]", exc):
        for part in grp.group(1).split(","):
            if part == num:
                return True
            if "-" in part:
                a, b = part.split("-")[:2]
                if a.isdigit() and b.isdigit() and int(a) <= int(num) <= int(b):
                    return True
    return False


def deadline_lines(arms, q):
    """Whether each unfinished run can still reach step 50 before the cut, and - for one that has not even
    started - how long it can keep sitting in the queue and still make it.

    Without this the question is a judgement call made from memory, and the failure mode is discovering on
    the last day that a seed was never going to finish. §6a then drops it, which shrinks the Holm scope and
    flatters whatever survives, so the cost of noticing late is a weaker confirmation, not just a lost run.
    """
    from analysis.stage5_endpoint import CUT_ISO
    import datetime as _dt
    try:
        cut = _dt.datetime.strptime(CUT_ISO, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return
    now = _dt.datetime.now()
    hours_left = (cut - now).total_seconds() / 3600
    rates = [r for r in (rate_min_per_step(f"{a}_s{s}") for a in arms for s in SEEDS) if r]
    typical = sorted(rates)[len(rates) // 2] if rates else None
    rows = []
    for stem in arms:
        for s in SEEDS:
            run = f"{stem}_s{s}"
            n = len(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))
            if n >= TOTAL_STEPS or os.path.isdir(f"{W}/runs/{run}/final_hf"):
                continue
            rate = rate_min_per_step(run) or typical
            if not rate:
                continue
            need = (TOTAL_STEPS - n) * rate / 60
            st = q.get(f"fx_{run}", ("-",))[0]
            if st == "PENDING" or n == 0:
                rows.append(f"  {run:24} not started; needs ~{need:.0f} h at {rate:.0f} min/step -> "
                            f"must start by {(cut - _dt.timedelta(hours=need)).strftime('%m-%d %H:%M')} "
                            f"({hours_left - need:+.0f} h of slack)")
            else:
                rows.append(f"  {run:24} {n}/{TOTAL_STEPS} at {rate:.0f} min/step -> ~{need:.0f} h left, "
                            f"done {(now + _dt.timedelta(hours=need)).strftime('%m-%d %H:%M')}"
                            f"{'  *** WILL MISS THE CUT' if need > hours_left else ''}")
    if rows:
        print(f"\ncan they make the {CUT_ISO} cut ({hours_left:.0f} h away)?  rates are measured per run, "
              f"since the node sets them")
        print("\n".join(rows))


def main():
    arms, q = selected(), queue()
    if not arms:
        print(f"no frozen selection in {SEL_TXT}; run `python -m analysis.stage5` first")
        return
    print(f"Stage 5 wave 2 — selected arms: {', '.join(arms)}   (seeds {list(SEEDS)}, {TOTAL_STEPS} steps)\n")
    hdr = f"{'run':24} {'steps':>7}  {'actor':5} {'seen':4} {'probe':5} {'sealed':6}  queue"
    print(hdr)
    print("-" * len(hdr))
    done_all, have_any = True, 0
    for stem in arms:
        for s in SEEDS:
            run = f"{stem}_s{s}"
            n = len(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))
            final = os.path.isdir(f"{W}/runs/{run}/final_hf")
            tag = f"{run}_step{n if n else TOTAL_STEPS}"
            ev = lambda m: "yes" if os.path.exists(f"{W}/eval/{m}_{tag}.jsonl") else "-"
            st, node, el, jid = q.get(f"fx_{run}", ("-", "", "", ""))  # ALL is keyed out of band
            # D56: auto-requeue disguises a hard failure as queueing. A run stuck at 0/50 with restarts and
            # the same node in its requeue lines is crashing there, not waiting in line.
            # D58: read only the CURRENT job's log. Globbing every arm_fx_<run>_*.out replays failures from
            # jobs that were already cancelled and resubmitted, so every resubmission kept crying wolf -
            # and a stale alarm is what hides a real one.
            fails = ""
            log = f"{W}/logs/arm_fx_{run}_{jid}.out" if jid else None
            if log and os.path.exists(log):
                try:
                    txt = open(log, errors="ignore").read()
                    nodes = re.findall(r"auto-requeue after rc=\d+ on (\S+)", txt)
                    if nodes:
                        worst, k = collections.Counter(nodes).most_common(1)[0]
                        fails = f"  !! {len(nodes)} requeue(s) after failure, {k} on {worst}"
                except OSError:
                    pass
            short = n < TOTAL_STEPS
            done_all = done_all and final and not short
            have_any += int(final and not short)
            print(f"{run:24} {n:3}/{TOTAL_STEPS}  {'yes' if final else '-':5} {ev('seen'):4} {ev('probe'):5} "
                  f"{ev('sealed'):6}  {st}{' ' + node if node else ''}{' ' + el if el else ''}{fails}")
    # The sealed evals are submitted by the autopilot, so "no autopilot" means nothing is driving the
    # chain - and the symptom is indistinguishable from "the runs are still training". Both instances were
    # briefly gone on 2026-12-01 after a resubmit, which nothing here would have reported (D81).
    pilots = [(st, node, jid) for j, st, node, el, jid in q.get(ALL, []) if "autopilot" in j]
    run_n = sum(1 for st, _, _ in pilots if st == "RUNNING")
    if run_n:
        print(f"\nautopilot  : {run_n} running, {len(pilots) - run_n} queued  (submits the sealed evals)")
        # A count is not coverage. On 2026-12-02 I read "2 running", checked ONE of them, found it ends
        # before the last run finishes, and concluded there was a six-hour hole - the other one ran a day
        # longer. So print every instance's EndTime: the question is always "does one of them outlive the
        # last run", and a number alone cannot answer it.
        for st, _, jid in pilots:
            if st != "RUNNING" or not jid:
                continue
            try:
                out = subprocess.run(["scontrol", "show", "job", jid], capture_output=True,
                                     text=True, timeout=20).stdout
                end = re.search(r"EndTime=(\S+)", out)
                qos = re.search(r"QOS=(\S+)", out)
                print(f"             job {jid} runs until {end.group(1) if end else '?'}"
                      f"  ({qos.group(1) if qos else '?'})")
            except Exception:
                print(f"             job {jid}: could not read its EndTime - check it by hand")
    elif pilots:
        print(f"\nautopilot  : NONE RUNNING, {len(pilots)} queued  (nothing is submitting sealed evals until one starts)")
    else:
        print("\nautopilot  : ABSENT -> sbatch -p lilab --qos=lilab_qos src/train/autopilot.sbatch")
        print("             nothing will submit the sealed evals, and that looks exactly like 'still training'")
    deadline_lines(arms, q)
    stale_exclude_lines(q)
    man = json.load(open(MAN)) if os.path.exists(MAN) else None
    n_hashed = len(man.get("runs", {})) if man else 0
    n_missing = len(man.get("missing", [])) if man else 0
    print(f"\nmanifest   : {'absent' if not man else f'{n_hashed} hashed, {n_missing} still missing'}  ({MAN})")
    print(f"endpoint   : {'absent' if not os.path.exists(ENDPOINT) else 'written'}  ({ENDPOINT})")

    print("\nnext action:")
    if not done_all:
        waiting = [f"fx_{stem}_s{s}" for stem in arms for s in SEEDS
                   if len(glob.glob(f"{W}/runs/{stem}_s{s}/fx/traj/step_*.jsonl.gz")) < TOTAL_STEPS]
        running = [w for w in waiting if q.get(w, ("-",))[0] == "RUNNING"]
        pending = [w for w in waiting if q.get(w, ("-",))[0] == "PENDING"]
        absent = [w for w in waiting if w not in q]
        print(f"  wait: {len(waiting)} run(s) short of step {TOTAL_STEPS} "
              f"({len(running)} running, {len(pending)} queued, {len(absent)} not in the queue)")
        if absent:
            print(f"  ATTENTION: not queued and not finished — resubmit or exclude: {', '.join(absent)}")
        print("  PREREG_v2 §5.1 forbids any sealed eval until every selected arm x seed has reached step 50 or")
        from analysis.stage5_endpoint import CUT_ISO
        print(f"  been excluded; §6a excludes anything short of 50 at the {CUT_ISO} ET cut (PREREG_v3).")
    elif not man:
        print("  all selected runs are complete -> `python -m analysis.stage5_endpoint manifest`, COMMIT it,")
        print("  then `verify`, and only then `FLUXPO_UNSEAL=1 python -m analysis.stage5_endpoint unseal`")
    elif n_missing:
        print(f"  manifest has {n_missing} missing file(s) -> wait for those sealed evals, re-run `manifest`")
    elif not os.path.exists(ENDPOINT):
        print("  manifest is complete -> make sure it is COMMITTED, then `verify`, then")
        print("  `FLUXPO_UNSEAL=1 python -m analysis.stage5_endpoint unseal`")
    else:
        print("  endpoint written -> `python -m analysis.patterns_stage5`, refresh STAGE5_REPORT/FINAL_REPORT,")
        print("  `python -m analysis.site_data_stage5 && python -m analysis.site_build`, publish the artifact")
    if have_any and not done_all:
        print(f"  ({have_any} run(s) already at step {TOTAL_STEPS} with a merged actor)")


if __name__ == "__main__":
    main()
