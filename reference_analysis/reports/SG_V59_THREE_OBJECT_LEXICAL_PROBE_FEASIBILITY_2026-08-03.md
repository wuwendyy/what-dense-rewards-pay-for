# SG-v59 three-object lexical-probe feasibility

Decision: `EIGHTEEN_THREE_OBJECT_LEXICAL_PAIRS_ARE_STATICALLY_FEASIBLE_BUT_CONSTRUCTION_CAPTURE_AND_INFERENCE_ARE_NOT_AUTHORIZED`.

The existing SG-v38 corpus provides an exactly balanced 3 × 6 panel: Potato on
SideTable, Mug on DiningTable, and Egg on CounterTop across all six task
families. Static inverse transforms show that every baseline can receive one
source-colocated Plate through only a problem-name change, two object lines,
and five initial facts. Removing those registered edits restores the exact
baseline PDDL; goals and walkthroughs are unchanged.

The design has `18` matched pairs and
`21` exposure contexts per arm:
seven per goal object. First exposures are turn-zero source choices; each
two-object game adds a second exposure at state 4.

Tokenizer-only validation loaded no model weights. Potato (38734), Mug (51489),
and Egg (18636) are each a single clean next-object token against Plate (11968).
For each source receptacle, the exact 12-token goal and Plate commands differ
only at that object token.

No treatment file was written and no game, environment, model weight, forward
pass, or RL update ran. Construction, two-process trace/prompt capture, and
CPU scoring are separate prospective stages and all remain unauthorized. Any
future result must be decided separately for Potato, Mug, and Egg over seven
original and seven swapped-order contexts; SG-v58's Potato result is context,
not evidence for Mug or Egg.
