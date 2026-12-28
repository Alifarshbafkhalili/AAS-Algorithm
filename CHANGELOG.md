# Changelog — AAS-Pro Basic Edition

## Basic Edition (2026-12-27)

First public release of the single-file, dependency-free edition.
The complete AAS-Pro agent-coordination algorithm plus the colony
simulator it was designed and validated on, merged into
`aas_pro_standalone.py` (Python standard library only, Python 3.8+).

### Contents
- `aas_pro_standalone.py` — algorithm + simulator + 6 baseline policies
  (AAS-Pro, Greedy, PSO, ACO, Auction, Priority, Random) + CLI demo.
- `tests/test_aas_standalone.py` — 17-test stdlib unittest suite:
  determinism, DEC-01 decision contract, real ACO roulette, PSO state
  save/restore, bit-for-bit checkpoint resume, multi-evidence survival,
  auction clearing invariants, metrics accounting, legacy-path
  bit-exactness. All 17 pass.
- `data/regression_pre.json` — golden outputs for the legacy-path
  bit-exact test.
- LICENSE (AAS-Pro Basic Edition License), CITATION.cff, this changelog.

### Validation summary (this edition's own harness)
- Benchmark: 3,360 paired runs (7 policies × 6 scenarios × up to 100
  seeds); 360 multi-evidence runs; 360-measurement ablation study.
- AAS-Pro significantly dominates ACO, Auction and Random in all six
  scenarios (Holm-adjusted p < 0.0001).
- Trust engine is the load-bearing component: removing it costs −43.1%
  NEV in high_threat (p = 2.1×10⁻²¹).
- Adversarial: 99.8% malicious containment (multi-criteria mean);
  stability 120,960 agent-ticks without divergence.
- Known limitation (documented, not hidden): false-restriction of honest
  agents (48–90% by scenario) is a survival-rule property shared by v1
  and v3; the opt-in `use_multievidence_survival` rule reduces it
  (55.3% → 34.0% in the malicious scenario) and is default OFF.

### Relationship to earlier internal versions
- **v1** (`aaa_v1_original.py`): the original decision rules. Ported
  verbatim into this file as the `AASProV1TruePolicy` baseline.
- **v2.1**: superseded — shipped policy deviations that were all
  REJECTED on measurement in controlled bisects (allocator rebalance,
  help_value 0.8, unconditional cooperation boost, WORK compression,
  trust softening, success-probability WORK filter).
- **v3**: v1 decision rules verbatim PLUS one measured improvement —
  stress-adaptive DEFEND. At 30 seeds the NEV delta vs v1 is not
  statistically significant (p ≈ 0.56); the reproducible effect is +3.4
  points of final host health in the high-threat scenario (88.6 vs 85.3).
- **Basic Edition**: v3 dynamics frozen by the author's decision, with
  the DEC-01 decision contract on by default and an opt-in
  multi-evidence survival rule (off by default) so the validated
  dynamics remain unchanged.
