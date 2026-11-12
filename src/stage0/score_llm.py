"""Add E7 frozen-LLM progress scores (extras llm_phi) to a rollout jsonl.

Usage: python -m stage0.score_llm --model Qwen/Qwen2.5-3B-Instruct --inp A.jsonl --out A_llm.jsonl
"""
import argparse
import json

from estimators.learned import score_trajectories_vllm
from fluxpo.types import Trajectory


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--inp", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from vllm import LLM
    rows = [json.loads(l) for l in open(a.inp)]
    trajs = [Trajectory(r["group_id"], r["traj_id"], r["task"], r["observations"], r["actions"], r["success"])
             for r in rows]
    llm = LLM(a.model, gpu_memory_utilization=0.85, max_model_len=2048, enable_prefix_caching=True)
    score_trajectories_vllm(trajs, llm)
    with open(a.out, "w") as f:
        for r, t in zip(rows, trajs):
            r["llm_phi"] = t.extras["llm_phi"]
            r["llm_model"] = a.model
            f.write(json.dumps(r) + "\n")
    print("done", len(rows))


if __name__ == "__main__":
    main()
