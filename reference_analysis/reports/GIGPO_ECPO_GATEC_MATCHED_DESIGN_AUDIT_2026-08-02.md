# GiGPO / ECPO Gate-C matched-design audit

Date: 2026-08-02 UTC  
Status: **draft preprotocol; not frozen, not launch-authorized, and conditional
on a sealed Gate-B3 pass.**

## Outcome

The minimum scientifically interpretable Gate-C is a three-arm design:

1. released GiGPO observational parent;
2. released GiGPO + the already registered planner-free SG-v3 fallback;
3. standalone **paper-formula ECPO independent reproduction**.

`ECPO+SG` remains excluded. It may enter only if an exact released ECPO parent
is pinned before Gate-C freeze; it cannot be added after any Gate-C result.

The draft machine contract is
`reports/GIGPO_ECPO_GATEC_PREPROTOCOL_2026-08-02.json`. Its
`launch_authorized` field remains false. The independent ECPO runtime now
passes CPU and real released-VERL `DataProto` validation, but full Ray/GPU and
freeze-integrity work remain explicit blockers.

## Primary-source pins

The ECPO paper specifies the ALFWorld common configuration: success/failure
reward `10/0`, invalid penalty `-0.1`, 16 prompt groups × 8 rollouts, 50 turns,
actor LR `1e-6`, KL-loss coefficient `.01`, rollout/validation temperatures
`1.0/.4`, 150 iterations, and three seeds. It also fixes step weight
`omega=1`, `gamma=.95`, `kappa=2`, VarGate `tau=2`, `d_min=7`, and
`rho_min=.5` ([arXiv:2606.05885v1](https://arxiv.org/html/2606.05885)).

The paper does not provide author code or a hashable canonicalizer. Therefore
the required comparator must remain explicitly independent: exact raw
ALFWorld observations are anchor keys; collector-valid environment-projected
commands are canonical only when they match the advertised admissible set;
and invalid or unadvertised actions share one sentinel. These are reproducible
local choices, not a claim of code identity.

The trajectory term must call the pinned released VERL GRPO operator, including
its sample-standard-deviation convention and `epsilon=1e-6`; the independent
audit's population z-score was a disclosed support proxy, not a formal runtime
specification. ECPO's action normalizer remains the action-unweighted
population RMS in paper Eq. 12, with the separately pinned `1e-8` numerical
epsilon.

## Matched execution grid

Every arm starts from the same pinned local Qwen2.5-1.5B snapshot and uses
training seeds `0/1/2`, the same seed-indexed prompt preparation, 16×8 rollout
geometry, 150 updates, and checkpoints `50/100/150`. Reward plumbing is
identical, including the current `-0.1` invalid penalty and no KL-in-reward.
The agent collector emits one environment action per row, so the separate
generic VERL in-response tool-loop flag remains false in every arm and credit
uses the action row's response mask.

The structure-validator audit corrected one prospective mismatch: the Hydra
contract now pins the exact local snapshot path used by the runners, not merely
the Hub model name. A separate seven-file byte manifest now closes the weaker
path-only identity assumption: both training and evaluation runners verify all
3,098,955,668 resolved snapshot bytes before model load.

Evaluation is a fixed crossed grid:

```text
3 arms × 3 training seeds × 3 checkpoints × 3 inference seeds
= 81 evaluations, each on the same 134 OOD games
```

Inference seeds remain `1701/2903/4307`; the registered decision uses only
checkpoint 150. Early and best checkpoints are descriptive and cannot select
the endpoint.

Hardware and queue time are balanced prospectively. The nine training jobs use
a three-wave Latin square over three worker roles: every wave contains all
three arms and seeds once, while every worker role sees every arm and seed once
across waves. Actual worker IDs remain unset until a future idle allowed-pool
freeze. A guarded sequential wave controller now enforces that schedule: the
future freeze must bind three distinct non-reserved workers to roles and pin a
semantic JSON idle/CUDA/model probe for each worker. Every cell is probed again
at launch and the live hostname must equal that role's freeze-time hostname;
wave 1 or 2 can advance only after all prior cells have outcome-blind
structural seals, and worker substitution is forbidden after the first launch.
The monitor emits each cell seal immediately when its registered files and
clean runner exit exist, so sequential waves do not deadlock waiting for the
global nine-cell seal. Each wave now publishes an immutable intent before its
first cell and a semantic receipt after each cell is healthy. An interrupted
controller can resume result-blind: valid receipts are never relaunched, while
an unreceipted existing cell is accepted only with one exact log identity and
either the exact live trainer process or a clean runner exit. Ambiguous,
nonzero, or structurally incomplete terminal states refuse instead of silently
waiting or spawning a duplicate. The controller remains inert because neither the future
training freeze nor formal authorization exists. Evaluation interleaves all three arms inside each
checkpoint/inference block. A separate nine-block schedule rotates checkpoint,
inference seed, and arm position jointly: within each training-seed queue every
arm occupies first/middle/last exactly three times, and at every temporal block
the three parallel queues collectively contain every checkpoint, inference
seed, and arm position once. This removes the remaining common temporal order
without changing the exact 81-cell grid. Its canonical block contract SHA-256
is `618b048fe778ac2ead7cd2129fd70fe99a2895f776e73f22e0829d51e6785f13`.

## Hierarchical decision

The first level tests the mechanism actually proposed:
`GiGPO+SG - GiGPO`. The paired crossed stability interval must be strictly
above zero; a positive point estimate whose interval crosses zero is reported
as directional viability, not finite-grid mechanism support. Level one also
requires safe-rate noninferiority `-.005` and forbids an increase in rewarded
unsafe episodes at the registered checkpoint-150 endpoint.

Because only three training seeds are available, the aggregate crossed
bootstrap is not allowed to hide a sign reversal in one training replicate.
Level one therefore also requires a positive SG-parent checkpoint-150 point
estimate in every training seed and no rewarded-unsafe increase in any
training seed. Every contrast always reports per-training-seed,
per-inference-seed, leave-one-training-seed-out, and
leave-one-inference-seed-out point estimates; their arithmetic must reproduce
the aggregate point. These are preregistered replication/sensitivity guards,
not extra post-result endpoint choices.

This evidence is explicitly finite-grid. Three training seeds have only 27
ordered bootstrap resamples and 10 unique seed-count compositions. Even all
three seed points positive has exact null sign-test p=.125 one-sided. Therefore
the 10,000 crossed draws are a stability summary for the exact registered
model/benchmark/seed/inference/game grid, not training-seed population
coverage. A population claim requires a new seed count and inference protocol
frozen before those runs; no seeds may be added after seeing Gate-C outcomes.
Every primary contrast therefore reports the exact training-seed sign test in
addition to the crossed interval; it is descriptive and cannot authorize a
population claim under the three-seed protocol.
The result-agnostic derivation is in
`reports/GIGPO_ECPO_GATEC_THREE_SEED_INFERENCE_BOUNDARY_2026-08-02.md`.

The second level asks whether the composition is also noninferior to the
mandatory ECPO comparator under success margin `-1/134` and safety margin
`-.005`. Failure
at level two cannot erase a valid level-one mechanism result, but it forbids a
competitive claim. All three pairwise contrasts are reported regardless.
Neither level authorizes a population or SOTA claim.

## Runtime progress and remaining blockers

The standalone adapter in `harness/agentic_ecpo_candidate.py` now reproduces
Eq. 10–19 and Appendix A.2 as an explicitly independent implementation. It
preserves the released GRPO tensor, discounts raw task reward plus invalid
penalties for the ECPO process return, cancels distributed padding copies,
and gives one vote per unique action occurrence without SG's trajectory-length
division. A 2,048-anchor randomized differential has zero error against the
separate disclosed audit; a real released-VERL `DataProto` smoke passes GRPO,
future-invalid, selective-padding, and independent evidence reconstruction.
Details are in `reports/ECPO_RUNTIME_CANDIDATE_AUDIT_2026-08-02.md`.

The separate guarded outcome-blind structure prototype also passes the real
`DataProto` batch without reading reward, return, `B/W`, rho, GRPO, process, or
combined values. The result-agnostic execution chain is now also executable as
a guarded draft: nine training arm/seed structure seals feed a postseal
mechanism certificate; only a passing certificate can create the separate
evaluation authorization; three seed queues then produce 81 nested evaluation
markers for the fail-closed analyzer. The certificate compares seed-indexed
training-prompt hashes and normalized full Hydra configs, so an unregistered
cross-arm config difference cannot masquerade as an operator effect.

The matched-training launcher now has an executable three-wave contract rather
than only a schedule document: frozen role/worker/cell validation, a read-only
eight-GPU/model probe, one-cell remote launch, prior-wave seal verification,
and incremental cell sealing are all hash-mandatory inputs to the future
training freeze. The raw probe file is not accepted merely because it is
hashed; its pass status, assigned identity, device count, memory ceiling,
model verification, tensor smoke, timestamp, host, and probe-script hash must
also validate. The implementation audit is
`reports/GIGPO_ECPO_GATEC_SEQUENTIAL_WAVE_LAUNCH_AUDIT_2026-08-02.md`.

The prerequisite full-stack smoke is now separately frozen before Gate-B3
outcomes. It runs the parent, composition, and independent ECPO arms for two
updates on the same training seed and deterministic first-idle worker, and it
must exercise the registered mechanism branch in the two candidate arms. The
smoke runner was corrected from `test_freq=1` to `test_freq=-1` before this
freeze; validation before training is also false, and the validator rejects
any validation JSONL. Thus the smoke tests execution and serialized credit
geometry without creating an online performance look. Its 19 implementation
hashes validate now, but actual execution remains vetoed until the sealed
Gate-B3 decision is `AUTHORIZE_GIGPO_GATEC_PROTOCOL`. The future formal
training freeze must hash both that Gate-B3 seal and the three-arm smoke-
complete seal. See
`reports/GIGPO_ECPO_GATEC_MECHANISM_SMOKE_FREEZE_AUDIT_2026-08-02.md`.

The remaining freeze/authorization boundary is now executable but not run.
The training-freeze orchestrator requires those two upstream seals plus a new
ECPO provenance recheck performed after Gate-B3 and no more than six hours old.
The accepted schema-2 decision must bind six raw primary-source responses
(arXiv abstract HTML, the official rendered paper HTML, arXiv Atom metadata,
and three fixed GitHub repository searches) by path, URL, byte length, content
type, and SHA-256. The validator
reconstructs version, direct paper-field code links, result counts, and
incomplete-search flags from those bytes; a possible code signal produces a
separate review-required terminal rather than an accepted prerequisite.
It deterministically takes the first three distinct non-reserved candidates
that pass semantic remote probes, binds them to the Latin roles, and builds an
atomic manifest with `launch_authorized=false`. A separate authorizer
revalidates every nested hash and creates a formal seal without launching a
wave. Provenance freshness is evaluated at the immutable freeze timestamp, so
the sealed protocol does not expire between sequential waves; worker probes
must be no more than 30 minutes older than that timestamp. A separate seal
validator reconstructs the authorization audit, status, timestamp ordering,
and exact seven-file hash target set—including the deterministic evaluation
freeze—before the wave launcher, remote cell
launcher, or monitor can proceed. Freeze, authorization, and wave transitions
are serialized with nonblocking locks, and authorization publication is
transactional. Wave 0 still requires a distinct later invocation, now performed
by the guarded formal watcher; successors remain gated by prior cell seals.
Thus worker selection, protocol authorization, and job launch are three
separate state transitions.

The three wave seals and the global nine-cell training seal are now validate-
then-rename transactions. Wave validation reconstructs all three cell receipts,
frozen identities, time ordering, previous-wave cell seals, controller log, and
exact hashes before publication. Global training completion is also
semantically checked while temporary, includes its own boundary validator in
the hash closure, and is revalidated rather than merely trusted when a monitor
restarts.

The explicit invocations now have a result-blind continuity wrapper without
collapsing those states. One local watcher waits for the sealed Gate-B3 files
and invokes only the already smoke-frozen controller. A second waits for both
smoke completion and the separately produced fresh, primary-evidence-bound ECPO
provenance artifact;
it never manufactures that external evidence. It then calls the paired freeze,
formal authorizer, wave launchers, mechanism authorizer/sealer, evaluation
launcher, and final validators in their registered order. Every transition
still publishes and revalidates its own marker before the next call. Registered
smoke veto/failure and negative mechanism integrity are stable terminal exits;
partial or ambiguous state fails closed. The formal watcher is included in the
future training-freeze mandatory hash set. Because it may wait before that
freeze for a long time, it performs a lock-preserving self-exec immediately
after validating the paired freezes, then validates them again. Thus the
post-freeze watcher process is loaded from the exact on-disk bytes whose hash
the freeze registered.

Training freeze creation now also produces the result-agnostic evaluation
freeze in the same locked transition. The evaluation artifact is an exact
field-checked projection of the training freeze, inherits its entire runtime
and downstream hash map, derives evaluation workers from the frozen roles, and
does not authorize evaluation. A partial publish can resume only that
deterministic projection. The later mechanism-gated evaluation authorization
has its own semantic validator: it reconstructs registered mechanism integrity,
requires exact mechanism and authorization marker schemas/hash target sets,
checks UTC ordering, and runs at every evaluator, queue, monitor, and final
analyzer boundary before metric access.

Evaluation launch now has an explicit execution boundary rather than relying
on three manually supplied numeric worker IDs. A result-blind controller
derives the seed-to-role assignment, worker ID, and freeze-time hostname from
the paired freezes, publishes one immutable three-queue intent before any
queue, and remotely launches only those exact assignments. Each remote launcher
checks the live hostname, repeats the idle/CUDA/model probe, starts or
structurally recovers the uniquely identified seed queue, and publishes a
semantic receipt only after that queue remains live. The controller publishes
a global three-queue launch seal only after all receipts validate; the global
evaluation monitor refuses without this seal. Seed and global completion seals
now hash and semantically revalidate their corresponding launch state, so an
authorized but manually misassigned queue cannot silently enter the final
analysis chain. If a queue dies after its immutable receipt, the monitor asks
the controller to recheck that exact frozen host. A whole-seed preflight first
requires every registered block to be either absent or semantically sealed;
any unsealed directory is a terminal refusal. Only then may the same queue
resume, preserving rather than replacing its original receipt. Recovery uses
only intent, receipt, process, log-identity, and completion-seal structure; it
never indexes outcomes, rewards, or success. Once the semantic global 81-block
seal is published, the monitor invokes the already registered transactional
analysis wrapper. The monitor never indexes a metric; the wrapper independently
revalidates the seal before metric access and can reconstruct or resume its
fixed-path publication exactly after interruption.

Post-training mechanism inspection now has the same separation. A dedicated
authorizer validates the exact 3-wave/9-cell global training hash target set
and publishes only a result-agnostic marker with `analysis_performed=false`;
it never imports or invokes the mechanism summarizer. The mechanism sealer
must semantically revalidate this marker, its UTC ordering, and its exact
12-target hash set before reading registered mechanism evidence. Mere file
existence no longer crosses the post-training inspection boundary.

The mechanism sealer is also resumable. Result, mechanism seal, and evaluation
authorization are separate atomic states under one lock. If interrupted after
the result, recovery must rerun the frozen summarizer and reproduce the exact
bytes before sealing it; if interrupted after the mechanism seal, its semantic
boundary is revalidated before publishing evaluation authorization. A valid
negative mechanism certificate remains a stable terminal rejection and can
never create evaluation authority.

Evaluation execution is now resumable at the registered block boundary. Every
134-game block gets an exact semantic completion seal that checks identity,
source checkpoint ranks, fixed game-manifest membership, timestamps, and the
authorization/hash chain without indexing rewards or success. A restarted
27-block seed queue skips only those valid seals, refuses an ambiguous unsealed
directory, and atomically validates its seed seal. The global monitor likewise
resumes, semantically validates all 3 seed/81 block seals, and validates a
temporary global seal before publication. The final analyzer re-runs this
outcome-blind completion validator before metric access.

Final publication is fixed and transactional as well. The analyzer now refuses
to overwrite any requested output. A locked wrapper writes the preregistered
JSON and Markdown paths, validates their semantic agreement and exact
eight-target completion marker, and publishes the marker only after both files
validate. Interruption recovery reruns the frozen deterministic analyzer and
requires byte-exact reconstruction of any existing partial output. A completed
analysis is thereafter accepted only through its semantic seal.

Before any formal-training freeze the design still needs:

1. execution and a passing seal for the frozen three-arm Ray/GPU mechanism
   smoke after Gate-B3 authorization;
2. review and hash freeze of the outcome-blind ECPO structure prototype;
3. review/hash freeze of the guarded matched runner, nine-arm training monitor,
   postseal mechanism certificate, evaluator, three seed queues, global
   monitor, analyzer, worker assignment, and postseal evidence hashes;
4. a fresh author-code provenance check at freeze; and
5. the sealed Gate-B3 authorization that conditionally permits Gate-C.

CPU readiness is not launch authorization and does not justify deleting the
mandatory comparator or calling the independent implementation official.
