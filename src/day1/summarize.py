"""Build results/babel/day1/summary.json from Slurm accounting and run logs.

T1 queue wait: Submit->Start for probe jobs (and for real run jobs, every launch).
T2 interruption: launches.log restarts, checkpoint load lines, step continuity.
T3 cost: per-step timing breakdown and peak memory parsed from veRL console lines.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

W = f"/data/user_data/{os.environ['USER']}/fluxpo_work"


def sacct(jobs):
    out = subprocess.check_output(
        ["sacct", "-j", ",".join(jobs), "-X", "-n", "-P", "-o",
         "JobID,JobName,State,Submit,Start,End,NodeList,AllocTRES"], text=True)
    rows = []
    for line in out.strip().splitlines():
        jid, name, state, sub, start, end, node, tres = line.split("|")
        def p(x):
            try:
                return dt.datetime.fromisoformat(x)
            except ValueError:
                return None
        s, b = p(sub), p(start)
        rows.append(dict(job=jid, name=name, state=state, submit=sub, start=start, end=end, node=node,
                         tres=tres, wait_min=round((b - s).total_seconds() / 60, 1) if s and b else None))
    return rows


STEP_KEYS = ["timing_s/step", "timing_s/gen", "timing_s/old_log_prob", "timing_s/ref",
             "timing_s/update_actor", "timing_s/adv", "perf/max_memory_allocated_gb",
             "perf/max_memory_reserved_gb", "response_length/mean", "episode/success_rate",
             "actor/pg_loss", "actor/kl_loss", "actor/grad_norm"]


def parse_steps(log):
    steps = []
    for line in open(log, errors="replace"):
        m = re.search(r"step:(\d+) - (.*)", line)
        if not m:
            continue
        d = {"step": int(m.group(1))}
        for k in STEP_KEYS:
            mm = re.search(re.escape(k) + r":([-0-9.e]+)", m.group(2))
            if mm:
                d[k] = float(mm.group(1))
        steps.append(d)
    return steps


def run_info(run_id):
    R = f"{W}/runs/{run_id}"
    logs = sorted(glob.glob(f"{W}/logs/arm_fx_{run_id}_*.out"))
    steps = [s for lg in logs for s in parse_steps(lg)]
    fx = [json.loads(l) for l in open(f"{R}/fx/fx_steps.jsonl")] if os.path.exists(f"{R}/fx/fx_steps.jsonl") else []
    launches = open(f"{R}/launches.log").read().splitlines() if os.path.exists(f"{R}/launches.log") else []
    text = "".join(open(lg, errors="replace").read() for lg in logs)
    return dict(run_id=run_id, steps=steps, fx=[{k: f.get(k) for k in ("step", "success", "env_step_s", "env_reset_s", "turns")} for f in fx],
                launches=[l for l in launches if l.startswith("[launch]") or "MiB" in l],
                resumed=re.findall(r"\[fx\] resumed at global_step=(\d+)", text),
                ckpt_gb=_du(f"{R}/ckpt"))


def _du(p):
    try:
        return round(int(subprocess.check_output(["du", "-sb", p], text=True).split()[0]) / 1e9, 1)
    except Exception:
        return None


def main():
    probes = [l.split()[1] for l in open(f"{W}/day1/t1_submitted.txt") if len(l.split()) >= 2 and l.split()[1].isdigit()]
    extra_jobs = sys.argv[2:]   # run job ids
    out = {"generated": dt.datetime.now().isoformat(timespec="seconds"),
           "T1_probes": sacct(probes), "T1_run_jobs": sacct(extra_jobs) if extra_jobs else [],
           "runs": {}}
    for rid in sys.argv[1].split(","):
        out["runs"][rid] = run_info(rid)
    os.makedirs("results/babel/day1", exist_ok=True)
    json.dump(out, open("results/babel/day1/summary.json", "w"), indent=1)
    print(json.dumps(out, indent=1)[:3000])


if __name__ == "__main__":
    main()
