# AAS-Pro — Basic Edition

**Acacia-Ant Inspired Adaptive Survival Algorithm** — a multi-agent
coordination algorithm with stimulus-threshold decision-making, trust and
survival rules, validated on a colony simulator against six baseline
policies.

> **Designed and developed by Ali Farshbaf Khalili**
> Farab'ad Goshtaran-e Atlas Accelerator (Atlas Trans-Dimensional Expansion Accelerator)
> alifarshbafkhalili@gmail.com
>
> Copyright (c) 2026 — All rights reserved. Released under the
> **AAS-Pro Basic Edition License** (see [LICENSE](LICENSE)): free for
> personal, academic and non-commercial research use with attribution;
> commercial/production use requires a written license from the author.

---

## What is this?

`aas_pro_standalone.py` is the complete AAS-Pro agent-coordination
algorithm **plus** the colony simulator it was designed and validated on,
merged into ONE file with **no imports outside the Python standard
library**. Drop it into any project or hand it to a colleague — nothing to
install, nothing to build. Python 3.8+ is the only requirement.

## Quick start

Use it from your own code:

```python
from aas_pro_standalone import run, summarize

world = run("AAS-Pro", scenario="malicious", seed=7)
print(summarize(world))   # NEV, task success, health, ...
```

Or run the built-in comparison demo:

```bash
python aas_pro_standalone.py                 # AAS-Pro vs v1 on 3 key scenarios
python aas_pro_standalone.py --full          # all 6 validation scenarios
python aas_pro_standalone.py --policies AAS-Pro Greedy --seed 3
```

Run the test suite (17 tests, stdlib only):

```bash
python -m unittest discover -s tests -v
```

---

## The algorithm (AASProPolicy)

Stimulus-threshold collective decision-making over 7 actions:
`WORK / EXPLORE / HELP / DEFEND / REST / LEARN / COOPERATE` (+ `IDLE`).

Every tick each agent scores each action as

```
score(action) = base_weight(action) * P(stimulus | threshold)
```

with the response curve `P = s^k / (s^k + th^k)` (k = 2), then picks the
argmax under a small exploration-noise probability. Stimuli are colony
aggregates (task pressure, threat pressure, cooperation pressure, …);
thresholds are per-agent, so different agents specialise differently.

**v3 = the v1 decision rules verbatim PLUS one measured improvement**:
stress-adaptive DEFEND — base 0.40 (v1: 0.35), colony-stress term 0.25
(v1: 0.20) and +0.10 whenever colony stress exceeds 0.5, so defense ramps
up early in threat-heavy runs instead of after the host bleeds.

Every other deviation from v1 tried in v2.1 was bisected on the tuning
grid and **rejected on measurement** (allocator rebalance, help_value 0.8,
unconditional cooperation boost, WORK compression, trust softening,
success-probability WORK filter) — see the `AASProPolicy` docstring in
the source.

### World model

A colony of agents on a shared Host with a replenishing resource pool.
Per tick: pheromone evaporation (stress-adaptive) → colony stimuli →
action selection → weighted resource allocation (net value, trust,
cooperation, need, minus risk, reliability; a sanction multiplier scales
cheaters down) → action execution → contribution-proportional task
settlement → external threats → accountability ledger + trust and
cheating-score updates → survival rules (restrict / quarantine / dead) →
environment refresh. Convergence auto-stop and JSON checkpointing
included.

### Decision contract (DEC-01, default ON)

Every policy decision is ONE object
`{action, target_task_id, expected_utility, resource_cost, confidence,
decision_reason}`; the execution engine honours the decision's target
instead of re-selecting (`cfg.use_explicit_targeting = False` restores
the exact legacy v3 re-selection path). The Auction baseline runs a real
per-tick clearing (sealed bids → one winner per task). The group
coordinator implements Group-Level Pheromone Coordination (a PARTIAL
ARC-01), **not** a full hybrid-hierarchical architecture — independent
group-level decision making and inter-group negotiation are NOT
implemented in this edition.

---

## Validation status (as shipped)

All numbers below come from this edition's own harness; see the
evaluation report and raw result files referenced at the end.

| Experiment | Result |
|---|---|
| Standalone test suite | **17/17 pass** (determinism, DEC-01 contract, real ACO roulette, PSO state save/restore, bit-for-bit checkpoint resume, multi-evidence survival, auction clearing invariants, metrics accounting, legacy-path bit-exactness) |
| Benchmark sweeps | 3,360 paired runs (7 policies × 6 scenarios × up to 100 seeds) + 360 multi-evidence runs |
| AAS-Pro vs ACO / Auction / Random | Significantly better in **all 6 scenarios** (Holm-adjusted p < 0.0001, Cohen's d up to 20) |
| AAS-Pro vs Greedy / Priority | Wins in high_threat (+1004% NEV vs Greedy) and dynamic_shift; loses in normal / scarcity / malicious |
| AAS-Pro vs PSO | PSO leads in mean NEV in neutral scenarios (+20.7% in normal); AAS-Pro is the most robust policy family in hostile scenarios |
| Ablation study (10 arms × 4 scenarios × 30 seeds) | Trust engine is the load-bearing component: removing it costs −43.1% NEV in high_threat (p = 2.1×10⁻²¹); contribution-proportional settlement −17…−22%; several v3 additions (explicit targeting, adaptive pheromone, stress-DEFEND) are statistically neutral in most scenarios |
| Adversarial suite | 99.8% of malicious agents contained (multi-criteria mean); DDoS NEV +12.6% vs v1 |
| Out-of-design (7 unseen scenarios) | Rank #1 on black_swan, top-3 on 5/7 scenarios |
| Stability | 120,960 agent-ticks without divergence (full 7-day horizon) |
| Performance | ~0.18 ms per decision call; 0.35–1.25 ms per tick at scale; peak 2,433 agent-ticks/s; ≤ 14.2 MB memory |

### Known limitations (documented, not hidden)

- **False-restriction of honest agents** (48–90% by scenario) is a
  SURVIVAL-RULE property shared by v1 and v3: agents whose trust dips
  below 0.15 without any violation get restricted. Fixing it safely
  requires redesigning the sanctioning rules; this edition deliberately
  does not paper over it. An experimental opt-in rule
  (`cfg.use_multievidence_survival = True`) reduces the false-restriction
  rate from 55.3% → 34.0% (malicious scenario) while raising NEV, with
  containment unchanged at 99.3% — default OFF keeps the validated Basic
  dynamics unchanged.
- The v3-vs-v1 NEV delta is **not statistically significant at 30 seeds**
  (p ≈ 0.56); the reproducible effect of stress-adaptive DEFEND is +3.4
  points of final host health in the high-threat scenario (88.6 vs 85.3).
- Not implemented in Basic: independent group-level decision making and
  inter-group negotiation (only partial group-level pheromone
  coordination).

---

## Repository layout

```
aas_pro_standalone.py    The algorithm + simulator (single file, stdlib only)
tests/
  test_aas_standalone.py  17-test suite (python -m unittest)
data/
  regression_pre.json     Golden outputs for the legacy-path bit-exact test
LICENSE                   AAS-Pro Basic Edition License
CITATION.cff              Citation metadata for GitHub
CHANGELOG.md              Edition history
```

## Citing this work

If you use this software in academic work, please cite:

> Ali Farshbaf Khalili (2026). *AAS-Pro Basic Edition: an Acacia-Ant
> Inspired Adaptive Survival Algorithm for multi-agent coordination.*
> https://github.com/<Alifarshbafkhalili>/AAS-Pro

(Update the URL after creating your repository — see `CITATION.cff`.)

## Contact

Ali Farshbaf Khalili — alifarshbafkhalili@gmail.com
Farab'ad Goshtaran-e Atlas Accelerator
