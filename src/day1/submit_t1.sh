#!/usr/bin/env bash
# Submit T1 queue-wait probes (one job per resource shape; no arrays). Prints job ids.
set -u
D=$(dirname "$0")
sub() { local tag=$1; shift; jid=$(sbatch --parsable -J "fx_t1_$tag" "$@" "$D/t1_probe.sbatch"); echo "$tag $jid $(date -Is)"; }
sub 1xL40S        -p preempt --qos=preempt_qos --gres=gpu:L40S:1
sub 4xL40S        -p preempt --qos=preempt_qos --gres=gpu:L40S:4
sub 4xA6000       -p preempt --qos=preempt_qos --gres=gpu:A6000:4
sub 4xRTXPRO6000  -p preempt --qos=preempt_qos --gres=gpu:RTX_PRO_6000:4
sub 2xRTXPRO6000  -p preempt --qos=preempt_qos --gres=gpu:RTX_PRO_6000:2
sub 4xA100_80     -p preempt --qos=preempt_qos --gres=gpu:A100_80GB:4
sub 8xA100_80     -p preempt --qos=preempt_qos --gres=gpu:A100_80GB:8
sub 8xH100        -p preempt --qos=preempt_qos --gres=gpu:H100:8
sub 4xL40S_general -p general --gres=gpu:L40S:4
