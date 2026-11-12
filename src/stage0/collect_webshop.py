"""Stage 0/4 (exploratory): WebShop rollouts from a frozen base model with the Phi_env instrument.

Uses verl-agent's WebShop prompt templates, observation formatting and action projection.
Goals are drawn from the training range (session idx >= 1500; WebShop's test goals 0-499 and
dev 500-1499 are not touched).  Output jsonl: one trajectory per line with
observations (formatted), actions, valid, phi_env[T+1], task_score, success (score == 1).

Run in the `fluxpo-webshop` env:
  python -m stage0.collect_webshop --model Qwen/Qwen2.5-1.5B-Instruct --n-goals 128 --group 8 --out X.jsonl
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time

WS = os.environ.get("WEBSHOP_DIR", f"/data/user_data/{os.environ.get('USER')}/fluxpo_work/verl-agent/"
                    "agent_system/environments/env_package/webshop/webshop")
_ENVS = {}


def _init():
    sys.path.insert(0, WS)
    os.chdir(WS)


def _env(i):
    if i not in _ENVS:
        import gym
        from web_agent_site.envs import WebAgentTextEnv  # noqa: F401
        _ENVS[i] = gym.make("WebAgentTextEnv-v0", observation_mode="text", num_products=None)
    return _ENVS[i]


def _unwrap(e):
    return e.unwrapped if hasattr(e, "unwrapped") else e


def _pack(i, obs, reward, done, phi_override=None):
    from envs.webshop_phi import phi_env
    e = _ENVS[i]
    phi = phi_override if phi_override is not None else phi_env(_unwrap(e))
    return dict(obs=obs, avail=e.get_available_actions(), reward=float(reward), done=bool(done), phi=phi)


def _reset_many(pairs):
    out = []
    for i, sess in pairs:
        obs, _ = _env(i).reset(session=sess)
        out.append((i, _pack(i, obs, 0.0, False)))
    return out


def _step_many(pairs):
    out = []
    for i, a in pairs:
        obs, r, d, _ = _ENVS[i].step(a)
        out.append((i, _pack(i, obs, r, d, phi_override=float(r) if d else None)))
    return out


class Pool:
    def __init__(self, n_envs, n_procs):
        ctx = mp.get_context("spawn")
        self.P = max(1, min(n_envs, n_procs))
        self.procs = [ctx.Pool(1, initializer=_init) for _ in range(self.P)]

    def run(self, fn, pairs):
        buckets = [[] for _ in range(self.P)]
        for i, x in pairs:
            buckets[i % self.P].append((i, x))
        futs = [p.apply_async(fn, (b,)) for p, b in zip(self.procs, buckets) if b]
        res = {}
        for f in futs:
            res.update(dict(f.get()))
        return res


def fmt_obs(text, task):
    parts = text.split(" [SEP] ")
    try:
        idx = parts.index(task)
        return " [SEP] ".join(f"'{p}'" for p in parts[idx + 1:])
    except ValueError:
        return text


def fmt_avail(av):
    acts = (["search[<your query>]"] if av["has_search_bar"] else []) + [f"click[{c}]" for c in av["clickables"]]
    return "\n".join(f"'{a}'," for a in acts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n-goals", type=int, default=128)
    ap.add_argument("--group", type=int, default=8)
    ap.add_argument("--max-steps", type=int, default=15)
    ap.add_argument("--history", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--procs", type=int, default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from transformers import AutoTokenizer
    from vllm import LLM, SamplingParams
    sys.path.insert(0, f"{WS}/../../../../..")
    from agent_system.environments.prompts.webshop import WEBSHOP_TEMPLATE, WEBSHOP_TEMPLATE_NO_HIS
    from agent_system.environments.env_package.webshop.projection import webshop_projection
    from agent_system.memory import SimpleMemory

    rng = random.Random(a.seed)
    goals = rng.sample(range(1500, 6910), a.n_goals)
    N = a.n_goals * a.group
    tok = AutoTokenizer.from_pretrained(a.model)
    llm = LLM(a.model, gpu_memory_utilization=0.85, max_model_len=6144, enable_prefix_caching=True, seed=a.seed)
    sp = SamplingParams(temperature=1.0, max_tokens=512)
    pool = Pool(N, a.procs or max(1, len(os.sched_getaffinity(0)) - 2))
    t0 = time.time()
    first = pool.run(_reset_many, [(i, goals[i // a.group]) for i in range(N)])
    cur = [first[i] for i in range(N)]
    tasks = [c["obs"].split(" [SEP] ")[2] for c in cur]
    rec = [dict(group_id=f"ws{goals[i // a.group]}", traj_id=f"ws{goals[i // a.group]}#{i % a.group}",
                task=tasks[i], observations=[fmt_obs(cur[i]["obs"], tasks[i])], actions=[], valid=[],
                action_tokens=[], phi_env=[cur[i]["phi"]], task_score=0.0, success=False) for i in range(N)]
    mem = SimpleMemory(); mem.reset(N)
    done = [False] * N
    for step in range(a.max_steps):
        act = [i for i in range(N) if not done[i]]
        if not act:
            break
        if step:
            ctx, lens = mem.fetch(a.history, obs_key="text_obs", action_key="action")
        prompts = []
        for i in act:
            o = fmt_obs(cur[i]["obs"], tasks[i]); av = fmt_avail(cur[i]["avail"])
            body = (WEBSHOP_TEMPLATE_NO_HIS.format(task_description=tasks[i], current_observation=o, available_actions=av)
                    if step == 0 else
                    WEBSHOP_TEMPLATE.format(task_description=tasks[i], step_count=len(mem[i]), history_length=lens[i],
                                            action_history=ctx[i], current_step=len(mem[i]) + 1,
                                            current_observation=o, available_actions=av))
            prompts.append(tok.apply_chat_template([{"role": "user", "content": body}], tokenize=False,
                                                   add_generation_prompt=True))
        outs = llm.generate(prompts, sp, use_tqdm=False)
        texts = [o.outputs[0].text for o in outs]
        acts, valids = webshop_projection(list(texts))
        res = pool.run(_step_many, list(zip(act, acts)))
        allact = [""] * N
        for i, x in zip(act, acts):
            allact[i] = x
        mem.store({"text_obs": [fmt_obs(c["obs"], t) for c, t in zip(cur, tasks)], "action": allact})
        for j, i in enumerate(act):
            n = res[i]; r = rec[i]
            r["actions"].append(acts[j]); r["valid"].append(int(valids[j]))
            r["action_tokens"].append(max(1, len(outs[j].outputs[0].token_ids)))
            r["observations"].append(fmt_obs(n["obs"], tasks[i])); r["phi_env"].append(n["phi"])
            cur[i] = n
            if n["done"]:
                done[i] = True
                r["task_score"] = n["reward"]; r["success"] = n["reward"] >= 1.0
        print(f"step {step} active {len(act)} t={time.time() - t0:.0f}s", flush=True)
    with open(a.out, "w") as f:
        for r in rec:
            f.write(json.dumps(r) + "\n")
    meta = dict(model=a.model, n_goals=a.n_goals, group=a.group, success_rate=sum(r["success"] for r in rec) / N,
                mean_score=sum(r["task_score"] for r in rec) / N, wall_s=time.time() - t0, goal_range="1500-6909")
    json.dump(meta, open(a.out + ".meta.json", "w"), indent=1)
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
