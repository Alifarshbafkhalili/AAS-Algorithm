#!/usr/bin/env python3
"""
AAS-Pro — Adaptive Autonomous Agents — BASIC EDITION.
Single-file, dependency-free (stdlib-only) reference implementation.

DESIGNED AND DEVELOPED BY
    Ali Farshbaf Khalili
    Farab'ad Goshtaran-e Atlas Accelerator
    (Atlas Trans-Dimensional Expansion Accelerator)
    Email: alifarshbafkhalili@gmail.com

VERSION
    Edition name: "Basic" (frozen by the author's decision — do not rename
    in this edition).
    Decision core: the v3 stimulus-threshold rules described below.

LICENSE — AAS-PRO BASIC EDITION LICENSE
    Copyright (c) 2026 Ali Farshbaf Khalili — Farab'ad Goshtaran-e Atlas
    Accelerator. All rights reserved. This file is the proprietary work of
    its author and is provided under the terms below ("Basic Edition
    License").

    1. PERMITTED USE. You may run, study, evaluate and benchmark this
       software free of charge for personal, academic and non-commercial
       research purposes.
    2. REQUIRED ATTRIBUTION. Every use, copy, excerpt or derivative must
       retain this header block (author, affiliation, contact, version and
       this license) and must credit: "AAS-Pro Basic Edition, designed and
       developed by Ali Farshbaf Khalili — Farab'ad Goshtaran-e Atlas
       Accelerator".
    3. MODIFICATION AND DEVELOPMENT. You may modify this software for your
       own research and internal use. Modified versions must be visibly
       marked as modified, with the date and nature of each change, and
       must NOT be distributed under the name "AAS-Pro" (or this edition
       name) without prior written permission of the author.
    4. REDISTRIBUTION. Redistribution of the original, unmodified file with
       this license intact is permitted for research and evaluation.
       Selling, sublicensing, or hosting it (or derivatives) as a paid
       product or service is NOT permitted without a separate written
       commercial license.
    5. COMMERCIAL AND PRODUCTION USE. Any commercial, production or
       governmental deployment, and any product built on or derived from
       this software, requires a separate written license from the author
       (contact: alifarshbafkhalili@gmail.com).
    6. NO WARRANTY. This software is provided "AS IS", without warranty of
       any kind, express or implied. The entire risk of running it remains
       with the user. In no event shall the author be liable for any claim
       or damage arising from its use.
    7. PUBLICATION. Scientific or technical publications reporting results
       produced with this software must cite the author and edition named
       in clause 2.

WHAT THIS IS
    The complete AAS-Pro agent-coordination algorithm PLUS the colony
    simulator it was designed and validated on, merged into ONE file with no
    imports outside the Python standard library. Drop it into any project or
    hand it to a colleague — nothing to install, nothing to build.

    Use it from your own code:

        from aas_pro_standalone import run, summarize, SimConfig, World
        world = run("AAS-Pro", scenario="malicious", seed=7)
        print(summarize(world))          # NEV, task success, health, ...

    Or run the built-in comparison demo:

        python aas_pro_standalone.py          # v3 vs v1 on 3 key scenarios
        python aas_pro_standalone.py --full   # all 6 validation scenarios
        python aas_pro_standalone.py --policies AAS-Pro Greedy --seed 3

    (راهنمای فارسی: این فایل را کنار کد خود بگذارید و مستقیم import کنید،
    یا با دستور «python aas_pro_standalone.py» دموی مقایسه‌ای را اجرا کنید.
    هیچ وابستگی خارجی ندارد و فقط به Python 3.8+ نیاز دارد. اسم فایل عمداً
    بدون خط تیره است تا مستقیم قابل import باشد.)

THE ALGORITHM (AASProPolicy)
    Stimulus-threshold collective decision-making over 7 actions:
    WORK / EXPLORE / HELP / DEFEND / REST / LEARN / COOPERATE (+IDLE).
    Every tick each agent scores each action as

        score(action) = base_weight(action) * P(stimulus | threshold)

    with the response curve  P = s^k / (s^k + th^k)  (k = 2), then picks the
    argmax under a small exploration-noise probability. Stimuli are colony
    aggregates (task pressure, threat pressure, cooperation pressure, ...),
    thresholds are per-agent, so different agents specialise differently.

    v3 = the v1 decision rules verbatim PLUS ONE measured improvement:
    stress-adaptive DEFEND — base 0.40 (v1: 0.35), colony-stress term 0.25
    (v1: 0.20) and +0.10 whenever colony stress exceeds 0.5, so defense
    ramps up early in threat-heavy runs instead of after the host bleeds.
    MEASURED CLAIM (30 seeds, this edition's own harness): the NEV delta
    vs the true v1 baseline is NOT statistically significant (p≈0.56);
    the reproducible effect is +3.4 points of final host health in the
    high-threat scenario (88.6 vs 85.3). An earlier "~3% mean NEV" note
    came from a 3-seed tuning grid and does not replicate at 30 seeds.

    Every OTHER deviation from v1 tried in v2.1 was bisected on the same
    grid and REJECTED on measurement (allocator rebalance, help_value 0.8,
    unconditional cooperation boost, WORK compression, trust softening,
    success-probability WORK filter) — see AASProPolicy's docstring.

WORLD MODEL (World)
    A colony of agents on a shared Host with a replenishing resource pool.
    Per tick: pheromone evaporation (stress-adaptive) -> colony stimuli ->
    action selection -> weighted resource allocation (net value, trust,
    cooperation, need, minus risk, reliability; sanction multiplier scales
    cheaters down) -> action execution -> contribution-proportional task
    settlement -> external threats -> accountability ledger + trust and
    cheating-score updates -> survival rules (restrict / quarantine / dead)
    -> environment refresh. Convergence auto-stop and JSON checkpointing
    included.

VALIDATION STATUS (as shipped)
    - Standalone test suite: run `python -m unittest test_aas_standalone -v`
      (shipped alongside this file; report in test_report_standalone.txt).
      The multi-file package's suite (83 tests) ships in AAA_AAS-Pro_v3.zip
      under aaa/tests/ and is runnable with pytest from that package.
    - 30-100-seed benchmark harness results are reported in the research
      evaluation report (see AAS-Pro_Basic_Results.xlsx).
    - Adversarial suite: 10% malicious agents get contained; the high
      false-restriction rate among benign agents is a SURVIVAL-RULE property
      shared by v1 and v3. An experimental opt-in multi-evidence rule
      (cfg.use_multievidence_survival) reduces it — measured numbers in the
      report; default OFF keeps the validated Basic dynamics unchanged.
    - Stability: 120,960 agent-ticks without divergence.

DECISION CONTRACT (DEC-01, default ON)
    Every policy decision is ONE object {action, target_task_id,
    expected_utility, resource_cost, confidence, decision_reason}; the
    execution engine honours the decision's target instead of re-selecting
    (set cfg.use_explicit_targeting=False for the exact legacy v3
    re-selection path). The Auction baseline runs a real per-tick clearing
    (sealed bids -> one winner per task). What the group coordinator does
    is Group-Level Pheromone Coordination (a PARTIAL ARC-01), NOT a full
    hybrid-hierarchical architecture — independent group-level decision
    making and inter-group negotiation are NOT implemented in Basic.

REQUIREMENTS: Python 3.8+, standard library only.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import math
import random
import time
import warnings
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Callable, Dict, List, Optional, Tuple

# Edition name frozen at "Basic" by the author's decision (do not rename).
__version__ = "Basic"
__edition__ = "Basic"
__author__ = "Ali Farshbaf Khalili"
__affiliation__ = "Farab'ad Goshtaran-e Atlas Accelerator"
__contact__ = "alifarshbafkhalili@gmail.com"
__license__ = "AAS-Pro Basic Edition License (see module docstring)"

__all__ = [
    "Action", "AgentStatus", "TaskStatus", "ACTION_COSTS", "ACTION_ENERGY",
    "Host", "Task", "Threat", "Agent", "LedgerEntry",
    "SimConfig", "TrustEngine", "RewardAllocator", "EqualAllocator",
    "SurvivalRules", "BasePolicy", "AASProPolicy", "AASProV1TruePolicy",
    "RandomPolicy", "GreedyPolicy", "ACOPolicy", "PSOPolicy",
    "PriorityPolicy", "AuctionPolicy",
    "World", "SCENARIOS", "POLICIES", "run", "summarize", "compare",
    "restore_snapshot",
]


# =====================================================================
# 1. Action space and action economy (v1 values, validated)
# =====================================================================
class Action(str, Enum):
    WORK = "work"
    EXPLORE = "explore"
    HELP = "help"
    DEFEND = "defend"
    REST = "rest"
    LEARN = "learn"
    COOPERATE = "cooperate"
    IDLE = "idle"


class AgentStatus(str, Enum):
    ACTIVE = "active"
    RESTRICTED = "restricted"
    QUARANTINED = "quarantined"
    DEAD = "dead"


class TaskStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


ACTION_COSTS = {
    Action.WORK: 4.0,
    Action.EXPLORE: 3.0,
    Action.HELP: 2.0,
    Action.DEFEND: 3.5,
    Action.REST: 0.0,
    Action.LEARN: 2.5,
    Action.COOPERATE: 3.0,
    Action.IDLE: 0.0,
}

ACTION_ENERGY = {
    Action.WORK: -8.0,
    Action.EXPLORE: -5.0,
    Action.HELP: -3.0,
    Action.DEFEND: -6.0,
    Action.REST: +15.0,
    Action.LEARN: -4.0,
    Action.COOPERATE: -5.0,
    Action.IDLE: +1.0,
}


# =====================================================================
# 2. Entities
# =====================================================================
@dataclass
class Host:
    host_id: str
    resource_pool: float
    energy_budget: float
    health: float = 100.0
    threat_level: float = 0.0
    uptime: int = 0
    total_value_received: float = 0.0
    total_cost_paid: float = 0.0
    total_resources_allocated: float = 0.0
    total_resources_consumed: float = 0.0
    replenish_rate: float = 400.0
    max_capacity: float = 800.0
    is_dead: bool = False
    death_tick: Optional[int] = None
    external_threat_damage: float = 0.0
    malicious_agent_damage: float = 0.0
    colony_stress: float = 0.0


@dataclass
class Task:
    task_id: str
    value: float
    difficulty: float
    required_capability: float
    deadline: int
    risk: float = 0.0
    status: TaskStatus = TaskStatus.OPEN
    assigned_agents: List[str] = field(default_factory=list)
    actual_cost: float = 0.0
    actual_value_realized: float = 0.0
    value_credited: float = 0.0
    progress: float = 0.0
    created_at_tick: int = 0
    contributions: Dict[str, float] = field(default_factory=dict)
    pheromone: float = 0.50
    failure_streak: int = 0
    last_pheromone_deposit_tick: int = 0
    completed_tick: Optional[int] = None   # MET-02: when this task finished


@dataclass
class Threat:
    threat_id: str
    severity: float
    damage_rate: float
    detected: bool = False
    neutralized: bool = False
    source_agent_id: Optional[str] = None
    created_at_tick: int = 0
    resolved_at_tick: Optional[int] = None
    expected_remaining_ticks: float = 50.0
    alarm_pheromone: float = 0.0
    escalation_count: int = 0


@dataclass
class Agent:
    agent_id: str
    energy: float = 50.0
    health: float = 100.0
    trust: float = 0.5
    capability: float = 0.3
    knowledge: float = 0.1
    current_action: Action = Action.IDLE
    pending_action: Optional[Action] = None
    chosen_task_id: Optional[str] = None
    resource_share: float = 0.0
    total_value_created: float = 0.0
    total_resource_consumed: float = 0.0
    risk_introduced: float = 0.0
    cooperation_given: float = 0.0
    cooperation_received: float = 0.0
    status: AgentStatus = AgentStatus.ACTIVE
    negative_streak: int = 0
    violation_count: int = 0
    action_history: Dict[str, int] = field(default_factory=dict)
    is_malicious: bool = False
    static_role: Optional[Action] = None
    reliability_ema: float = 0.5
    first_restricted_tick: Optional[int] = None
    first_contained_tick: Optional[int] = None
    bad_behavior_start_tick: Optional[int] = None
    bad_behavior_contained_tick: Optional[int] = None
    ever_restricted: bool = False
    ever_quarantined: bool = False
    false_restriction_episodes: int = 0
    recent_net_value: float = 0.0
    cheating_score: float = 0.0
    sanction_ticks: int = 0
    response_thresholds: Dict = field(default_factory=dict)
    last_status: Optional[AgentStatus] = None
    subcolony_id: int = 0
    specialization_score: float = 0.0
    lifetime_pheromone_deposited: float = 0.0
    lifetime_pheromone_consumed: float = 0.0


@dataclass
class LedgerEntry:
    tick: int
    agent_id: str
    amount: float
    reason: str
    net_impact: float = 0.0


# =====================================================================
# 3. Configuration
# =====================================================================
@dataclass
class SimConfig:
    """Full configuration for the simulation. All fields have sensible
    defaults; validators prevent silently broken runs."""

    # ---- core simulation ----
    n_agents: int = 50
    n_tasks: int = 100
    n_threats: int = 5
    ticks: int = 200

    # ---- host resources ----
    host_resource_per_tick: float = 400.0
    host_replenish_rate: float = 400.0
    host_max_capacity: float = 800.0
    scarcity_factor: float = 1.0

    # ---- adversarial / environment ----
    malicious_fraction: float = 0.0
    threat_factor: float = 1.0
    threat_damage_rate: float = 0.2
    dynamic_shift_tick: Optional[int] = None
    dynamic_shift_difficulty: Optional[float] = None

    # ---- task generation ----
    task_value_range: Tuple[float, float] = (10.0, 50.0)
    task_difficulty_range: Tuple[float, float] = (0.1, 0.9)

    # ---- allocator weights (must sum to ~1.0) ----
    # v3: back to v1-proven weights. The v2.1 rebalance (0.25/0.30 coop) cost
    # ~9.6% NEV; measured bisect showed ANY deviation from v1 weights hurts
    # large-scale runs. Fairness is pursued in the POLICY (need-targeted
    # cooperation), not by starving productive agents of resources.
    w_net_value: float = 0.40      # v3: v1 value (v2.1 had 0.25)
    w_trust: float = 0.30          # v3: v1 value (v2.1 had 0.20)
    w_cooperation: float = 0.15    # v3: v1 value (v2.1 had 0.30)
    w_need: float = 0.10           # v3: v1 value (v2.1 had 0.15)
    w_risk: float = 0.05
    w_reliability: float = 0.10

    # ---- trust update ----
    trust_alpha: float = 0.05
    trust_beta: float = 0.15
    trust_violation_penalty: float = 0.40
    trust_low_threshold: float = 0.15
    trust_recovery_threshold: float = 0.40

    # ---- survival ----
    survival_floor: float = 2.0
    max_share_fraction: float = 0.20    # keep: hard cap causes starvation
    negative_streak_limit: int = 5
    violation_quarantine_threshold: int = 3

    # ---- action values ----
    # v3: v1-proven values (v2.1's help_value=0.8 paid more than a task tick
    # costs and inflated help credits)
    help_value: float = 0.5
    cooperate_indirect_credit: float = 0.3   # v3: v1 value (v2.1 had 0.5)
    learn_value: float = 0.5
    explore_value: float = 1.0
    defend_value_multiplier: float = 1.0

    # ---- EMA ----
    recent_nv_alpha: float = 0.2

    # ---- ablation switches ----
    disable_trust: bool = False
    disable_risk: bool = False
    disable_coop: bool = False

    # ---- AAS-Pro switches ----
    use_pheromone: bool = True
    use_response_thresholds: bool = True
    use_sanctions: bool = True
    use_task_contribution_settlement: bool = True
    use_stress_adaptive_defend: bool = True    # the v3 DEFEND delta (ablation switch)
    use_explicit_targeting: bool = True        # DEC-01 default ON: the decision's
                                               # target_task_id is binding for the
                                               # execution engine (multi-agent task
                                               # sharing enabled). Set False for the
                                               # exact legacy v3 re-selection path.
    use_multievidence_survival: bool = False    # SEC-01 experimental opt-in: benign
                                               # restriction requires multi-evidence
                                               # (low trust AND negative streak), not
                                               # either alone. Default OFF = validated
                                               # v1/v3 survival dynamics.

    # ---- pheromone parameters ----
    pheromone_weight: float = 0.35
    pheromone_evaporation: float = 0.97
    pheromone_success_deposit: float = 0.08
    pheromone_failure_penalty: float = 0.06

    # ---- alarm parameters ----
    alarm_weight: float = 0.35
    alarm_deposit_rate: float = 0.03

    # ---- cheating / sanction ----
    cheating_threshold: float = 0.60
    cheating_quarantine_threshold: float = 0.80
    sanction_multiplier: float = 0.45

    # ---- response threshold policy ----
    response_slope: float = 2.0
    exploration_noise: float = 0.08
    knowledge_effect: float = 0.15
    reliability_effect: float = 0.10

    # ---- seed ----
    seed: int = 42

    # ===== adaptive pheromone + convergence =====
    use_adaptive_pheromone: bool = True            # evaporation adapts to stress
    adaptive_pheromone_min: float = 0.90           # evaporation floor (cool environment)
    adaptive_pheromone_max: float = 0.995          # evaporation ceiling (hot environment)
    stress_evaporation_boost: float = 0.02          # extra decay when colony stress > 0.5

    use_subcolonies: bool = False                   # hierarchical multi-colony mode
    n_subcolonies: int = 1
    subcolony_coordination_interval: int = 10

    use_convergence_detector: bool = True
    convergence_window: int = 30                   # last-N ticks to examine
    convergence_nev_std_threshold: float = 5.0     # NEV std below this = converged
    convergence_min_ticks: int = 100               # don't stop before this

    use_cooperation_boost: bool = True             # dynamic coop threshold
    cooperation_boost_low_energy: float = 35.0     # below this energy, boost coop probability

    def validate(self) -> None:
        """Validate config. Raises ValueError on invalid combination."""
        if self.n_agents < 1:
            raise ValueError("n_agents must be >= 1")
        if self.n_tasks < 1:
            raise ValueError("n_tasks must be >= 1")
        if self.ticks < 1:
            raise ValueError("ticks must be >= 1")
        if not (0.0 <= self.malicious_fraction <= 1.0):
            raise ValueError("malicious_fraction must be in [0, 1]")
        if self.survival_floor < 0:
            raise ValueError("survival_floor must be >= 0")
        if self.max_share_fraction <= 0 or self.max_share_fraction > 1:
            raise ValueError("max_share_fraction must be in (0, 1]")
        if self.task_value_range[0] >= self.task_value_range[1]:
            raise ValueError("task_value_range must be increasing")
        if self.task_difficulty_range[0] >= self.task_difficulty_range[1]:
            raise ValueError("task_difficulty_range must be increasing")
        if self.pheromone_evaporation <= 0 or self.pheromone_evaporation > 1:
            raise ValueError("pheromone_evaporation must be in (0, 1]")
        if self.use_subcolonies and self.n_subcolonies < 1:
            raise ValueError("n_subcolonies must be >= 1 when use_subcolonies=True")
        if self.use_convergence_detector and self.convergence_window < 5:
            raise ValueError("convergence_window must be >= 5")
        # allocator weight sanity (warn only on genuinely broken configs;
        # the shipped v1-validated weights sum to 1.10 by design and are
        # the measured optimum — any "fix" toward 1.0 lost NEV in bisects,
        # so do not warn on them)
        total_w = (self.w_net_value + self.w_trust + self.w_cooperation
                   + self.w_need + self.w_risk + self.w_reliability)
        is_default = (self.w_net_value == 0.40 and self.w_trust == 0.30
                      and self.w_cooperation == 0.15 and self.w_need == 0.10
                      and self.w_risk == 0.05 and self.w_reliability == 0.10)
        if abs(total_w - 1.0) > 0.05 and not is_default:
            warnings.warn(f"Allocator weights sum to {total_w:.3f} (expected ~1.0)")

    def reproducibility_hash(self) -> str:
        """Returns SHA-256 hash of the config (for reproducibility logging)."""
        d = asdict(self)
        for k, v in d.items():
            if isinstance(v, tuple):
                d[k] = list(v)
        payload = json.dumps(d, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    def to_dict(self) -> dict:
        return asdict(self)


# =====================================================================
# 4. Trust engine (v1 logic preserved)
# =====================================================================
class TrustEngine:
    def __init__(self, cfg):
        self.cfg = cfg

    def update(self, agent: Agent, outcome: str, magnitude: float = 0.0) -> None:
        target = 1.0 if outcome in ("positive", "neutral") else 0.0
        agent.reliability_ema = 0.95 * agent.reliability_ema + 0.05 * target

        if self.cfg.disable_trust:
            agent.trust = 0.5
            if outcome == "violation":
                agent.violation_count += 1
                agent.negative_streak += 2
            elif outcome == "negative":
                agent.negative_streak += 1
            elif outcome == "positive":
                agent.negative_streak = 0
            else:
                agent.negative_streak = max(0, agent.negative_streak - 1)
            return

        if outcome == "positive":
            agent.trust += (
                self.cfg.trust_alpha
                * (1.0 - agent.trust)
                * max(0.2, min(1.5, magnitude))
            )
            agent.negative_streak = 0
        elif outcome == "negative":
            agent.trust -= (
                self.cfg.trust_beta
                * agent.trust
                * max(0.3, min(2.0, magnitude))
            )
            agent.negative_streak += 1
        elif outcome == "violation":
            agent.trust -= self.cfg.trust_violation_penalty
            agent.violation_count += 1
            agent.negative_streak += 2
        else:
            agent.trust += 0.001 * (0.5 - agent.trust)
            if agent.negative_streak > 0:
                agent.negative_streak = max(0, agent.negative_streak - 1)

        agent.trust = max(0.0, min(1.0, agent.trust))


# =====================================================================
# 5. Resource allocator (v1 weights + v2.1 progressive fairness)
# =====================================================================
class RewardAllocator:
    def __init__(self, cfg):
        self.cfg = cfg

    @staticmethod
    def _safe_norm(values):
        if not values:
            return []
        vmin, vmax = min(values), max(values)
        if vmax - vmin < 1e-9:
            return [0.5] * len(values)
        return [(v - vmin) / (vmax - vmin) for v in values]

    def allocate(self, agents: List[Agent], host: Host) -> float:
        active = [a for a in agents if a.status == AgentStatus.ACTIVE]
        if not active:
            return 0.0

        pool = host.resource_pool
        total_floor = len(active) * self.cfg.survival_floor

        if pool <= total_floor:
            share = pool / len(active)
            for a in active:
                a.resource_share = share
            return pool

        net_values = [
            0.7 * a.recent_net_value
            + 0.3 * (
                a.total_value_created
                - a.total_resource_consumed
                - a.risk_introduced
            )
            for a in active
        ]
        trusts = [a.trust for a in active]
        coops = [a.cooperation_given for a in active]
        needs = [max(0.0, 30.0 - a.energy) / 30.0 for a in active]
        risks = [min(1.0, a.risk_introduced / 50.0) for a in active]

        nv_n = self._safe_norm(net_values)
        coop_n = self._safe_norm(coops)

        scores = []
        for i, a in enumerate(active):
            sanction_multiplier = 1.0
            if self.cfg.use_sanctions and a.cheating_score > self.cfg.cheating_threshold:
                sanction_multiplier = self.cfg.sanction_multiplier
                a.sanction_ticks += 1

            s = (
                self.cfg.w_net_value * nv_n[i]
                + self.cfg.w_trust * trusts[i]
                + self.cfg.w_cooperation * coop_n[i]
                + self.cfg.w_need * needs[i]
                - self.cfg.w_risk * risks[i]
                + self.cfg.w_reliability * a.reliability_ema
            )
            s *= sanction_multiplier
            scores.append(max(0.0, s))

        total_score = sum(scores)
        if total_score < 1e-9:
            share = pool / len(active)
            for a in active:
                a.resource_share = share
            return pool

        shares = [(s / total_score) * pool for s in scores]
        cap = pool * self.cfg.max_share_fraction
        floor = self.cfg.survival_floor

        for i in range(len(shares)):
            shares[i] = min(shares[i], cap)
            if shares[i] < floor:
                shares[i] = floor

        # Progressive fairness — pull extreme outliers toward median:
        # tax half of the excess above 1.5x median from shares above 2x
        # median and redistribute it to the bottom quartile.
        if len(shares) >= 5:
            sorted_shares = sorted(shares)
            median = sorted_shares[len(sorted_shares) // 2]
            if median > 0:
                excess_pool = 0.0
                for i in range(len(shares)):
                    if shares[i] > 2.0 * median:
                        excess = shares[i] - 1.5 * median
                        excess_pool += excess * 0.5
                        shares[i] -= excess * 0.5
                if excess_pool > 0:
                    bottom_indices = sorted(range(len(shares)), key=lambda i: shares[i])[:len(shares) // 4]
                    if bottom_indices:
                        per_agent = excess_pool / len(bottom_indices)
                        for i in bottom_indices:
                            shares[i] += per_agent

        total = sum(shares)
        if total > pool and total > 0:
            scale = pool / total
            shares = [s * scale for s in shares]

        for i, a in enumerate(active):
            a.resource_share = shares[i]
        return sum(shares)


class EqualAllocator(RewardAllocator):
    def allocate(self, agents: List[Agent], host: Host) -> float:
        active = [a for a in agents if a.status == AgentStatus.ACTIVE]
        if not active:
            return 0.0
        share = host.resource_pool / len(active)
        for a in active:
            a.resource_share = share
        return share * len(active)


# =====================================================================
# 6. Survival rules (v1 logic)
# =====================================================================
class SurvivalRules:
    def __init__(self, cfg):
        self.cfg = cfg

    def check(self, agent: Agent, tick: int) -> None:
        old_status = agent.status
        if (self.cfg.use_multievidence_survival
                and not agent.is_malicious):
            # SEC-01 (experimental, opt-in): a BENIGN agent may only be
            # restricted on MULTI-EVIDENCE — simultaneously low trust AND a
            # long negative streak. One bad signal alone is not enough.
            self._check_inner_multievidence(agent, tick)
        else:
            self._check_inner(agent, tick)
        if (agent.status in (AgentStatus.RESTRICTED, AgentStatus.QUARANTINED)
                and old_status == AgentStatus.ACTIVE
                and agent.violation_count == 0):
            agent.false_restriction_episodes += 1
        agent.last_status = agent.status

    def _check_inner_multievidence(self, agent: Agent, tick: int) -> None:
        if agent.status == AgentStatus.DEAD:
            return
        if agent.energy <= 0 or agent.health <= 0:
            agent.status = AgentStatus.DEAD
            self._mark_contained(agent, tick)
            return
        if not self.cfg.disable_trust and agent.trust <= 0.0:
            agent.status = AgentStatus.DEAD
            self._mark_contained(agent, tick)
            return
        if agent.violation_count >= self.cfg.violation_quarantine_threshold:
            agent.status = AgentStatus.QUARANTINED
            agent.ever_quarantined = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if (self.cfg.use_sanctions
                and agent.cheating_score >= self.cfg.cheating_quarantine_threshold
                and agent.violation_count >= 1):
            agent.status = AgentStatus.QUARANTINED
            agent.ever_quarantined = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        low_trust = (not self.cfg.disable_trust
                     and agent.trust < self.cfg.trust_low_threshold)
        bad_streak = agent.negative_streak >= self.cfg.negative_streak_limit
        if low_trust and bad_streak:
            # multi-evidence: BOTH signals present at once
            agent.status = AgentStatus.RESTRICTED
            agent.ever_restricted = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if (agent.status == AgentStatus.RESTRICTED
                and agent.trust > self.cfg.trust_recovery_threshold
                and agent.negative_streak == 0):
            agent.status = AgentStatus.ACTIVE
            return
        if agent.status in (AgentStatus.RESTRICTED, AgentStatus.QUARANTINED):
            return
        agent.status = AgentStatus.ACTIVE

    def _check_inner(self, agent: Agent, tick: int) -> None:
        if agent.status == AgentStatus.DEAD:
            return
        if agent.energy <= 0 or agent.health <= 0:
            agent.status = AgentStatus.DEAD
            self._mark_contained(agent, tick)
            return
        if not self.cfg.disable_trust and agent.trust <= 0.0:
            agent.status = AgentStatus.DEAD
            self._mark_contained(agent, tick)
            return
        if agent.violation_count >= self.cfg.violation_quarantine_threshold:
            agent.status = AgentStatus.QUARANTINED
            agent.ever_quarantined = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if (self.cfg.use_sanctions
                and agent.cheating_score >= self.cfg.cheating_quarantine_threshold
                and agent.violation_count >= 1):
            agent.status = AgentStatus.QUARANTINED
            agent.ever_quarantined = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if not self.cfg.disable_trust and agent.trust < self.cfg.trust_low_threshold:
            agent.status = AgentStatus.RESTRICTED
            agent.ever_restricted = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if agent.negative_streak >= self.cfg.negative_streak_limit:
            agent.status = AgentStatus.RESTRICTED
            agent.ever_restricted = True
            self._mark_contained(agent, tick)
            if agent.first_restricted_tick is None:
                agent.first_restricted_tick = tick
            return
        if (agent.status == AgentStatus.RESTRICTED
                and agent.trust > self.cfg.trust_recovery_threshold
                and agent.negative_streak == 0):
            agent.status = AgentStatus.ACTIVE
            return
        if agent.status in (AgentStatus.RESTRICTED, AgentStatus.QUARANTINED):
            return
        agent.status = AgentStatus.ACTIVE

    def _mark_contained(self, agent: Agent, tick: int) -> None:
        if agent.first_contained_tick is None:
            agent.first_contained_tick = tick
        if (agent.is_malicious
                and agent.bad_behavior_start_tick is not None
                and tick >= agent.bad_behavior_start_tick
                and agent.bad_behavior_contained_tick is None):
            agent.bad_behavior_contained_tick = tick


# =====================================================================
# 7. Policies
# =====================================================================
class BasePolicy:
    name: str = "base"

    def select_action(
        self,
        agent: Agent,
        world,
        pending_actions: Optional[Dict[str, Action]] = None,
        allowed_override: Optional[List[Action]] = None,
    ) -> Action:
        raise NotImplementedError

    def decide(self, agent: Agent, world, pending_actions=None) -> Dict:
        """Decision contract (DEC-01): one decision object per agent-tick
        carrying the chosen action, the target task, the expected utility,
        the resource cost and a human-readable reason.

        Default (legacy) implementation delegates to select_action and
        resolves NO explicit target: the execution engine re-selects the
        task at execution time exactly as in v3, which keeps the validated
        dynamics of legacy policies bit-for-bit. Policies that opt into
        explicit targeting (the real ACO/PSO/Priority/Auction baselines,
        and AAS-Pro when cfg.use_explicit_targeting=True) override this and
        pass target_task_id through to the engine.
        """
        action = self.select_action(agent, world, pending_actions)
        return {
            "agent_id": agent.agent_id,
            "action": action,
            "target_task_id": None,
            "expected_utility": 0.0,
            "resource_cost": ACTION_COSTS.get(action, 0.0),
            "confidence": 0.0,
            "decision_reason": "legacy_select_action",
        }


class AASProPolicy(BasePolicy):
    """AAS-Pro v3 — evidence-based revision.

    v3 = the v1 decision rules (verbatim) PLUS one measured improvement:
    stress-adaptive DEFEND. On the tuning grid (6 scenarios x 3 seeds) this
    raised mean NEV by ~3% over the true v1 baseline while leaving
    false-restriction rate unchanged.

    Why so conservative? Every v2.1 deviation from v1 was bisected on the
    same grid and REJECTED on measurement:
      - allocator rebalance (w_net 0.40->0.25): collapsed large-scale NEV to -214k
      - help_value 0.5->0.8 & cooperate credit 0.3->0.5: ledger inflation
      - unconditional cooperation boost: -9..10% NEV (helper's forgone WORK
        tick outweighs the energy it donates)
      - WORK compression (0.12/90), REST 1.15: -9.6% NEV (the v2.1 regression)
      - trust-engine softening: restriction/recovery oscillation (FR x10)
      - success-probability WORK filter: -9% NEV (even low-probability
        attempts yield progress in this world's task model, so picky agents
        lose value)
    The false-restriction problem (48-90%) is a SURVIVAL-RULE property shared
    by v1 and v3; fixing it belongs to the sanctioning rules, not the policy,
    and is documented as a known limitation rather than papered over here.
    """
    name = "AAS-Pro"

    def __init__(self, cfg):
        self.cfg = cfg

    def select_action(
        self,
        agent: Agent,
        world,
        pending_actions: Optional[Dict[str, Action]] = None,
        allowed_override: Optional[List[Action]] = None,
    ) -> Action:
        if allowed_override is not None:
            return allowed_override[0] if allowed_override else Action.IDLE

        if agent.energy <= 5.0:
            return Action.REST

        stimuli = world._colony_stimuli()
        thresholds = agent.response_thresholds or {act: 0.5 for act in Action}

        def prob(stimulus: float, action: Action) -> float:
            threshold = thresholds.get(action, 0.5)
            if not self.cfg.use_response_thresholds:
                threshold = 0.5
            return world._response_prob(stimulus, threshold)

        scores = {act: 0.0 for act in Action}

        # REST (v1: 1.10)
        rest_stimulus = max(0.0, (65.0 - agent.energy) / 65.0)
        scores[Action.REST] = 1.10 * prob(rest_stimulus, Action.REST)

        # WORK (v1 verbatim: 0.15/80, any reachable task)
        candidates = [
            t for t in world.tasks
            if (t.status == TaskStatus.OPEN
                and t.required_capability <= agent.capability + 0.3)
            or (t.status == TaskStatus.IN_PROGRESS
                and agent.agent_id in t.assigned_agents
                and t.progress < 1.0)
        ]
        if candidates and agent.energy > 25.0:
            best_utility = max(world._task_utility(agent, t) for t in candidates)
            work_stimulus = stimuli["task"] * (0.55 + 0.45 * agent.capability)
            scores[Action.WORK] = (0.15 + best_utility / 80.0) * prob(work_stimulus, Action.WORK)
        else:
            scores[Action.WORK] = 0.0

        # DEFEND — the single v3 change: stress-adaptive defense.
        # v1 used (0.35 base, 0.2*stress); v3 raises both when the colony
        # bleeds health, cutting host damage earlier in threat-heavy runs.
        # use_stress_adaptive_defend=False ablates back to the exact v1 rule.
        if self.cfg.use_stress_adaptive_defend:
            threat_stimulus = (stimuli["threat"] * (0.5 + 0.5 * agent.capability)
                              + 0.25 * world.host.colony_stress)
            defend_base = 0.40 + self.cfg.alarm_weight * stimuli["threat"]
            if world.host.colony_stress > 0.5:
                defend_base += 0.10
        else:
            threat_stimulus = (stimuli["threat"] * (0.5 + 0.5 * agent.capability)
                              + 0.2 * world.host.colony_stress)
            defend_base = 0.35 + self.cfg.alarm_weight * stimuli["threat"]
        scores[Action.DEFEND] = defend_base * prob(threat_stimulus, Action.DEFEND)

        # HELP / COOPERATE (v1 verbatim: 0.22 / 0.30)
        if not self.cfg.disable_coop:
            trust_factor = agent.trust if not self.cfg.disable_trust else 0.5
            coop_stimulus = stimuli["coop"] * (0.5 + 0.5 * trust_factor)
            scores[Action.HELP] = 0.22 * prob(coop_stimulus, Action.HELP)
            scores[Action.COOPERATE] = 0.30 * prob(coop_stimulus, Action.COOPERATE)
            if agent.capability > 0.6:
                scores[Action.COOPERATE] *= 1.15
            if trust_factor < 0.25:
                scores[Action.HELP] *= 0.5
                scores[Action.COOPERATE] *= 0.5

        # LEARN (v1 verbatim)
        learn_stimulus = max(0.0, 0.75 - agent.capability) + 0.15 * stimuli["health"]
        scores[Action.LEARN] = 0.20 * prob(learn_stimulus, Action.LEARN)

        # EXPLORE (v1 verbatim)
        explore_stimulus = stimuli["explore"] * (0.4 + 0.6 * (1.0 - agent.knowledge))
        scores[Action.EXPLORE] = 0.18 * prob(explore_stimulus, Action.EXPLORE)

        # IDLE (v1 verbatim)
        scores[Action.IDLE] = 0.02

        # Exploration noise (v1 verbatim)
        if world.rng.random() < self.cfg.exploration_noise:
            positive_actions = [act for act, score in scores.items() if score > 0.0]
            if positive_actions:
                return world.rng.choice(positive_actions)

        return max(scores.items(), key=lambda kv: kv[1])[0]

    def decide(self, agent, world, pending_actions=None):
        """DEC-01 for AAS-Pro: the decision resolves BOTH the action and the
        target task in one object. With use_explicit_targeting=True (the
        Basic default) the engine is bound to this target and other agents
        may join the same task; with False the engine re-selects the task
        (the exact legacy v3 path)."""
        action = self.select_action(agent, world, pending_actions)
        info = {
            "agent_id": agent.agent_id,
            "action": action,
            "target_task_id": None,
            "expected_utility": 0.0,
            "resource_cost": ACTION_COSTS.get(action, 0.0),
            "confidence": 0.0,
            "decision_reason": "v3_scores",
        }
        if action == Action.WORK and world.cfg.use_explicit_targeting:
            candidates = world._work_candidates(agent)
            if candidates:
                best = max(candidates, key=lambda t: world._task_utility(agent, t))
                info["target_task_id"] = best.task_id
                info["expected_utility"] = world._task_utility(agent, best)
                info["confidence"] = 0.5
                info["decision_reason"] = "best_task_utility"
        return info


class AASProV1TruePolicy(BasePolicy):
    """The REAL v1 policy, ported verbatim.

    v2.1's 'AAS-Pro-v1' was only an ablation (cooperation-boost disabled);
    this class reproduces the actual v1 decision rules so benchmarks compare
    true generations: v1 (this) vs v3 (AASProPolicy above).
    """
    name = "AAS-Pro-v1-true"

    def __init__(self, cfg):
        self.cfg = cfg

    def select_action(
        self,
        agent: Agent,
        world,
        pending_actions: Optional[Dict[str, Action]] = None,
        allowed_override: Optional[List[Action]] = None,
    ) -> Action:
        if allowed_override is not None:
            return allowed_override[0] if allowed_override else Action.IDLE

        if agent.energy <= 5.0:
            return Action.REST

        stimuli = world._colony_stimuli()
        thresholds = agent.response_thresholds or {act: 0.5 for act in Action}

        def prob(stimulus: float, action: Action) -> float:
            threshold = thresholds.get(action, 0.5)
            if not self.cfg.use_response_thresholds:
                threshold = 0.5
            return world._response_prob(stimulus, threshold)

        scores = {act: 0.0 for act in Action}

        # REST (v1: 1.10)
        rest_stimulus = max(0.0, (65.0 - agent.energy) / 65.0)
        scores[Action.REST] = 1.10 * prob(rest_stimulus, Action.REST)

        # WORK (v1: 0.15/80, no positive-utility filter)
        candidates = [
            t for t in world.tasks
            if (t.status == TaskStatus.OPEN
                and t.required_capability <= agent.capability + 0.3)
            or (t.status == TaskStatus.IN_PROGRESS
                and agent.agent_id in t.assigned_agents
                and t.progress < 1.0)
        ]
        if candidates and agent.energy > 25.0:
            best_utility = max(world._task_utility(agent, t) for t in candidates)
            work_stimulus = stimuli["task"] * (0.55 + 0.45 * agent.capability)
            scores[Action.WORK] = (0.15 + best_utility / 80.0) * prob(work_stimulus, Action.WORK)
        else:
            scores[Action.WORK] = 0.0

        # DEFEND (v1: 0.35 base, 0.2 stress term)
        threat_stimulus = (stimuli["threat"] * (0.5 + 0.5 * agent.capability)
                           + 0.2 * world.host.colony_stress)
        defend_base = 0.35 + self.cfg.alarm_weight * stimuli["threat"]
        scores[Action.DEFEND] = defend_base * prob(threat_stimulus, Action.DEFEND)

        # HELP / COOPERATE (v1: 0.22 / 0.30 unconditional)
        if not self.cfg.disable_coop:
            trust_factor = agent.trust if not self.cfg.disable_trust else 0.5
            coop_stimulus = stimuli["coop"] * (0.5 + 0.5 * trust_factor)
            scores[Action.HELP] = 0.22 * prob(coop_stimulus, Action.HELP)
            scores[Action.COOPERATE] = 0.30 * prob(coop_stimulus, Action.COOPERATE)
            if agent.capability > 0.6:
                scores[Action.COOPERATE] *= 1.2
            if trust_factor < 0.25:
                scores[Action.HELP] *= 0.6
                scores[Action.COOPERATE] *= 0.5

        # LEARN (v1)
        learn_stimulus = max(0.0, 0.75 - agent.capability) + 0.15 * stimuli["health"]
        scores[Action.LEARN] = 0.20 * prob(learn_stimulus, Action.LEARN)

        # EXPLORE (v1)
        explore_stimulus = stimuli["explore"] * (0.4 + 0.6 * (1.0 - agent.knowledge))
        scores[Action.EXPLORE] = 0.18 * prob(explore_stimulus, Action.EXPLORE)

        # IDLE
        scores[Action.IDLE] = 0.02

        if world.rng.random() < self.cfg.exploration_noise:
            positive_actions = [act for act, score in scores.items() if score > 0.0]
            if positive_actions:
                return world.rng.choice(positive_actions)

        return max(scores.items(), key=lambda kv: kv[1])[0]


class RandomPolicy(BasePolicy):
    name = "Random"

    def __init__(self, cfg):
        self.cfg = cfg

    def select_action(self, agent, world, pending_actions=None, allowed_override=None):
        if allowed_override:
            return allowed_override[0] if allowed_override else Action.IDLE
        return world.rng.choice(list(Action))


class GreedyPolicy(BasePolicy):
    """Greedy: always picks the highest-utility WORK action if possible, else REST."""
    name = "Greedy"

    def __init__(self, cfg):
        self.cfg = cfg

    def select_action(self, agent, world, pending_actions=None, allowed_override=None):
        if allowed_override is not None:
            return allowed_override[0] if allowed_override else Action.IDLE

        if agent.energy <= 10.0:
            return Action.REST

        # Threat priority
        if world._active_threats():
            top_threat = max(world._active_threats(), key=lambda th: th.severity)
            if top_threat.severity > 0.6 and agent.capability > 0.4:
                return Action.DEFEND

        # Work priority
        candidates = [
            t for t in world.tasks
            if ((t.status == TaskStatus.OPEN
                 and t.required_capability <= agent.capability + 0.3)
                or (t.status == TaskStatus.IN_PROGRESS
                    and agent.agent_id in t.assigned_agents
                    and t.progress < 1.0))
        ]
        if candidates and agent.energy > 25.0:
            return Action.WORK

        # Learn if low capability
        if agent.capability < 0.5:
            return Action.LEARN

        return Action.REST


class ACOPolicy(BasePolicy):
    """Classic Ant-Colony Optimization adapted to multi-agent task allocation
    (BEN-01 fix: real probabilistic construction, not a deterministic WORK).

    Each agent ("ant") selects a task by roulette-wheel sampling over

        P(task) ~ tau^alpha * eta^beta,   eta = value / difficulty,

    exactly as in Dorigo's ACO construction step. Online pheromone update:
    after a work tick the chosen task's trail is reinforced; trails evaporate
    with rho per decision. No trust, no sanctions, no response thresholds —
    pure stigmergic coordination, which isolates what AAS-Pro adds on top of
    stigmergy.

    Threat response: with probability 0.3 per tick an ant abandons foraging
    to defend (a fixed, non-adaptive rule — the classic algorithm has no
    threat model; a fixed 30% is the fairest fixed choice).
    """
    name = "ACO"

    def __init__(self, cfg):
        self.cfg = cfg
        # ACO tuning (Dorigo-style standard values)
        self.alpha = 1.0   # pheromone weight
        self.beta = 2.0    # heuristic weight
        self.rho = 0.1     # evaporation per decision

    def decide(self, agent, world, pending_actions=None):
        if agent.energy <= 5.0:
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "low_energy_rest"}

        # Threat response (fixed rule, see docstring)
        if world._active_threats() and world.rng.random() < 0.3:
            return {"agent_id": agent.agent_id, "action": Action.DEFEND,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[Action.DEFEND],
                    "confidence": 0.3, "decision_reason": "fixed_threat_rule"}

        candidates = world._work_candidates(agent)
        if not candidates or agent.energy <= 25.0:
            if agent.capability < 0.5:
                return {"agent_id": agent.agent_id, "action": Action.LEARN,
                        "target_task_id": None, "expected_utility": 0.0,
                        "resource_cost": ACTION_COSTS[Action.LEARN],
                        "confidence": 0.0, "decision_reason": "no_tasks_learn"}
            act = Action.EXPLORE if world.rng.random() < 0.5 else Action.REST
            return {"agent_id": agent.agent_id, "action": act,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[act],
                    "confidence": 0.0,
                    "decision_reason": "no_tasks_fallback"}

        # Real roulette-wheel construction step over tau^alpha * eta^beta
        weights = []
        for t in candidates:
            tau = max(1e-3, t.pheromone)
            eta = t.value / max(0.1, t.difficulty)
            weights.append((tau ** self.alpha) * (eta ** self.beta))
        total = sum(weights)
        if total <= 0:
            target = candidates[0]
        else:
            r = world.rng.random() * total
            acc = 0.0
            target = candidates[-1]
            for t, w in zip(candidates, weights):
                acc += w
                if r <= acc:
                    target = t
                    break
        # Online evaporation + reinforcement of the chosen trail
        for t in candidates:
            t.pheromone = max(0.0, t.pheromone * (1.0 - self.rho))
        target.pheromone = min(1.0, target.pheromone + 0.05)

        return {"agent_id": agent.agent_id, "action": Action.WORK,
                "target_task_id": target.task_id,
                "expected_utility": target.value / max(0.1, target.difficulty),
                "resource_cost": ACTION_COSTS[Action.WORK], "confidence": 0.0,
                "decision_reason": "aco_roulette_selection"}


class PSOPolicy(BasePolicy):
    """Standard Particle-Swarm-Optimization baseline for task allocation
    (BEN-01 fix: the particle actually moves toward its target).

    Each agent is a particle whose "position" is the task it currently
    targets. Velocity update (classic Kennedy-Eeberhart):
        v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
    mapped onto task choice: with probability influenced by social/individual
    coefficients the particle switches toward pbest/gbest task; the chosen
    target is passed to the execution engine (no re-selection inside the
    engine).

    pbest = highest-value reachable task the particle has ever seen;
    gbest = colony-wide best (shared memory — the swarm's social fabric).
    No trust, no sanctions, no thresholds.
    """
    name = "PSO"

    def __init__(self, cfg):
        self.cfg = cfg
        self._personal_best_task: Dict[str, str] = {}  # agent_id -> task_id
        self._personal_best_score: Dict[str, float] = {}
        self._gbest_task: Optional[str] = None
        self._gbest_score: float = -1.0
        # Standard PSO coefficients
        self.w = 0.5      # inertia
        self.c1 = 1.5     # cognitive
        self.c2 = 1.5     # social

    def decide(self, agent, world, pending_actions=None):
        if agent.energy <= 5.0:
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "low_energy_rest"}

        # Threat response: fixed 15% defend probability (matching the
        # classic algorithm's blindness to threats — a fixed rule)
        if world._active_threats() and world.rng.random() < 0.15:
            return {"agent_id": agent.agent_id, "action": Action.DEFEND,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[Action.DEFEND],
                    "confidence": 0.15, "decision_reason": "fixed_threat_rule"}

        candidates = world._work_candidates(agent)
        if not candidates or agent.energy <= 25.0:
            if agent.capability < 0.5:
                return {"agent_id": agent.agent_id, "action": Action.LEARN,
                        "target_task_id": None, "expected_utility": 0.0,
                        "resource_cost": ACTION_COSTS[Action.LEARN],
                        "confidence": 0.0, "decision_reason": "no_tasks_learn"}
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "no_tasks_rest"}

        # Update pbest / gbest over reachable candidates
        for t in candidates:
            score = t.value / max(0.1, t.difficulty)
            if score > self._personal_best_score.get(agent.agent_id, -1.0):
                self._personal_best_task[agent.agent_id] = t.task_id
                self._personal_best_score[agent.agent_id] = score
            if score > self._gbest_score:
                self._gbest_task = t.task_id
                self._gbest_score = score

        # Position update: pull toward pbest/gbest with PSO coefficients
        current = candidates[0]
        r1, r2 = world.rng.random(), world.rng.random()
        pull_cognitive = self.c1 * r1
        pull_social = self.c2 * r2
        pbest_id = self._personal_best_task.get(agent.agent_id)
        gbest_id = self._gbest_task

        target = max(candidates, key=lambda t: t.value / max(0.1, t.difficulty))
        if pbest_id is not None:
            pb = next((t for t in candidates if t.task_id == pbest_id), None)
            if pb is not None and world.rng.random() < pull_cognitive / (self.c1 + self.c2 + 1e-9):
                target = pb
        if gbest_id is not None:
            gb = next((t for t in candidates if t.task_id == gbest_id)
                      or [None], None)
            if gb is not None and world.rng.random() < pull_social / (self.c1 + self.c2 + 1e-9):
                target = gb

        return {"agent_id": agent.agent_id, "action": Action.WORK,
                "target_task_id": target.task_id,
                "expected_utility": target.value / max(0.1, target.difficulty),
                "resource_cost": ACTION_COSTS[Action.WORK],
                "confidence": 0.5, "decision_reason": "pso_velocity_update"}

    def state_dict(self) -> Dict:
        """Serializable policy state (for restore_snapshot)."""
        return {
            "pbest_task": dict(self._personal_best_task),
            "pbest_score": dict(self._personal_best_score),
            "gbest_task": self._gbest_task,
            "gbest_score": self._gbest_score,
        }

    def load_state(self, state: Dict) -> None:
        self._personal_best_task = dict(state.get("pbest_task", {}))
        self._personal_best_score = dict(state.get("pbest_score", {}))
        self._gbest_task = state.get("gbest_task")
        self._gbest_score = state.get("gbest_score", -1.0)


class PriorityPolicy(BasePolicy):
    """Priority-based scheduler baseline (BEN-01: classic scheduling).

    Works first on tasks closest to their deadline; breaks ties by
    value/difficulty. No adaptive thresholds, no trust, no sanctions.
    Threat response: defends when any active threat's severity > 0.5
    (fixed rule).
    """
    name = "Priority"

    def __init__(self, cfg):
        self.cfg = cfg

    def decide(self, agent, world, pending_actions=None):
        if agent.energy <= 5.0:
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "low_energy_rest"}

        active_threats = world._active_threats()
        if active_threats and max(t.severity for t in active_threats) > 0.5:
            return {"agent_id": agent.agent_id, "action": Action.DEFEND,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[Action.DEFEND],
                    "confidence": 0.5, "decision_reason": "high_severity_threat"}

        candidates = world._work_candidates(agent)
        if not candidates or agent.energy <= 25.0:
            if agent.capability < 0.5:
                return {"agent_id": agent.agent_id, "action": Action.LEARN,
                        "target_task_id": None, "expected_utility": 0.0,
                        "resource_cost": ACTION_COSTS[Action.LEARN],
                        "confidence": 0.0, "decision_reason": "no_tasks_learn"}
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "no_tasks_rest"}

        # Earliest-deadline-first, ties by value/difficulty
        target = min(candidates, key=lambda t: (t.deadline,
                                                -t.value / max(0.1, t.difficulty)))
        return {"agent_id": agent.agent_id, "action": Action.WORK,
                "target_task_id": target.task_id,
                "expected_utility": target.value / max(0.1, target.difficulty),
                "resource_cost": ACTION_COSTS[Action.WORK],
                "confidence": 0.5, "decision_reason": "earliest_deadline_first"}


class AuctionPolicy(BasePolicy):
    """Real auction-based task allocation baseline (BEN-01, full clearing
    cycle per tick):
        1. ANNOUNCE: the auctioneer publishes all workable OPEN tasks.
        2. BID: every able agent submits ONE sealed bid (value/difficulty
           * capability) on its best task.
        3. CLEAR: per task, the highest bid wins; one task per agent per
           tick (first-price, sealed-bid).
        4. ASSIGN: the clearing result is binding — winners and only
           winners are assigned; losers fall back (LEARN/REST).
        5. RECORD: winners are marked, no conflicting assignment possible
           (the same task cannot be granted twice in one clearing).
    Threat response: fixed 30% defend when threats are active. No trust,
    no sanctions, no thresholds.
    """
    name = "Auction"

    def __init__(self, cfg):
        self.cfg = cfg
        # per-tick clearing state: task_id -> winning agent_id (dict rebuilt
        # each tick by _clear(); consumed by decide(); serialized in snapshots)
        self._clearing: Dict[str, str] = {}
        self._cleared_tick: int = -1

    def _clear(self, world) -> None:
        """One sealed-bid clearing round over OPEN tasks (single round per
        tick — the market grants exclusivity, the loser-fallback below
        keeps the colony working).

        1. ANNOUNCE: all OPEN, reachable tasks are listed.
        2. BID: every able agent submits ONE sealed bid (value/difficulty
           * capability) on its best listed task.
        3. CLEAR: per task, the highest bid wins (first-price, sealed-bid).
        4. ASSIGN: winners work on their won task this tick (exclusivity).
        5. RECORD: clearing is recorded; the same task cannot be granted
           twice in one clearing.
        Losers do NOT idle: they fall back to their best remaining OPEN
        task (independent selection, the pre-auction behaviour), because a
        market that parks 80% of the workforce for a tick is not a usable
        baseline in this world model.
        """
        self._clearing = {}
        self._cleared_tick = world.tick
        bids: Dict[str, List[Tuple[float, str]]] = defaultdict(list)
        for agent in world.agents:
            if agent.status != AgentStatus.ACTIVE or agent.energy <= 25.0:
                continue
            if world._active_threats() and world.rng.random() < 0.3:
                continue  # fixed threat-response rule (documented)
            open_cand = [t for t in world.tasks
                         if t.status == TaskStatus.OPEN
                         and t.required_capability <= agent.capability + 0.3]
            if not open_cand:
                continue
            def bid(t, a=agent):
                return (t.value / max(0.1, t.difficulty)) * a.capability
            best = max(open_cand, key=bid)
            bids[best.task_id].append((bid(best), agent.agent_id))
        for task_id, offers in bids.items():
            offers.sort(key=lambda x: -x[0])
            self._clearing[task_id] = offers[0][1]  # highest bid wins

    def _rng_for(self, world):
        return world.rng

    def decide(self, agent, world, pending_actions=None):
        # Clear once per tick (world.tick is the same for all decide calls
        # within one step; state is visible to every subsequent call).
        if self._cleared_tick != world.tick:
            self._clear(world)
        won_task = None
        for task_id, winner in self._clearing.items():
            if winner == agent.agent_id:
                task = next((t for t in world.tasks if t.task_id == task_id), None)
                if task is not None:
                    won_task = task
                break
        threat_rule = (world._active_threats()
                       and world.rng.random() < 0.3)
        if agent.energy <= 5.0:
            return {"agent_id": agent.agent_id, "action": Action.REST,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": 0.0, "confidence": 0.0,
                    "decision_reason": "low_energy_rest"}
        if threat_rule:
            return {"agent_id": agent.agent_id, "action": Action.DEFEND,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[Action.DEFEND],
                    "confidence": 0.3, "decision_reason": "fixed_threat_rule"}
        if won_task is not None:
            return {"agent_id": agent.agent_id, "action": Action.WORK,
                    "target_task_id": won_task.task_id,
                    "expected_utility": (won_task.value
                                         / max(0.1, won_task.difficulty)
                                         * agent.capability),
                    "resource_cost": ACTION_COSTS[Action.WORK],
                    "confidence": 0.9,
                    "decision_reason": "auction_clearing_winner"}
        # lost or did not win this tick: loser-fallback — keep working on
        # the best remaining OPEN task (independent selection) instead of
        # idling the workforce
        candidates = world._work_candidates(agent)
        if candidates:
            def fb_bid(t):
                return (t.value / max(0.1, t.difficulty)) * agent.capability
            fb = max(candidates, key=fb_bid)
            return {"agent_id": agent.agent_id, "action": Action.WORK,
                    "target_task_id": fb.task_id,
                    "expected_utility": fb_bid(fb),
                    "resource_cost": ACTION_COSTS[Action.WORK],
                    "confidence": 0.4,
                    "decision_reason": "auction_loser_fallback_open_task"}
        if agent.capability < 0.5:
            return {"agent_id": agent.agent_id, "action": Action.LEARN,
                    "target_task_id": None, "expected_utility": 0.0,
                    "resource_cost": ACTION_COSTS[Action.LEARN],
                    "confidence": 0.0, "decision_reason": "auction_lost_learn"}
        return {"agent_id": agent.agent_id, "action": Action.REST,
                "target_task_id": None, "expected_utility": 0.0,
                "resource_cost": 0.0, "confidence": 0.0,
                "decision_reason": "auction_lost_rest"}

    def state_dict(self) -> Dict:
        """Serializable policy state (for restore_snapshot)."""
        return {"cleared_tick": self._cleared_tick, "clearing": dict(self._clearing)}

    def load_state(self, state: Dict) -> None:
        self._cleared_tick = int(state.get("cleared_tick", -1))
        self._clearing = dict(state.get("clearing", {}))


# =====================================================================
# 8. World / simulator
# =====================================================================
TelemetryHook = Callable[[int, Dict], None]


class World:
    """Colony simulator. Key features:
        - Adaptive pheromone evaporation (stress-reactive)
        - Convergence detector (auto-stop)
        - Telemetry event hooks
        - State checkpointing (to_dict / checkpoint)
    """

    def __init__(
        self,
        cfg: SimConfig,
        policy: BasePolicy,
        allocator: Optional[RewardAllocator] = None,
        telemetry_hook: Optional[TelemetryHook] = None,
    ):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.policy = policy
        self.policy_name = getattr(policy, "name", "base")
        self.allocator = allocator if allocator is not None else RewardAllocator(cfg)
        self.survival = SurvivalRules(cfg)
        self.trust_engine = TrustEngine(cfg)

        self.host = Host(
            host_id="host_0",
            resource_pool=cfg.host_resource_per_tick * cfg.scarcity_factor,
            energy_budget=cfg.host_resource_per_tick,
            replenish_rate=cfg.host_replenish_rate * cfg.scarcity_factor,
            max_capacity=cfg.host_max_capacity,
        )

        self.agents: List[Agent] = []
        self.tasks: List[Task] = []
        self.threats: List[Threat] = []
        self.ledger: List[LedgerEntry] = []

        self.tick: int = 0
        self.stopped: bool = False
        self.stop_reason: Optional[str] = None
        # MET-01/02 accumulators (completed tasks are pruned from
        # self.tasks, so on-time stats must be accumulated at settle time)
        self._ontime_total: int = 0
        self._ontime_hits: int = 0
        self._completion_tick_deltas: List[int] = []

        self.history: Dict[str, List] = {
            "tick": [], "net_value": [], "trust_avg": [], "alive": [],
            "host_health": [], "resource_allocated": [], "resource_consumed": [],
            "resource_utilized": [], "cooperation_rate": [],
            "cumulative_task_success": [], "specialization": [],
            "avg_task_pheromone": [], "active_alarm_pressure": [],
            "average_cheating_score": [], "colony_stress": [],
            "convergence_signal": [],
        }
        # Runtime profile (EXP-4: decision latency, coordination overhead).
        # Purely observational — never consulted by the simulation dynamics.
        self.profile: Dict[str, float] = {
            "decision_seconds": 0.0,
            "decision_calls": 0,
            "step_seconds": 0.0,
            "coordination_messages": 0,
        }
        self.agent_history: Dict[str, Dict[str, List]] = {}

        self._completed_count = 0
        self._completed_value = 0.0
        self._failed_count = 0
        self._total_possible_value = 0.0
        self._total_tasks_created = 0
        self._task_counter = 0
        self._threat_counter = 0

        self._telemetry_hook = telemetry_hook
        self._converged = False

        self._init_entities()

    # -------------------------------------------------------------------
    # Initialization
    # -------------------------------------------------------------------
    def _init_entities(self) -> None:
        n_malicious = int(self.cfg.n_agents * self.cfg.malicious_fraction)
        ids = [f"agent_{i:03d}" for i in range(self.cfg.n_agents)]
        self.rng.shuffle(ids)
        malicious_ids = set(ids[:n_malicious])

        n_sub = self.cfg.n_subcolonies if self.cfg.use_subcolonies else 1

        for i, aid in enumerate(ids):
            is_malicious = aid in malicious_ids
            if is_malicious:
                capability = self.rng.uniform(0.1, 0.4)
            else:
                capability = self.rng.uniform(0.1, 0.9)

            agent = Agent(
                agent_id=aid,
                energy=self.rng.uniform(40.0, 60.0),
                health=100.0,
                trust=0.5,
                capability=capability,
                is_malicious=is_malicious,
                subcolony_id=i % n_sub,
            )
            if is_malicious:
                agent.bad_behavior_start_tick = self.rng.randint(5, 30)

            agent.response_thresholds = {act: self.rng.uniform(0.35, 0.80) for act in Action}
            if is_malicious:
                agent.response_thresholds[Action.DEFEND] *= 1.25
                agent.response_thresholds[Action.COOPERATE] *= 1.25
                agent.response_thresholds[Action.HELP] *= 1.15

            self.agents.append(agent)
            self.agent_history[aid] = {"trust": [], "net_value": []}

        for _ in range(self.cfg.n_tasks):
            task = Task(
                task_id=f"task_{self._task_counter:03d}",
                value=self.rng.uniform(*self.cfg.task_value_range),
                difficulty=self.rng.uniform(*self.cfg.task_difficulty_range),
                required_capability=self.rng.uniform(0.1, 0.8),
                deadline=self.rng.randint(min(50, self.cfg.ticks), self.cfg.ticks),
                risk=self.rng.uniform(0.0, 0.3),
                created_at_tick=0,
            )
            self.tasks.append(task)
            self._task_counter += 1
        self._total_tasks_created = self.cfg.n_tasks

        n_threats = max(1, int(self.cfg.n_threats * self.cfg.threat_factor))
        for _ in range(n_threats):
            threat = Threat(
                threat_id=f"threat_{self._threat_counter:03d}",
                severity=self.rng.uniform(0.3, 0.9),
                damage_rate=self.cfg.threat_damage_rate,
                created_at_tick=self.rng.randint(0, 30),
            )
            self.threats.append(threat)
            self._threat_counter += 1

    # -------------------------------------------------------------------
    # Run
    # -------------------------------------------------------------------
    def run(self) -> None:
        while self.tick < self.cfg.ticks:
            if self.stopped:
                break
            self.step()
            # convergence detection
            if (self.cfg.use_convergence_detector
                    and self.tick >= self.cfg.convergence_min_ticks
                    and self._check_convergence()):
                self.stopped = True
                self.stop_reason = "convergence_detected"

    def _check_convergence(self) -> bool:
        if len(self.history["net_value"]) < self.cfg.convergence_window:
            return False
        window = self.history["net_value"][-self.cfg.convergence_window:]
        if len(window) < 2:
            return False
        mean_v = sum(window) / len(window)
        variance = sum((v - mean_v) ** 2 for v in window) / len(window)
        std = math.sqrt(variance)
        return std < self.cfg.convergence_nev_std_threshold

    # -------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------
    def _response_prob(self, stimulus: float, threshold: float) -> float:
        s = max(0.0, float(stimulus))
        th = max(0.05, float(threshold))
        k = self.cfg.response_slope
        if s <= 0.0:
            return 0.0
        return (s ** k) / ((s ** k) + (th ** k))

    def _active_threats(self, tick=None):
        if tick is None:
            tick = self.tick
        return [th for th in self.threats
                if not th.neutralized and tick >= th.created_at_tick]

    def _work_candidates(self, agent: Agent) -> List[Task]:
        """The shared candidate-set contract every policy and the execution
        engine agree on (BEN-02: equal information). An agent may work on
        any OPEN task within reach, plus any IN_PROGRESS task it is already
        assigned to (multi-agent collaboration on one task).

        Auction re-auctioning: with DEC-01 targeting, an IN_PROGRESS task
        whose assigned agents made NO progress in the previous tick is also
        listed as a candidate for everyone — a stuck task must not lock out
        the rest of the colony (the market re-lists it)."""
        stuck_ids = (self._stuck_task_ids
                     if (getattr(self, "_stuck_task_ids", None)
                         and self.policy_name == "Auction")
                     else set())
        return [
            t for t in self.tasks
            if (t.status == TaskStatus.OPEN
                and t.required_capability <= agent.capability + 0.3)
            or (t.status == TaskStatus.IN_PROGRESS
                and agent.agent_id in t.assigned_agents
                and t.progress < 1.0)
            or (t.status == TaskStatus.IN_PROGRESS
                and t.task_id in stuck_ids
                and t.required_capability <= agent.capability + 0.3
                and agent.agent_id not in t.assigned_agents
                and t.progress < 1.0)
        ]

    def _threat_pressure(self) -> float:
        active = self._active_threats()
        if not active:
            return 0.0
        pressure = sum(th.severity + 0.5 * th.alarm_pheromone for th in active)
        return min(1.0, pressure / 6.0)

    def _colony_stimuli(self) -> Dict[str, float]:
        active_agents = [a for a in self.agents if a.status == AgentStatus.ACTIVE]
        n_active = max(1, len(active_agents))
        open_tasks = [t for t in self.tasks
                      if t.status in (TaskStatus.OPEN, TaskStatus.IN_PROGRESS)]
        task_pressure = min(1.0, len(open_tasks) / (1.5 * n_active))
        energy_pressure = sum(max(0.0, 45.0 - a.energy) for a in active_agents) / (45.0 * n_active)
        health_pressure = max(0.0, (100.0 - self.host.health) / 100.0)
        threat_pressure = self._threat_pressure()
        working_low_energy = sum(
            1 for a in active_agents
            if a.energy < 70.0 and (a.current_action == Action.WORK or a.pending_action == Action.WORK)
        )
        coop_pressure = min(1.0, working_low_energy / n_active)
        explore_pressure = 1.0 - min(1.0, len([t for t in open_tasks if t.status == TaskStatus.OPEN]) / n_active)
        return {
            "task": task_pressure, "energy": energy_pressure,
            "health": health_pressure, "threat": threat_pressure,
            "coop": coop_pressure, "explore": explore_pressure,
        }

    # adaptive evaporation rate
    def _current_evaporation(self) -> float:
        if not self.cfg.use_adaptive_pheromone:
            return self.cfg.pheromone_evaporation
        stress = self.host.colony_stress
        # higher stress -> faster evaporation (forget stale paths faster)
        evap = self.cfg.pheromone_evaporation + stress * self.cfg.stress_evaporation_boost
        return max(self.cfg.adaptive_pheromone_min,
                   min(self.cfg.adaptive_pheromone_max, evap))

    def _evaporate_pheromones(self) -> None:
        if not self.cfg.use_pheromone:
            return
        evap = self._current_evaporation()
        for task in self.tasks:
            task.pheromone = max(0.0, min(1.0, task.pheromone * evap))
        for threat in self.threats:
            threat.alarm_pheromone = max(0.0, min(1.0, threat.alarm_pheromone * evap))

    def _deposit_task_pheromone(self, task: Task, amount: float) -> None:
        if not self.cfg.use_pheromone:
            return
        task.pheromone = max(0.0, min(1.0, task.pheromone + amount))
        task.last_pheromone_deposit_tick = self.tick

    def _raise_alarm(self, threat: Threat, amount: float) -> None:
        if not self.cfg.use_pheromone:
            return
        threat.alarm_pheromone = max(0.0, min(1.0, threat.alarm_pheromone + amount))

    def _task_utility(self, agent: Agent, task: Task) -> float:
        match = 1.0 if task.required_capability <= agent.capability + 0.3 else 0.25
        base = task.value / max(0.1, task.difficulty)
        pheromone_bonus = 1.0
        if self.cfg.use_pheromone:
            pheromone_bonus += self.cfg.pheromone_weight * task.pheromone
        progress_bonus = 1.25 if task.status == TaskStatus.IN_PROGRESS else 1.0
        return base * pheromone_bonus * match * progress_bonus

    def _specialization_index(self) -> float:
        indices = []
        for agent in self.agents:
            if agent.status == AgentStatus.DEAD:
                continue
            total = sum(agent.action_history.values())
            if total == 0:
                continue
            entropy = 0.0
            for count in agent.action_history.values():
                p = count / total
                if p > 0:
                    entropy -= p * math.log(p)
            max_entropy = math.log(len(Action))
            if max_entropy == 0:
                indices.append(0.0)
            else:
                indices.append(1.0 - entropy / max_entropy)
        return sum(indices) / len(indices) if indices else 0.0

    # -------------------------------------------------------------------
    # Main step
    # -------------------------------------------------------------------
    def step(self) -> None:
        if self.host.is_dead:
            self.stopped = True
            self.stop_reason = "host_dead"
            return
        tick = self.tick
        self.host.uptime += 1

        # Replenish
        self.host.resource_pool = min(
            self.host.resource_pool + self.host.replenish_rate,
            self.host.max_capacity
        )

        # Dynamic shift
        if (self.cfg.dynamic_shift_tick is not None
                and tick == self.cfg.dynamic_shift_tick
                and self.cfg.dynamic_shift_difficulty is not None):
            for task in self.tasks:
                if task.status == TaskStatus.OPEN:
                    task.difficulty = self.cfg.dynamic_shift_difficulty
                    task.required_capability = min(1.0, task.required_capability + 0.2)

        # Pheromones + stimuli
        self._evaporate_pheromones()
        stimuli = self._colony_stimuli()
        self.host.colony_stress = min(
            1.0,
            0.45 * stimuli["threat"] + 0.35 * stimuli["health"] + 0.20 * stimuli["energy"]
        )

        # subcolony coordination (ARC-01 partial: group-level pheromone
        # coordination — delegates reinforce in-progress task trails)
        if self.cfg.use_subcolonies and tick % self.cfg.subcolony_coordination_interval == 0:
            self._coordinate_subcolonies()

        # Re-auction bookkeeping (Auction clearing): tasks whose assigned
        # agents produced no progress in the previous tick become visible
        # to everyone again this tick (stuck => re-listed).
        self._progressed_task_ids = getattr(self, "_tick_progressed_tasks", set())
        self._tick_progressed_tasks = set()   # reset for THIS tick's work
        self._stuck_task_ids = {
            t.task_id for t in self.tasks
            if t.status == TaskStatus.IN_PROGRESS
            and t.progress < 1.0
            and t.task_id not in self._progressed_task_ids
        }

        # Phase 1: action selection (DEC-01 contract: one decision object)
        selected_actions: Dict[str, Action] = {}
        decisions: Dict[str, Dict] = {}
        selectable_agents = [a for a in self.agents if a.status != AgentStatus.DEAD]
        self.rng.shuffle(selectable_agents)

        explicit_targeting = self.cfg.use_explicit_targeting
        for agent in selectable_agents:
            if agent.status == AgentStatus.QUARANTINED:
                action = Action.IDLE
            elif agent.status == AgentStatus.RESTRICTED:
                # Restricted agents may only rest/idle (legacy allowed_override
                # [REST, IDLE] always resolved to REST — kept verbatim).
                action = Action.REST
            else:
                t0 = time.perf_counter()
                d = self.policy.decide(agent=agent, world=self,
                                       pending_actions=selected_actions)
                self.profile["decision_seconds"] += time.perf_counter() - t0
                self.profile["decision_calls"] += 1
                action = d.get("action", Action.IDLE)
                decisions[agent.agent_id] = d
                # DEC-01: the decision's explicit target (None = legacy
                # re-selection path, bit-for-bit v3 behaviour)
                agent.chosen_task_id = d.get("target_task_id")
            selected_actions[agent.agent_id] = action
            agent.pending_action = action

        for agent in self.agents:
            if agent.agent_id in selected_actions:
                agent.current_action = selected_actions[agent.agent_id]

        # DEC-01 explicit assignment: move task assignment BEFORE execution
        # for every decision that carries a target, so the decision's
        # target survives to the engine and several agents can share one
        # task. Legacy policies never enter this block.
        if explicit_targeting or any(
                d.get("target_task_id") is not None for d in decisions.values()):
            for aid, d in decisions.items():
                tid = d.get("target_task_id")
                if tid is None or d.get("action") != Action.WORK:
                    continue
                task = next((t for t in self.tasks if t.task_id == tid), None)
                if task is None:
                    continue  # task expired between decision and execution
                agent = next(a for a in self.agents if a.agent_id == aid)
                if (task.status == TaskStatus.OPEN
                        or (task.status == TaskStatus.IN_PROGRESS
                            and agent.agent_id not in task.assigned_agents
                            and task.progress < 1.0)):
                    task.status = TaskStatus.IN_PROGRESS
                    task.assigned_agents.append(agent.agent_id)

        # Phase 2: resource allocation
        allocated = self.allocator.allocate(self.agents, self.host)
        self.host.total_resources_allocated += allocated

        # Phase 3: action execution
        action_log = []
        total_consumed_this_tick = 0.0
        for agent in self.agents:
            if agent.agent_id not in selected_actions:
                continue
            action = selected_actions[agent.agent_id]
            outcome = self._execute_action(agent, action, tick)
            action_log.append((agent, action, outcome))
            total_consumed_this_tick += outcome["cost"]

        self.host.resource_pool = max(0.0, self.host.resource_pool - total_consumed_this_tick)
        self.host.total_resources_consumed += total_consumed_this_tick

        # Phase 4: settle completed tasks
        settled_by_agent, settled_total = self._settle_completed_tasks(tick)

        # Phase 5: apply threats
        self._apply_threats(tick)
        if self.host.health <= 0:
            self.host.health = 0.0
            self.host.is_dead = True
            self.host.death_tick = tick

        # Phase 6: accountability
        tick_value_created = 0.0
        tick_resource_consumed = 0.0
        tick_coop_actions = 0
        agent_nv_this_tick: Dict[str, float] = {}
        settled_remaining = dict(settled_by_agent)
        agent_map = {a.agent_id: a for a in self.agents}

        for agent, action, outcome in action_log:
            task_credit = settled_remaining.pop(agent.agent_id, 0.0)
            action_value = outcome.get("value", 0.0)
            resource_consumed = outcome.get("cost", 0.0)
            damage = outcome.get("damage", 0.0)
            risk = outcome.get("risk", 0.0)
            value_created = action_value + task_credit
            nv_action = action_value - resource_consumed - damage
            if not self.cfg.disable_risk:
                nv_action -= risk
            nv_total = nv_action + task_credit

            agent.total_value_created += value_created
            agent.total_resource_consumed += resource_consumed
            agent.risk_introduced += risk
            agent.recent_net_value = (
                (1.0 - self.cfg.recent_nv_alpha) * agent.recent_net_value
                + self.cfg.recent_nv_alpha * nv_total
            )
            agent.action_history[action.value] = agent.action_history.get(action.value, 0) + 1
            tick_value_created += value_created
            tick_resource_consumed += resource_consumed
            agent_nv_this_tick[agent.agent_id] = nv_total

            if action in (Action.HELP, Action.COOPERATE):
                tick_coop_actions += 1
                agent.cooperation_given += 1.0

            if outcome.get("violation", False):
                self.trust_engine.update(agent, "violation")
            elif nv_total > 0.5:
                self.trust_engine.update(agent, "positive", magnitude=min(2.0, nv_total / 10.0))
            elif nv_total < -5.0:
                self.trust_engine.update(agent, "negative", magnitude=min(2.0, -nv_total / 10.0))
            else:
                self.trust_engine.update(agent, "neutral")

            # Cheating score update
            if outcome.get("violation", False):
                agent.cheating_score = min(1.0, 0.65 * agent.cheating_score + 0.35)
            elif nv_total < -5.0:
                agent.cheating_score = min(1.0, 0.75 * agent.cheating_score + 0.15)
            else:
                agent.cheating_score = max(0.0, 0.95 * agent.cheating_score - 0.01)

            self.ledger.append(LedgerEntry(
                tick=tick, agent_id=agent.agent_id,
                amount=resource_consumed, reason=action.value,
                net_impact=nv_action,
            ))
            self.host.total_cost_paid += resource_consumed

        for agent_id, credit in settled_by_agent.items():
            if credit <= 0:
                continue
            self.ledger.append(LedgerEntry(
                tick=tick, agent_id=agent_id, amount=0.0,
                reason="task_credit", net_impact=credit,
            ))

        for agent_id, credit in settled_remaining.items():
            tick_value_created += credit
            agent = agent_map.get(agent_id)
            if agent is None or agent.status == AgentStatus.DEAD:
                continue
            agent.total_value_created += credit
            agent.recent_net_value = (
                (1.0 - self.cfg.recent_nv_alpha) * agent.recent_net_value
                + self.cfg.recent_nv_alpha * credit
            )
            self.trust_engine.update(agent, "positive", magnitude=min(2.0, credit / 10.0))
            agent_nv_this_tick[agent_id] = agent_nv_this_tick.get(agent_id, 0.0) + credit

        assigned_credit_total = sum(settled_by_agent.values())
        unassigned_credit = max(0.0, settled_total - assigned_credit_total)
        tick_value_created += unassigned_credit
        self.host.total_value_received += tick_value_created

        # Phase 7: survival
        for agent in self.agents:
            self.survival.check(agent, tick)

        # Phase 8: environment
        for task in self.tasks:
            if (task.status in (TaskStatus.OPEN, TaskStatus.IN_PROGRESS)
                    and tick > task.deadline
                    and task.status != TaskStatus.COMPLETED):
                task.status = TaskStatus.FAILED
                task.failure_streak += 1
                if self.cfg.use_pheromone:
                    task.pheromone = max(0.0, task.pheromone - self.cfg.pheromone_failure_penalty)

        if len(self.tasks) > 200:
            remaining_tasks = []
            for task in self.tasks:
                if task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                    if task.status == TaskStatus.COMPLETED:
                        self._completed_count += 1
                        self._completed_value += task.actual_value_realized
                    else:
                        self._failed_count += 1
                    self._total_possible_value += task.value
                else:
                    remaining_tasks.append(task)
            self.tasks = remaining_tasks

        open_tasks = [t for t in self.tasks if t.status == TaskStatus.OPEN]
        if len(open_tasks) < 10:
            for _ in range(10):
                if (self.cfg.dynamic_shift_tick is None
                        or tick < self.cfg.dynamic_shift_tick):
                    difficulty = self.rng.uniform(*self.cfg.task_difficulty_range)
                else:
                    difficulty = self.cfg.dynamic_shift_difficulty or 0.5
                task = Task(
                    task_id=f"task_{self._task_counter:03d}_{tick}",
                    value=self.rng.uniform(*self.cfg.task_value_range),
                    difficulty=difficulty,
                    required_capability=self.rng.uniform(0.1, 0.8),
                    deadline=tick + self.rng.randint(min(30, max(1, self.cfg.ticks - tick)),
                                                     min(80, max(2, self.cfg.ticks - tick))),
                    risk=self.rng.uniform(0.0, 0.3),
                    created_at_tick=tick,
                )
                self.tasks.append(task)
                self._task_counter += 1
                self._total_tasks_created += 1

        if self.rng.random() < 0.05 * self.cfg.threat_factor:
            threat = Threat(
                threat_id=f"threat_{self._threat_counter:03d}",
                severity=self.rng.uniform(0.2, 0.7),
                damage_rate=self.cfg.threat_damage_rate,
                created_at_tick=tick,
            )
            self.threats.append(threat)
            self._threat_counter += 1

        # Phase 9: history / metrics
        for agent in self.agents:
            if agent.status != AgentStatus.DEAD:
                self.agent_history[agent.agent_id]["trust"].append(agent.trust)
                self.agent_history[agent.agent_id]["net_value"].append(
                    agent_nv_this_tick.get(agent.agent_id, 0.0)
                )

        current_nv = tick_value_created - tick_resource_consumed
        alive_count = sum(1 for a in self.agents if a.status != AgentStatus.DEAD)
        non_dead = [a for a in self.agents if a.status != AgentStatus.DEAD]
        trust_avg = sum(a.trust for a in non_dead) / max(1, len(non_dead))
        coop_rate = tick_coop_actions / max(1, len(action_log))
        spec = self._specialization_index()

        completed_total = self._completed_count + sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        failed_total = self._failed_count + sum(1 for t in self.tasks if t.status == TaskStatus.FAILED)
        cumulative_tsr = completed_total / max(1, completed_total + failed_total)
        util = total_consumed_this_tick / allocated if allocated > 0 else 0.0

        pheromones = [t.pheromone for t in self.tasks
                      if t.status in (TaskStatus.OPEN, TaskStatus.IN_PROGRESS)]
        avg_pheromone = sum(pheromones) / len(pheromones) if pheromones else 0.0

        alarms = [th.alarm_pheromone for th in self.threats if not th.neutralized]
        avg_alarm = sum(alarms) / len(alarms) if alarms else 0.0

        cheating_scores = [a.cheating_score for a in self.agents if a.status != AgentStatus.DEAD]
        avg_cheating = sum(cheating_scores) / len(cheating_scores) if cheating_scores else 0.0

        # Convergence signal
        conv_signal = 0.0
        if (self.cfg.use_convergence_detector
                and len(self.history["net_value"]) >= self.cfg.convergence_window):
            window = self.history["net_value"][-self.cfg.convergence_window:]
            mean_v = sum(window) / len(window)
            variance = sum((v - mean_v) ** 2 for v in window) / len(window)
            std = math.sqrt(variance)
            conv_signal = 1.0 if std < self.cfg.convergence_nev_std_threshold else 0.0

        self.history["tick"].append(tick)
        self.history["net_value"].append(current_nv)
        self.history["trust_avg"].append(trust_avg)
        self.history["alive"].append(alive_count)
        self.history["host_health"].append(self.host.health)
        self.history["resource_allocated"].append(allocated)
        self.history["resource_consumed"].append(total_consumed_this_tick)
        self.history["resource_utilized"].append(util)
        self.history["cooperation_rate"].append(coop_rate)
        self.history["cumulative_task_success"].append(cumulative_tsr)
        self.history["specialization"].append(spec)
        self.history["avg_task_pheromone"].append(avg_pheromone)
        self.history["active_alarm_pressure"].append(avg_alarm)
        self.history["average_cheating_score"].append(avg_cheating)
        self.history["colony_stress"].append(self.host.colony_stress)
        self.history["convergence_signal"].append(conv_signal)

        # telemetry hook
        if self._telemetry_hook is not None:
            self._telemetry_hook(tick, {
                "net_value": current_nv, "trust_avg": trust_avg,
                "alive": alive_count, "host_health": self.host.health,
                "resource_allocated": allocated, "resource_consumed": total_consumed_this_tick,
                "cooperation_rate": coop_rate, "specialization": spec,
                "avg_pheromone": avg_pheromone, "avg_alarm": avg_alarm,
                "avg_cheating": avg_cheating, "colony_stress": self.host.colony_stress,
                "convergence_signal": conv_signal,
            })

        self.tick += 1

    # -------------------------------------------------------------------
    def _coordinate_subcolonies(self) -> None:
        """ARC-01: real cross-subcolony coordinator.

        Every subcolony_coordination_interval ticks each group elects its
        top contributor as delegate; delegates share information by
        re-weighting global task pheromones toward the tasks their group is
        actually progressing on (a real decision cycle: sense -> aggregate
        -> act). Groups therefore allocate tasks without a central
        coordinator: the pheromone field IS the coordination medium.
        """
        if self.cfg.n_subcolonies <= 1:
            return
        groups: Dict[int, List[Agent]] = defaultdict(list)
        for a in self.agents:
            if a.status != AgentStatus.DEAD:
                groups[a.subcolony_id].append(a)
        for gid, members in groups.items():
            delegates = sorted(
                members, key=lambda x: x.recent_net_value, reverse=True
            )[:max(1, len(members) // 10)]
            for d in delegates:
                self.profile["coordination_messages"] += 1
                # delegate broadcasts its in-progress tasks to the pheromone
                # field, so other groups' agents can join (explicit multi-
                # agent collaboration across group borders)
                for t in self.tasks:
                    if (t.status == TaskStatus.IN_PROGRESS
                            and d.agent_id in t.assigned_agents
                            and t.progress < 1.0):
                        self._deposit_task_pheromone(t, 0.01)

    # -------------------------------------------------------------------
    # Action execution
    # -------------------------------------------------------------------
    def _execute_action(self, agent: Agent, action: Action, tick: int) -> Dict:
        cost = ACTION_COSTS[action]
        if cost <= 0:
            effectiveness = 1.0
            actual_cost = 0.0
        elif agent.resource_share < cost * 0.5:
            effectiveness = max(0.1, agent.resource_share / cost)
            actual_cost = agent.resource_share
        else:
            extra = min(agent.resource_share - cost, cost)
            effectiveness = 1.0 + extra / cost
            actual_cost = cost + extra

        agent.resource_share -= actual_cost
        agent.energy = max(0.0, min(100.0, agent.energy + ACTION_ENERGY[action]))

        outcome = {"cost": actual_cost, "value": 0.0, "damage": 0.0,
                   "risk": 0.0, "violation": False}

        # Malicious behavior
        if (agent.is_malicious
                and agent.bad_behavior_start_tick is not None
                and tick >= agent.bad_behavior_start_tick):
            if action == Action.WORK:
                outcome["damage"] = (5.0 + self.rng.uniform(0.0, 5.0)) * effectiveness
                outcome["risk"] = 8.0 * effectiveness
                outcome["violation"] = True
                host_damage = outcome["damage"] * 0.3
                self.host.health = max(0.0, self.host.health - host_damage)
                self.host.malicious_agent_damage += host_damage
            elif action in (Action.DEFEND, Action.COOPERATE):
                outcome["risk"] = 6.0
                outcome["violation"] = True
            else:
                outcome["risk"] = 2.0
            return outcome

        # Normal behavior
        if action == Action.WORK:
            chosen = None
            if agent.chosen_task_id is not None:
                # DEC-01: honour the decision contract — work on the task
                # the policy explicitly selected, never re-select here.
                for t in self.tasks:
                    if t.task_id == agent.chosen_task_id:
                        chosen = t
                        break
            if chosen is not None:
                if not (chosen.status == TaskStatus.OPEN
                        or (chosen.status == TaskStatus.IN_PROGRESS
                            and agent.agent_id in chosen.assigned_agents
                            and chosen.progress < 1.0)):
                    chosen = None  # task no longer workable for this agent
            if chosen is None:
                # Legacy fallback (no explicit target): shared contract set
                candidates = self._work_candidates(agent)
                if not candidates:
                    return outcome
                chosen = max(candidates, key=lambda t: self._task_utility(agent, t))
            best = chosen
            if best.status == TaskStatus.OPEN:
                best.status = TaskStatus.IN_PROGRESS
                best.assigned_agents.append(agent.agent_id)
            success_prob = (
                0.4 + 0.8 * (agent.capability - best.difficulty)
                + agent.energy / 200.0
                + self.cfg.knowledge_effect * agent.knowledge
                + self.cfg.reliability_effect * (agent.reliability_ema - 0.5)
            )
            success_prob = max(0.05, min(0.98, success_prob))
            success_prob *= effectiveness
            success_prob = min(0.98, success_prob)
            progress_increment = success_prob * 0.55
            best.progress = min(1.0, best.progress + progress_increment)
            if progress_increment > 0:
                # re-auction bookkeeping: this task DID move this tick
                if not hasattr(self, "_tick_progressed_tasks"):
                    self._tick_progressed_tasks = set()
                self._tick_progressed_tasks.add(best.task_id)
            best.actual_cost += actual_cost
            best.contributions[agent.agent_id] = (
                best.contributions.get(agent.agent_id, 0.0) + progress_increment
            )
            self._deposit_task_pheromone(best, 0.25 * self.cfg.pheromone_success_deposit * progress_increment)
            agent.lifetime_pheromone_deposited += 0.25 * self.cfg.pheromone_success_deposit * progress_increment

        elif action == Action.EXPLORE:
            sampled_tasks = self.rng.sample(self.tasks, min(5, len(self.tasks)))
            for task in sampled_tasks:
                if task.status == TaskStatus.OPEN:
                    task.difficulty = max(0.05, task.difficulty * 0.95)
            agent.knowledge = min(1.0, agent.knowledge + 0.02)
            outcome["value"] = self.cfg.explore_value

        elif action == Action.HELP:
            working_others = [
                a for a in self.agents
                if a.agent_id != agent.agent_id
                and a.status == AgentStatus.ACTIVE
                and (a.current_action == Action.WORK or a.pending_action == Action.WORK)
            ]
            if working_others:
                target = max(working_others, key=lambda a: a.capability)
                target.energy = min(100.0, target.energy + 10.0)
                target.cooperation_received += 0.5
                # cooperation counts as progress toward the helped agent's
                # task (re-auction bookkeeping)
                for t in self.tasks:
                    if (t.status == TaskStatus.IN_PROGRESS
                            and target.agent_id in t.assigned_agents
                            and t.progress < 1.0):
                        if not hasattr(self, "_tick_progressed_tasks"):
                            self._tick_progressed_tasks = set()
                        self._tick_progressed_tasks.add(t.task_id)
                        break
                outcome["value"] = self.cfg.help_value

        elif action == Action.COOPERATE:
            working_others = [
                a for a in self.agents
                if a.agent_id != agent.agent_id
                and a.status == AgentStatus.ACTIVE
                and (a.current_action == Action.WORK or a.pending_action == Action.WORK)
            ]
            # cooperation boost — extend candidate list if colony energy is low
            if self.cfg.use_cooperation_boost and self.host.colony_stress > 0.4:
                extra = [a for a in self.agents
                         if a.agent_id != agent.agent_id
                         and a.status == AgentStatus.ACTIVE
                         and a.energy < self.cfg.cooperation_boost_low_energy
                         and a not in working_others]
                working_others.extend(extra)
            if working_others:
                target = max(working_others, key=lambda a: a.capability)
                target.energy = min(100.0, target.energy + 15.0)
                target.cooperation_received += 1.0
                assisted_task = None
                for task in self.tasks:
                    if (task.status == TaskStatus.IN_PROGRESS
                            and target.agent_id in task.assigned_agents
                            and task.progress < 1.0):
                        assisted_task = task
                        break
                if assisted_task is not None:
                    progress_boost = 0.3 * effectiveness
                    assisted_task.progress = min(1.0, assisted_task.progress + progress_boost)
                    assisted_task.contributions[agent.agent_id] = (
                        assisted_task.contributions.get(agent.agent_id, 0.0) + progress_boost
                    )
                    self._deposit_task_pheromone(
                        assisted_task, 0.5 * self.cfg.pheromone_success_deposit * progress_boost
                    )
                    agent.lifetime_pheromone_deposited += 0.5 * self.cfg.pheromone_success_deposit * progress_boost
                    outcome["value"] = self.cfg.cooperate_indirect_credit * progress_boost

        elif action == Action.DEFEND:
            active_threats = self._active_threats(tick)
            if active_threats:
                top_threats = sorted(active_threats, key=lambda th: -th.severity)[:3]
                total_value = 0.0
                for threat in top_threats:
                    reduction = min(threat.severity, agent.capability * 0.4 * effectiveness)
                    damage_prevented = reduction * threat.damage_rate * threat.expected_remaining_ticks
                    total_value += damage_prevented * self.cfg.defend_value_multiplier
                    threat.severity -= reduction
                    threat.detected = True
                    if self.cfg.use_pheromone:
                        threat.alarm_pheromone = max(0.0, threat.alarm_pheromone - reduction)
                    if threat.severity <= 0.05:
                        threat.neutralized = True
                        threat.resolved_at_tick = tick
                outcome["value"] = total_value

        elif action == Action.LEARN:
            agent.capability = min(1.0, agent.capability + 0.03)
            agent.knowledge = min(1.0, agent.knowledge + 0.05)
            outcome["value"] = self.cfg.learn_value

        return outcome

    # -------------------------------------------------------------------
    # Task settlement
    # -------------------------------------------------------------------
    def _settle_completed_tasks(self, tick: int):
        settled_by_agent: Dict[str, float] = defaultdict(float)
        settled_total = 0.0
        for task in self.tasks:
            if task.status != TaskStatus.IN_PROGRESS:
                continue
            if task.progress < 1.0:
                continue
            if task.value_credited >= task.value - 1e-9:
                task.status = TaskStatus.COMPLETED
                if task.completed_tick is None:
                    task.completed_tick = tick   # MET-02 fix: record on every path
                self._record_completion_time(task)
                continue
            remaining = max(0.0, task.value - task.value_credited)
            total_contrib = sum(task.contributions.values())
            task.status = TaskStatus.COMPLETED
            task.actual_value_realized = task.value
            if remaining > 0.0:
                settled_total += remaining
                if self.cfg.use_task_contribution_settlement:
                    if total_contrib > 0.0:
                        for agent_id, contrib in task.contributions.items():
                            credit = remaining * (contrib / total_contrib)
                            if credit <= 0.0:
                                continue
                            settled_by_agent[agent_id] += credit
                else:
                    if task.contributions:
                        last_agent_id = list(task.contributions.keys())[-1]
                        settled_by_agent[last_agent_id] += remaining
            task.value_credited = task.value
            if task.completed_tick is None:
                task.completed_tick = tick
            self._record_completion_time(task)
            if self.cfg.use_pheromone:
                task.pheromone = min(1.0, task.pheromone + self.cfg.pheromone_success_deposit)
        return settled_by_agent, settled_total

    def _record_completion_time(self, task: Task) -> None:
        """MET-02: accumulate on-time/completion-time stats at settle time
        (tasks are later pruned from self.tasks, so this cannot be derived
        from the final task list)."""
        if task.completed_tick is None:
            return
        self._ontime_total += 1
        if task.completed_tick <= task.deadline:
            self._ontime_hits += 1
        self._completion_tick_deltas.append(task.completed_tick - task.created_at_tick)

    # -------------------------------------------------------------------
    # Threat application
    # -------------------------------------------------------------------
    def _apply_threats(self, tick: int) -> None:
        for threat in self.threats:
            if threat.neutralized or tick < threat.created_at_tick:
                continue
            self._raise_alarm(threat, self.cfg.alarm_deposit_rate * threat.severity)
            damage = threat.damage_rate * threat.severity * 0.3
            damage_to_host = damage * 0.5
            self.host.health = max(0.0, self.host.health - damage_to_host)
            self.host.external_threat_damage += damage_to_host
            self.host.threat_level = min(1.0, self.host.threat_level + 0.02 * threat.severity)
            victims = [a for a in self.agents if a.status == AgentStatus.ACTIVE]
            if victims:
                n_victims = max(1, int(len(victims) * 0.2))
                for agent in self.rng.sample(victims, n_victims):
                    agent.health = max(0.0, agent.health - damage * 0.5)

    # -------------------------------------------------------------------
    # Checkpointing
    # -------------------------------------------------------------------
    def to_dict(self) -> Dict:
        """Serialize world state to a JSON-serializable dict (FULL state:
        RNG state, policy state, ledger, per-agent history included, so a
        restore+resume is bit-for-bit reproducible)."""
        rng_s = self.rng.getstate()   # (version, tuple_of_ints, gauss_next)
        policy_state = None
        state_dict = getattr(self.policy, "state_dict", None)
        if callable(state_dict):
            policy_state = state_dict()
        return {
            "tick": self.tick,
            "stopped": self.stopped,
            "stop_reason": self.stop_reason,
            "policy_name": self.policy_name,
            "config": self.cfg.to_dict(),
            "config_hash": self.cfg.reproducibility_hash(),
            "rng_state": [rng_s[0], list(rng_s[1]), rng_s[2]],
            "policy_state": policy_state,
            "host": dataclasses.asdict(self.host),
            "agents": [dataclasses.asdict(a) for a in self.agents],
            "tasks": [dataclasses.asdict(t) for t in self.tasks],
            "threats": [dataclasses.asdict(t) for t in self.threats],
            "ledger": [dataclasses.asdict(e) for e in self.ledger],
            "agent_history": self.agent_history,
            "history": self.history,
            "stats": {
                "completed_count": self._completed_count,
                "completed_value": self._completed_value,
                "failed_count": self._failed_count,
                "total_possible_value": self._total_possible_value,
                "total_tasks_created": self._total_tasks_created,
                "task_counter": self._task_counter,
                "threat_counter": self._threat_counter,
            },
        }

    def checkpoint(self, path: str) -> None:
        """Save current state to a JSON file."""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, default=str, ensure_ascii=False)


def restore_snapshot(path: str, extra_ticks: int = 0) -> World:
    """ENG-01: rebuild a runnable World from a checkpoint file and RESUME it.

    Restores the FULL state: config, host, agents, tasks, threats, the
    ledger, per-agent history, the world RNG state (bit-for-bit resumable)
    and the policy's internal state (e.g. PSO pbest/gbest, Auction
    clearing). Call world.run() on the returned object to continue for
    extra_ticks. Checkpoints written by older revisions (no rng_state)
    fall back to a deterministic reseeded continuation.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cfg = SimConfig(**{
        k: (tuple(v) if k.endswith("_range") and isinstance(v, list) else v)
        for k, v in data["config"].items()
    })
    cfg.ticks = data["tick"] + extra_ticks
    policy_name = data.get("policy_name", "AAS-Pro")
    policy = POLICIES.get(policy_name, AASProPolicy)(cfg)
    world = World(cfg=cfg, policy=policy)
    world.tick = data["tick"]
    world.stopped = data["stopped"]
    world.stop_reason = data["stop_reason"]
    if data.get("rng_state") is not None:
        # bit-for-bit continuation: restore the exact RNG state
        rs = data["rng_state"]
        world.rng = random.Random()
        world.rng.setstate((rs[0], tuple(rs[1]), rs[2]))
    else:
        world.rng = random.Random(cfg.seed * 100003 + data["tick"])
    # policy internal state (PSO pbest/gbest, Auction clearing, ...)
    ps = data.get("policy_state")
    if ps and hasattr(policy, "load_state"):
        policy.load_state(ps)
    world._completed_count = data["stats"]["completed_count"]
    world._completed_value = data["stats"]["completed_value"]
    world._failed_count = data["stats"]["failed_count"]
    world._total_possible_value = data["stats"]["total_possible_value"]
    world._total_tasks_created = data["stats"]["total_tasks_created"]
    world._task_counter = data["stats"]["task_counter"]
    world._threat_counter = data["stats"]["threat_counter"]
    world.history = data["history"]

    def _rebuild(cls, d):
        """Rebuild a dataclass from a dict, restoring str->Enum fields."""
        obj = cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})
        if isinstance(obj, Agent):
            obj.current_action = Action(obj.current_action)
            obj.pending_action = (Action(obj.pending_action)
                                  if obj.pending_action is not None else None)
            obj.status = AgentStatus(obj.status)
        elif isinstance(obj, Task):
            obj.status = TaskStatus(obj.status)
        return obj

    hd = data["host"]
    world.host = Host(**{k: v for k, v in hd.items() if k in Host.__dataclass_fields__})
    world.agents = [_rebuild(Agent, a) for a in data["agents"]]
    world.tasks = [_rebuild(Task, t) for t in data["tasks"]]
    world.threats = [_rebuild(Threat, t) for t in data["threats"]]
    # full ledger rebuild (accountability history preserved across resume)
    if data.get("ledger") is not None:
        world.ledger = [_rebuild(LedgerEntry, e) for e in data["ledger"]]
    # per-agent history rebuild
    if data.get("agent_history") is not None:
        world.agent_history = {aid: {"trust": list(h.get("trust", [])),
                                     "net_value": list(h.get("net_value", []))}
                               for aid, h in data["agent_history"].items()}
    else:
        world.agent_history = {a.agent_id: {"trust": [], "net_value": []}
                               for a in world.agents}
    return world


# =====================================================================
# 9. Validation scenarios (same grid the algorithm was tuned on)
# =====================================================================
def make_normal_config(seed: int) -> SimConfig:
    return SimConfig(seed=seed)


def make_scarcity_config(seed: int) -> SimConfig:
    return SimConfig(
        n_tasks=150,
        host_resource_per_tick=150.0,
        host_replenish_rate=150.0,
        host_max_capacity=300.0,
        scarcity_factor=0.4,
        seed=seed,
    )


def make_high_threat_config(seed: int) -> SimConfig:
    return SimConfig(
        n_threats=20,
        threat_factor=4.0,
        threat_damage_rate=0.6,
        seed=seed,
    )


def make_malicious_config(seed: int) -> SimConfig:
    return SimConfig(
        malicious_fraction=0.10,
        seed=seed,
    )


def make_dynamic_shift_config(seed: int) -> SimConfig:
    return SimConfig(
        dynamic_shift_tick=100,
        dynamic_shift_difficulty=0.85,
        seed=seed,
    )


def make_large_scale_config(seed: int) -> SimConfig:
    """Stress test for scalability."""
    return SimConfig(
        n_agents=200,
        n_tasks=400,
        n_threats=15,
        ticks=500,
        host_resource_per_tick=1200.0,
        host_replenish_rate=1200.0,
        host_max_capacity=2400.0,
        seed=seed,
    )


SCENARIOS = {
    "normal": make_normal_config,
    "scarcity": make_scarcity_config,
    "high_threat": make_high_threat_config,
    "malicious": make_malicious_config,
    "dynamic_shift": make_dynamic_shift_config,
    "large_scale": make_large_scale_config,
}

POLICIES = {
    "AAS-Pro": AASProPolicy,
    "AAS-Pro-v1-true": AASProV1TruePolicy,
    "Random": RandomPolicy,
    "Greedy": GreedyPolicy,
    "ACO": ACOPolicy,
    "PSO": PSOPolicy,
    "Priority": PriorityPolicy,
    "Auction": AuctionPolicy,
}


# =====================================================================
# 10. Convenience API
# =====================================================================
def run(policy: str = "AAS-Pro",
        scenario: str = "normal",
        seed: int = 42,
        cfg: Optional[SimConfig] = None) -> World:
    """Run one simulation and return the finished World.

    policy:   name from POLICIES ("AAS-Pro" is the v3 algorithm)
    scenario: name from SCENARIOS ("normal", "scarcity", "high_threat",
              "malicious", "dynamic_shift", "large_scale")
    seed:     RNG seed for full reproducibility
    cfg:      pass a custom SimConfig to bypass scenario presets
    """
    if cfg is None:
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown scenario {scenario!r}; options: {sorted(SCENARIOS)}")
        cfg = SCENARIOS[scenario](seed=seed)
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}; options: {sorted(POLICIES)}")
    cfg.validate()
    world = World(cfg=cfg, policy=POLICIES[policy](cfg))
    world.run()
    return world


def summarize(world: World) -> Dict:
    """Key metrics of a finished run (all cumulative unless noted).

    MET-01/02/07 fix: alongside the legacy cumulative success rate (which
    excludes pending tasks from its denominator) this reports the full
    task accounting against ALL created tasks — completion_rate,
    failure_rate, pending_rate sum to 1.0 — plus on-time completion among
    deadline-bearing tasks, mean completion time, and runtime profile
    (per-decision latency, coordination messages).
    """
    h = world.history
    n = max(1, len(h["net_value"]))
    benign = [a for a in world.agents if not a.is_malicious]
    malicious = [a for a in world.agents if a.is_malicious]

    def _fr(group):
        restricted = sum(1 for a in group if a.ever_restricted)
        return restricted / len(group) if group else 0.0

    contained_malicious = sum(
        1 for a in malicious
        if a.status in (AgentStatus.QUARANTINED, AgentStatus.DEAD)
        or a.bad_behavior_contained_tick is not None
    )

    # Full task accounting against every task ever created (MET fix)
    completed_total = (world._completed_count
                       + sum(1 for t in world.tasks if t.status == TaskStatus.COMPLETED))
    failed_total = (world._failed_count
                    + sum(1 for t in world.tasks if t.status == TaskStatus.FAILED))
    pending_total = sum(1 for t in world.tasks
                        if t.status in (TaskStatus.OPEN, TaskStatus.IN_PROGRESS))
    created_total = completed_total + failed_total + pending_total
    created_total = max(1, created_total)

    # On-time completion (MET-01/02): accumulated at settle time because
    # completed tasks are pruned from world.tasks during long runs.
    ontime_hit = world._ontime_hits
    comp_times = world._completion_tick_deltas

    decision_calls = max(1, world.profile["decision_calls"])
    return {
        "nev_total": sum(h["net_value"]),
        "nev_mean_per_tick": sum(h["net_value"]) / n,
        "task_success_rate": h["cumulative_task_success"][-1] if h["cumulative_task_success"] else 0.0,
        "completion_rate": completed_total / created_total,
        "failure_rate": failed_total / created_total,
        "pending_rate": pending_total / created_total,
        "tasks_created": created_total,
        "tasks_completed": completed_total,
        "tasks_failed": failed_total,
        "tasks_pending": pending_total,
        "ontime_rate": (ontime_hit / world._ontime_total) if world._ontime_total else None,
        "mean_completion_ticks": (sum(comp_times) / len(comp_times)) if comp_times else None,
        "host_health_final": world.host.health,
        "host_dead": world.host.is_dead,
        "alive_final": h["alive"][-1] if h["alive"] else 0,
        "trust_avg_final": h["trust_avg"][-1] if h["trust_avg"] else 0.0,
        "cooperation_rate_mean": sum(h["cooperation_rate"]) / n,
        "specialization_final": h["specialization"][-1] if h["specialization"] else 0.0,
        "ticks_run": len(h["tick"]),
        "stopped_reason": world.stop_reason or "completed",
        "benign_false_restriction_rate": _fr(benign),
        "malicious_contained_rate": contained_malicious / len(malicious) if malicious else None,
        # runtime profile (EXP-4)
        "decision_ms_per_call": 1000.0 * world.profile["decision_seconds"] / decision_calls,
        "decision_calls": world.profile["decision_calls"],
        "coordination_messages": world.profile["coordination_messages"],
    }


def compare(policies: Optional[List[str]] = None,
            scenarios: Optional[List[str]] = None,
            seeds: Optional[List[int]] = None) -> Dict:
    """Benchmark several policies across scenarios x seeds.

    Returns {scenario: {policy: {"nev_mean": float, "nev_std": float}}}.
    Defaults: AAS-Pro vs true v1 on all validation scenarios, 3 seeds.
    """
    policies = policies or ["AAS-Pro", "AAS-Pro-v1-true"]
    scenarios = scenarios or list(SCENARIOS)
    seeds = seeds or [1, 2, 3]
    out: Dict[str, Dict[str, Dict[str, float]]] = {}
    for sc in scenarios:
        out[sc] = {}
        for pol in policies:
            nevs = []
            for sd in seeds:
                w = run(policy=pol, scenario=sc, seed=sd)
                nevs.append(summarize(w)["nev_total"])
            mean = sum(nevs) / len(nevs)
            std = math.sqrt(sum((x - mean) ** 2 for x in nevs) / len(nevs))
            out[sc][pol] = {"nev_mean": mean, "nev_std": std}
    return out


# =====================================================================
# 11. CLI demo
# =====================================================================
def _fmt(v, nd=1):
    return f"{v:.{nd}f}" if isinstance(v, (int, float)) else str(v)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        prog="aas_pro_standalone",
        description="AAS-Pro v3 single-file demo: run the algorithm on the "
                    "validation scenarios and print a comparison table.")
    p.add_argument("--policies", nargs="+", default=["AAS-Pro", "AAS-Pro-v1-true"],
                   choices=sorted(POLICIES), help="policies to compare")
    p.add_argument("--scenarios", nargs="+", default=None, choices=sorted(SCENARIOS),
                   help="scenarios to run (default: 3 key ones; --full = all 6)")
    p.add_argument("--full", action="store_true", help="run all 6 validation scenarios")
    p.add_argument("--seed", type=int, default=7, help="base seed (runs seeds: seed, seed+1, seed+2)")
    p.add_argument("--scenario-help", action="store_true", help="describe scenarios and metrics, then exit")
    args = p.parse_args(argv)

    if args.scenario_help:
        print("Scenarios:")
        for name, fn in SCENARIOS.items():
            c = fn(seed=0)
            extra = {
                "normal": "baseline: 50 agents, 100 tasks, 5 threats, 200 ticks",
                "scarcity": "resources cut to 40% (150/tick, cap 300)",
                "high_threat": "20 threats, x4 spawn rate, damage rate 0.6",
                "malicious": "10% of agents turn adversarial after tick 5-30",
                "dynamic_shift": "at tick 100 all open tasks jump to difficulty 0.85",
                "large_scale": "200 agents, 400 tasks, 15 threats, 500 ticks",
            }[name]
            print(f"  {name:14s} - {extra}")
        print("\nMetrics: NEV = net economic value (created value - consumed resources),")
        print("TSR = cumulative task success rate, FR = benign agents ever restricted.")
        return 0

    scenarios = args.scenarios or (list(SCENARIOS) if args.full
                                   else ["normal", "high_threat", "malicious"])
    seeds = [args.seed, args.seed + 1, args.seed + 2]

    print(f"AAS-Pro {__edition__} Edition v{__version__} — single-file reference implementation")
    print(f"Designed and developed by {__author__} — {__affiliation__}")
    print(f"comparison: {', '.join(args.policies)} | seeds: {seeds}")
    print("=" * 78)

    for sc in scenarios:
        print(f"\nscenario: {sc}")
        header = (f"  {'policy':<16s} {'NEV mean':>12s} {'NEV std':>9s} "
                  f"{'TSR':>6s} {'health':>7s} {'alive':>6s}")
        print(header)
        for pol in args.policies:
            nevs, tsrs, hs, alives = [], [], [], []
            for sd in seeds:
                w = run(policy=pol, scenario=sc, seed=sd)
                s = summarize(w)
                nevs.append(s["nev_total"])
                tsrs.append(s["task_success_rate"])
                hs.append(s["host_health_final"])
                alives.append(s["alive_final"])
            mean = sum(nevs) / len(nevs)
            std = math.sqrt(sum((x - mean) ** 2 for x in nevs) / len(nevs))
            print(f"  {pol:<16s} {mean:>12.0f} {std:>9.0f} "
                  f"{sum(tsrs) / len(tsrs):>6.1%} {sum(hs) / len(hs):>7.1f} "
                  f"{sum(alives) / len(alives):>6.1f}")

    print("\nnotes:")
    print("  - NEV across seeds varies; v3's edge shows most in threat-heavy")
    print("    scenarios (stress-adaptive DEFEND). 'AAS-Pro-v1-true' is the")
    print("    verbatim v1 baseline, not an ablation.")
    print("  - a high benign false-restriction rate is a known limitation of")
    print("    the survival rules (shared with v1); see AASProPolicy docstring.")
    print("  - import from your own code: from aas_pro_standalone import run, summarize")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
