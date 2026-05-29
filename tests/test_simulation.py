"""
Testes da orquestração — Fase 1.
"""

import unittest

from src.loader import load_tournament
from src.simulation import Simulation


class TestSimulation(unittest.TestCase):
    def test_advance_round_requires_all_scores(self) -> None:
        sim = Simulation(load_tournament())
        self.assertEqual(sim.next_round(), "blocked")
        for m in sim.current_round_matches():
            sim.set_score(m.id, 1, 0)
        self.assertEqual(sim.next_round(), "advanced")
        self.assertEqual(sim.state.rodada_atual, 2)

    def test_groups_complete_after_round_three(self) -> None:
        sim = Simulation(load_tournament())
        for rodada in (1, 2, 3):
            for m in sim.tournament.matches:
                if m.rodada == rodada and m.fase == "grupos":
                    sim.set_score(m.id, 0, 0)
            if rodada < 3:
                self.assertEqual(sim.next_round(), "advanced")
        self.assertEqual(sim.next_round(), "groups_complete")
        self.assertTrue(sim.is_groups_phase_complete())
        qualified = sim.get_qualified_teams()
        self.assertEqual(len(qualified["A"]), 2)
        self.assertEqual(len(qualified["B"]), 2)

    def test_save_and_load_round_trip(self) -> None:
        sim = Simulation(load_tournament())
        sim.set_score("A1", 2, 1)
        restored = Simulation.from_dict(sim.to_dict())
        m = restored.match_by_id("A1")
        self.assertIsNotNone(m)
        assert m is not None
        self.assertEqual(m.gols_mandante, 2)
        self.assertEqual(m.gols_visitante, 1)
