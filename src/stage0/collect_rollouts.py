"""Stage 0: sample ALFWorld rollouts from a frozen base model and record h* per state.

Prompts, history memory and action projection are imported from verl-agent so
the rollouts are distributed like step-0 training rollouts.  Only games from
the ``rl_train`` part of the manifest are used (never valid_unseen).

Each output line (jsonl) is one trajectory:
  group_id, traj_id, game, task, observations[T+1], actions[T], raw_responses[T],
  valid[T], success, hstar[T+1], state_hash[T+1], action_tokens[T]

Usage (GPU job):
  python -m stage0.collect_rollouts --model Qwen/Qwen2.5-1.5B-Instruct --n-games 128 \
      --group 8 --out /data/user_data/$USER/fluxpo_work/stage0/rollouts_q15.jsonl
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import random
import time

from envs.alfworld_env import AlfworldTextEnv, game_manifest, gamefile

_ENVS = {}


def _worker_init():
    global _ENVS
    _ENVS = {}


def _reset_many(pairs):
    out = []
    for i, gf in pairs:
        if i not in _ENVS:
            _ENVS[i] = AlfworldTextEnv(compute_hstar=True)
        out.append((i, _ENVS[i].reset(gf)))
    return out


def _step_many(pairs):
    return [(i, _ENVS[i].step(c)) for i, c in pairs]


class EnvPool:
    """P worker processes; env i lives in process i % P (state stays in the process)."""

    def __init__(self, n_envs, n_procs):
        ctx = mp.get_context("spawn")
        self.P = max(1, min(n_envs, n_procs))
        self.procs = [ctx.Pool(1, initializer=_worker_init) for _ in range(self.P)]

    def _scatter(self, fn, pairs):
        buckets = [[] for _ in range(self.P)]
        for i, x in pairs:
            buckets[i % self.P].append((i, x))
        futs = [p.apply_async(fn, (b,)) for p, b in zip(self.procs, buckets) if b]
        out = {}
        for f in futs:
            out.update(dict(f.get()))
        return out

    def reset(self, gfs):
        return self._scatter(_reset_many, list(enumerate(gfs)))

    def step(self, idx_cmds):
        return self._scatter(_step_many, list(idx_cmds))

    def close(self):
        for p in self.procs:
            p.terminate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--n-games", type=int, default=128)
    ap.add_argument("--group", type=int, default=8)
    ap.add_argument("--max-steps", type=int, default=50)
    ap.add_argument("--history", type=int, default=2)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--tp", type=int, default=1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--env-procs", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", default="rl_train", choices=["rl_train", "dev", "valid_seen", "valid_unseen"])
    ap.add_argument("--all-games", action="store_true", help="every game of the split (evaluation)")
    ap.add_argument("--sealed", action="store_true", help="do not print success; write sha256 only")
    a = ap.parse_args()

    from vllm import LLM, SamplingParams
    from transformers import AutoTokenizer
    from agent_system.environments.prompts import ALFWORLD_TEMPLATE, ALFWORLD_TEMPLATE_NO_HIS
    from agent_system.environments.env_package.alfworld.projection import alfworld_projection
    from agent_system.memory import SimpleMemory

    man = game_manifest()
    rng = random.Random(a.seed)
    if a.split == "valid_unseen":
        import glob as _g
        from envs.alfworld_env import ALF
        pool = sorted(os.path.relpath(os.path.dirname(x), f"{ALF}/json_2.1.1/valid_unseen")
                      for x in _g.glob(f"{ALF}/json_2.1.1/valid_unseen/*/*/game.tw-pddl"))
    else:
        pool = man[a.split]
    games = sorted(pool) if a.all_games else rng.sample(pool, a.n_games)
    N = len(games) * a.group
    tok = AutoTokenizer.from_pretrained(a.model)
    llm = LLM(a.model, tensor_parallel_size=a.tp, gpu_memory_utilization=0.85, max_model_len=4096,
              enable_prefix_caching=True, seed=a.seed)
    # NOTE: no per-request seed -> the G rollouts of a game differ (old seed-1 incident).
    sp = SamplingParams(temperature=a.temperature, top_p=1.0, max_tokens=a.max_tokens)

    pool = EnvPool(N, a.env_procs or max(1, len(os.sched_getaffinity(0)) - 2))
    gfs = [gamefile(a.split, g) for g in games for _ in range(a.group)]
    t0 = time.time()
    res0 = pool.reset(gfs)
    first = [res0[i] for i in range(N)]
    mem = SimpleMemory(); mem.reset(N)
    task = [f["obs"][f["obs"].find("Your task is to: ") + 17:].strip() for f in first]
    rec = [dict(group_id=games[i // a.group], traj_id=f"{games[i // a.group]}#{i % a.group}",
                game=games[i // a.group], task=task[i], observations=[first[i]["obs"]], actions=[],
                raw_responses=[], valid=[], action_tokens=[], hstar=[first[i]["hstar"]],
                state_hash=[first[i]["state_hash"]], success=False) for i in range(N)]
    cur = first
    done = [False] * N
    for step in range(a.max_steps):
        active = [i for i in range(N) if not done[i]]
        if not active:
            break
        if step > 0:
            ctx, lens = mem.fetch(a.history, obs_key="text_obs", action_key="action")
        prompts = []
        for i in active:
            adm = "\n ".join(f"'{s}'" for s in cur[i]["admissible"])
            if step == 0:
                body = ALFWORLD_TEMPLATE_NO_HIS.format(current_observation=cur[i]["obs"], admissible_actions=adm)
            else:
                body = ALFWORLD_TEMPLATE.format(task_description=task[i], step_count=len(mem[i]),
                                                history_length=lens[i], action_history=ctx[i],
                                                current_step=len(mem[i]) + 1, current_observation=cur[i]["obs"],
                                                admissible_actions=adm)
            prompts.append(tok.apply_chat_template([{"role": "user", "content": body}], tokenize=False,
                                                   add_generation_prompt=True))
        outs = llm.generate(prompts, sp, use_tqdm=False)
        texts = [o.outputs[0].text for o in outs]
        ntok = [len(o.outputs[0].token_ids) for o in outs]
        acts, valids = alfworld_projection(list(texts), [cur[i]["admissible"] for i in active])
        stepped = pool.step(list(zip(active, acts)))
        all_actions = [None] * N
        for i, act in zip(active, acts):
            all_actions[i] = act
        mem.store({"text_obs": [cur[i]["obs"] for i in range(N)],
                   "action": [all_actions[i] if all_actions[i] is not None else "" for i in range(N)]})
        for j, i in enumerate(active):
            nxt = stepped[i]
            r = rec[i]
            r["actions"].append(acts[j]); r["raw_responses"].append(texts[j]); r["valid"].append(int(valids[j]))
            r["action_tokens"].append(max(1, ntok[j])); r["observations"].append(nxt["obs"])
            r["hstar"].append(nxt["hstar"]); r["state_hash"].append(nxt["state_hash"])
            cur[i] = nxt
            if nxt["won"]:
                r["success"] = True
            if nxt["done"]:
                done[i] = True
        print(f"step {step} active {len(active)} "
              + ("" if a.sealed else f"success {sum(r['success'] for r in rec)} ")
              + f"t={time.time() - t0:.0f}s", flush=True)
    pool.close()
    # rollout diversity assertion: the G rollouts of a game must not all be identical
    for g in games:
        seqs = {tuple(r["actions"]) for r in rec if r["group_id"] == g}
        if a.group > 1 and len(seqs) == 1 and a.temperature > 0:
            print(f"WARNING identical rollouts for {g}")
    n_ident = sum(1 for g in games if len({tuple(r['actions']) for r in rec if r['group_id'] == g}) == 1)
    assert n_ident < 0.5 * len(games), f"rollout diversity assertion failed: {n_ident}/{len(games)} groups identical"
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        for r in rec:
            f.write(json.dumps(r) + "\n")
    meta = dict(model=a.model, n_games=len(games), group=a.group, temperature=a.temperature,
                wall_s=time.time() - t0, identical_groups=n_ident, split=a.split)
    if a.sealed:
        import hashlib
        meta["sha256"] = hashlib.sha256(open(a.out, "rb").read()).hexdigest()
        meta["sealed"] = True
    else:
        meta["success_rate"] = sum(r["success"] for r in rec) / N
    json.dump(meta, open(a.out + ".meta.json", "w"), indent=1)
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
