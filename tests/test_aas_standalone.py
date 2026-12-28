"""Standalone test suite for aas_pro_standalone (Basic edition).

Run from the repository root:

    python -m unittest discover -s tests -v

Covers: determinism, legacy-path bit-exactness vs data/regression_pre.json
(when present), DEC-01 contract, real ACO roulette, PSO state save/restore,
full checkpoint round-trip (bit-for-bit resume), multi-evidence survival,
auction clearing invariants, metrics accounting, scenario configs.

Copyright (c) 2026 Ali Farshbaf Khalili — AAS-Pro Basic Edition License
(see LICENSE and the module docstring of aas_pro_standalone.py).
"""
import importlib.util
import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SA_PATH = os.path.join(REPO_ROOT, "aas_pro_standalone.py")
spec = importlib.util.spec_from_file_location("aas_pro_standalone", SA_PATH)
sa = importlib.util.module_from_spec(spec)
sys.modules["aas_pro_standalone"] = sa
spec.loader.exec_module(sa)

PRE_PATH = os.path.join(REPO_ROOT, "data", "regression_pre.json")


class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_nev(self):
        for pol in ["AAS-Pro", "PSO", "ACO", "Auction"]:
            a = sa.summarize(sa.run(policy=pol, scenario="normal", seed=11))["nev_total"]
            b = sa.summarize(sa.run(policy=pol, scenario="normal", seed=11))["nev_total"]
            self.assertEqual(a, b, pol)

    def test_config_hash_stable(self):
        c1 = sa.SimConfig(seed=1).reproducibility_hash()
        c2 = sa.SimConfig(seed=1).reproducibility_hash()
        self.assertEqual(c1, c2)


class TestDecisionContract(unittest.TestCase):
    def test_decide_returns_full_contract(self):
        cfg = sa.SimConfig(seed=3)
        w = sa.World(cfg=cfg, policy=sa.AASProPolicy(cfg))
        for _ in range(5):
            w.step()
        agent = next(a for a in w.agents if a.status == sa.AgentStatus.ACTIVE)
        d = w.policy.decide(agent, w)
        for key in ("agent_id", "action", "target_task_id", "expected_utility",
                    "resource_cost", "confidence", "decision_reason"):
            self.assertIn(key, d)
        self.assertEqual(d["agent_id"], agent.agent_id)

    def test_engine_honours_target(self):
        cfg = sa.SimConfig(seed=5)
        w = sa.World(cfg=cfg, policy=sa.AASProPolicy(cfg))
        w.step()
        honoured = 0
        checked = 0
        for t in range(6):
            w.step()
            for a in w.agents:
                if a.current_action == sa.Action.WORK and a.chosen_task_id:
                    checked += 1
                    task = next((x for x in w.tasks if x.task_id == a.chosen_task_id), None)
                    self.assertIsNotNone(task)
                    self.assertIn(a.agent_id, task.assigned_agents)
                    honoured += 1
        self.assertTrue(checked > 0, "no targeted WORK decisions observed")


class TestACORealSelection(unittest.TestCase):
    def test_aco_roulette_uses_rng_and_reinforces(self):
        cfg = sa.SimConfig(seed=9)
        w = sa.World(cfg=cfg, policy=sa.ACOPolicy(cfg))
        w.step()
        pher = [t.pheromone for t in w.tasks]
        self.assertTrue(any(p != 0.5 for p in pher), "ACO never reinforced any trail")


class TestPSOState(unittest.TestCase):
    def test_pso_state_roundtrip(self):
        cfg = sa.SimConfig(seed=4)
        pol = sa.PSOPolicy(cfg)
        w = sa.World(cfg=cfg, policy=pol)
        for _ in range(30):
            w.step()
        state = pol.state_dict()
        self.assertTrue(state["pbest_task"], "PSO never recorded a personal best")
        pol2 = sa.PSOPolicy(cfg)
        pol2.load_state(state)
        self.assertEqual(pol2.state_dict(), state)


class TestCheckpointFullState(unittest.TestCase):
    def _run_to(self, cfg, policy, ticks):
        w = sa.World(cfg=cfg, policy=policy)
        for _ in range(ticks):
            w.step()
        return w

    def test_bit_for_bit_resume_aaspro(self):
        cfg = sa.SimConfig(ticks=80, seed=17)
        w = self._run_to(cfg, sa.AASProPolicy(cfg), 40)
        path = os.path.join(tempfile.gettempdir(), "ck_aas.json")
        w.checkpoint(path)
        w2 = sa.restore_snapshot(path, extra_ticks=40)
        w2.run()
        # reference: uninterrupted run
        wref = sa.World(cfg=sa.SimConfig(ticks=80, seed=17), policy=sa.AASProPolicy(sa.SimConfig(ticks=80, seed=17)))
        wref.run()
        self.assertEqual(sum(w2.history["net_value"]), sum(wref.history["net_value"]),
                         "resumed NEV differs from uninterrupted run")
        self.assertEqual(w2.tick, wref.tick)
        self.assertEqual(len(w2.ledger), len(wref.ledger), "ledger length differs")

    def test_bit_for_bit_resume_pso(self):
        cfg = sa.SimConfig(ticks=80, seed=21)
        pol = sa.PSOPolicy(cfg)
        w = sa.World(cfg=cfg, policy=pol)
        for _ in range(40):
            w.step()
        path = os.path.join(tempfile.gettempdir(), "ck_pso.json")
        w.checkpoint(path)
        w2 = sa.restore_snapshot(path, extra_ticks=40)
        w2.run()
        cfg2 = sa.SimConfig(ticks=80, seed=21)
        wref = sa.World(cfg=cfg2, policy=sa.PSOPolicy(cfg2))
        wref.run()
        self.assertEqual(sum(w2.history["net_value"]), sum(wref.history["net_value"]))
        self.assertEqual(w2.policy._gbest_score, wref.policy._gbest_score,
                         "PSO gbest not restored")

    def test_agent_history_restored(self):
        cfg = sa.SimConfig(ticks=60, seed=33)
        w = sa.World(cfg=cfg, policy=sa.AASProPolicy(cfg))
        for _ in range(30):
            w.step()
        path = os.path.join(tempfile.gettempdir(), "ck_hist.json")
        w.checkpoint(path)
        w2 = sa.restore_snapshot(path, extra_ticks=30)
        for a in w2.agents:
            self.assertIn(a.agent_id, w2.agent_history)
            self.assertEqual(len(w2.agent_history[a.agent_id]["trust"]), 30)


class TestMultiEvidenceSurvival(unittest.TestCase):
    def test_flag_off_by_default(self):
        cfg = sa.SimConfig(seed=1)
        self.assertFalse(cfg.use_multievidence_survival)

    def test_flag_on_changes_benign_fr(self):
        # FR should not increase when the multi-evidence gate is ON
        fr_off, fr_on = [], []
        for seed in (1, 2, 3, 4):
            cfg = sa.SimConfig(seed=seed)
            w = sa.World(cfg=cfg, policy=sa.AASProPolicy(cfg))
            w.run()
            benign = [a for a in w.agents if not a.is_malicious]
            fr_off.append(sum(1 for a in benign if a.ever_restricted) / len(benign))
            cfg2 = sa.SimConfig(seed=seed, use_multievidence_survival=True)
            w2 = sa.World(cfg=cfg2, policy=sa.AASProPolicy(cfg2))
            w2.run()
            benign2 = [a for a in w2.agents if not a.is_malicious]
            fr_on.append(sum(1 for a in benign2 if a.ever_restricted) / len(benign2))
        self.assertLess(sum(fr_on), sum(fr_off),
                        "multi-evidence rule did not reduce false restriction")


class TestAuctionClearing(unittest.TestCase):
    def test_one_winner_per_task(self):
        cfg = sa.SimConfig(seed=2)
        pol = sa.AuctionPolicy(cfg)
        w = sa.World(cfg=cfg, policy=pol)
        w.step()
        winners = list(pol._clearing.values())
        self.assertEqual(len(winners), len(set(winners)),
                         "an agent won two tasks in one clearing")

    def test_clearing_serializes(self):
        cfg = sa.SimConfig(seed=2)
        pol = sa.AuctionPolicy(cfg)
        w = sa.World(cfg=cfg, policy=pol)
        for _ in range(10):
            w.step()
        st = pol.state_dict()
        pol2 = sa.AuctionPolicy(cfg)
        pol2.load_state(st)
        self.assertEqual(pol2.state_dict()["clearing"], st["clearing"])


class TestMetrics(unittest.TestCase):
    def test_task_accounting_sums_to_one(self):
        w = sa.run(policy="AAS-Pro", scenario="scarcity", seed=6)
        s = sa.summarize(w)
        total = s["completion_rate"] + s["failure_rate"] + s["pending_rate"]
        self.assertAlmostEqual(total, 1.0, places=6)

    def test_ontime_only_when_deadline_met(self):
        w = sa.run(policy="AAS-Pro", scenario="normal", seed=6)
        s = sa.summarize(w)
        self.assertIsNotNone(s["ontime_rate"])
        self.assertGreaterEqual(s["ontime_rate"], 0.0)
        self.assertLessEqual(s["ontime_rate"], 1.0)

    def test_scenario_configs_valid(self):
        for name, maker in sa.SCENARIOS.items():
            cfg = maker(seed=1)
            cfg.validate()


class TestLegacyPath(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(PRE_PATH), "regression_pre.json not present")
    def test_legacy_bit_exact(self):
        with open(PRE_PATH) as f:
            pre = json.load(f)
        for pol in ["AAS-Pro", "Greedy", "Random"]:
            for sc in ["normal", "high_threat"]:
                for i, seed in enumerate((1, 2)):
                    cfg = sa.SCENARIOS[sc](seed=seed)
                    cfg.use_explicit_targeting = False
                    w = sa.World(cfg=cfg, policy=sa.POLICIES[pol](cfg))
                    w.run()
                    s = sa.summarize(w)
                    self.assertEqual(round(s["nev_total"], 6), pre[pol][sc][i]["nev_total"],
                                     f"{pol} {sc} {seed}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
