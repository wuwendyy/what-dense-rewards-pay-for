# Gate-C sequential wave-launch audit

Date: 2026-08-02 UTC  
Status: **guarded draft validated; not frozen and not launch-authorized**

## Outcome

The registered three-wave Latin square now has an executable, fail-closed
launch path. No Gate-C job was launched. The future training freeze and formal
authorization are absent, so every non-dry execution refuses before creating a
run, controller log, or wave marker.

The enforced chain is:

```text
future immutable worker freeze + authorization
  -> validate 3 distinct non-reserved role assignments and 9 exact cells
  -> validate one hashed semantic idle/CUDA/model probe per assigned worker
  -> reconstruct and semantically validate the exact formal authorization
  -> publish an immutable three-cell wave intent
  -> preprobe all 3 workers in the wave
  -> re-probe each worker and match its freeze-time hostname remotely
  -> launch exactly the registered arm/seed on that role's worker
  -> publish one semantic launch receipt per healthy or exactly recovered cell
  -> publish the wave launch seal only after all 3 receipts validate
  -> emit each outcome-blind structural completion seal immediately
  -> allow the next wave only after every prior seal and nested hash validates
```

`harness/validate_gatec_frozen_worker_schedule.py` rejects cell drift,
duplicate or reserved workers, worker-pool drift, missing mandatory hashes,
probe hash tampering, and a semantically failed probe even if its new bytes are
hashed. A valid probe binds role, numeric worker, host, UTC timestamp, absence
of relevant processes, exactly eight NVIDIA and Torch CUDA devices, at most
1000 MiB used per GPU, exact model-snapshot validation, an all-device tensor
smoke, and the probe-script hash.

Probe timestamps must be within 30 minutes of the immutable training-freeze
`created_utc`. The post-Gate-B3 ECPO provenance recheck is likewise judged at
that freeze event, so a valid frozen protocol does not spuriously expire while
later sequential waves train. That recheck is schema 2: six fixed raw
primary-source responses are hashed and semantically reparsed, and any
version/code/search-completeness ambiguity emits a stable review terminal
instead of authorizing a freeze. Every formal cell launch then requires the live
remote hostname to equal the hostname recorded by that role's frozen probe.

The authorization seal now has a canonical semantic validator. It reconstructs
the authorization audit exactly, requires an explicit result-agnostic pass with
`launch_performed=false`, validates the status and UTC ordering, and requires
exactly seven hash targets: the training freeze, its deterministic evaluation
freeze, authorization audit, authorizer, freeze validator, sealer, and seal
validator. Freeze creation, authorization
sealing, and each wave launch also use distinct nonblocking locks. The
authorization sealer writes temporary artifacts and exposes the marker only
after the nested validator passes.

Wave launch is now resumable without result access. Before the first cell, the
controller atomically publishes an intent that binds the exact ordered cells,
hostnames, authorization, schedule, launchers, monitor, and state validator.
Each remote cell publishes a receipt only after the exact trainer remains live.
If the controller is interrupted, a new invocation validates the intent and
existing receipts, skips every valid receipt, and asks the remote cell launcher
to recover only an unreceipted cell whose unique log identity and exact trainer
process are live or whose runner has a clean `rc=0` exit. Any ambiguous,
nonzero, or structurally incomplete terminal state refuses. Neither recovery
nor receipt validation reads rewards, successes, returns, or validation values.

Wave completion publication is now a validate-then-rename transaction. The
canonical launch-state validator reconstructs the exact frozen cells, three
semantic receipts, receipt/time ordering, controller log, previous-wave cell
seals, and exact hash target set while the candidate marker is temporary; only
a passing candidate is atomically renamed to the registered wave path. The
global nine-cell training seal follows the same pattern and binds the training-
boundary validator that validates it. A restarted monitor exits on an existing
global seal only after semantic reconstruction; a partial final file is an
explicit refusal rather than a silently accepted completion.

`harness/monitor_gigpo_ecpo_gatec_training_candidate.sh` is resumable at the
cell-seal level. It validates an existing seal and its entire nested hash set or
creates a new seal only after the arm-specific structure validator and exact
clean-runner sentinel pass. It never reads reward, success, return, advantage,
or validation values. The global training marker is written only after all nine
cell seals validate.

## Validation

- all three read-only dry waves reproduce the registered 3x3 Latin cells;
- shell syntax and Python compilation pass;
- valid synthetic future freeze resolves exactly nine cells;
- assignment, policy, cell, hash, and semantic-probe mutations fail closed;
- stale probes, hostname drift, authorization-status drift, missing/extra seal
  hashes, and a missing freeze timestamp fail closed;
- a valid provenance recheck remains valid when wall-clock validation advances;
- exact wave intents and all three cell receipts validate; identity or hash-set
  tampering refuses, and a valid receipt is never relaunched;
- non-dry launch refuses while the future freeze is absent;
- focused freeze/launch/evaluation/mechanism tests and full discovery pass.

The future freeze must hash the launcher, monitor, both schedule validators,
probe, algorithms, evidence/structure validators, model validator and exact
model pin, schedule draft, and mechanism summarizer. The freeze itself has
`launch_authorized=false`; a separate formal authorization must hash that
freeze before any wave can run.

The same locked transition now builds the evaluation freeze as an exact,
non-authorizing projection of the training freeze: it inherits the complete
runtime/downstream hash map, fixed 81-block grid, registered schedule contract,
and evaluation workers derived from the frozen training roles. Extra fields,
hash drift, worker substitution, or a projection created more than ten minutes
after the training freeze fail closed. A hard interruption after publishing the
training freeze can resume only this deterministic projection; it cannot probe
new workers, change assignments, inspect results, or authorize launch.

That separation is now implemented. The freeze builder hashes the sealed
Gate-B3 completion, all-three-smoke completion, and a post-Gate-B3 ECPO author-
code recheck no older than six hours. It creates no authorization. The formal
authorizer then revalidates the exact nine cells, three semantic probes, fresh
provenance at the immutable freeze time, and every nested hash; its shell sealer
creates a transactionally validated authorization but does not invoke the wave
launcher. Missing prerequisites refuse without artifacts in focused tests.

## Evaluation queue launch continuation

The same frozen roles now govern evaluation execution. A separate controller
publishes a three-queue intent mapping training seeds `0/1/2` to roles
`A/B/C`, their frozen worker IDs, and the hostnames from the training-freeze
probes. Remote seed launchers revalidate evaluation authorization, require the
live hostname match, repeat the frozen idle/CUDA/model probe, and publish one
semantic receipt after the exact queue process is live. A controller restart
preserves valid receipts, recognizes an exact live queue, or restarts the
queue's result-blind block-seal recovery path on the same worker; it never
chooses another worker. Before any restart, one cached semantic preflight
checks all 27 registered blocks and accepts only a valid seal or total absence;
an unsealed directory refuses before new evaluation work begins.

Only after all three receipts validate does the controller publish
`GIGPO_ECPO_GATEC_EVAL_QUEUES_LAUNCHED`. The evaluation monitor now requires
that semantic global launch seal. Each 27-block seed completion seal binds its
intent and seed receipt, while the global 81-block completion seal binds the
global queue-launch marker. Thus authorization, launch, completion, and metric
access remain four distinct, reconstructable transitions. While seed seals are
missing, the result-blind monitor periodically re-enters the controller to
verify queue liveness. A dead queue resumes only after the preflight passes;
ambiguous partial state stops the monitor instead of causing an endless retry.
After the semantic 81-block completion seal exists, that same monitor invokes
the separately registered transactional final-analysis wrapper. It does not
inspect metrics itself, and a rerun revalidates or exactly reconstructs the
fixed result, Markdown, and final completion marker.
