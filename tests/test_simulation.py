"""
Testes da orquestração — Fases 1–3.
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

    def test_save_and_load_round_trip(self) -> None:
        sim = Simulation(load_tournament())
        sim.set_score("A1", 2, 1)
        restored = Simulation.from_dict(sim.to_dict())
        m = restored.match_by_id("A1")
        self.assertIsNotNone(m)
        assert m is not None
        self.assertEqual(m.gols_mandante, 2)
        self.assertEqual(m.gols_visitante, 1)

    def test_knockout_flow_to_champion(self) -> None:
        sim = Simulation(load_tournament())
        for m in sim.group_matches():
            sim.set_score(m.id, 1, 0)
        result = "advanced"
        while result == "advanced":
            result = sim.next_round()
        self.assertEqual(result, "groups_complete")
        sim.start_knockout()
        self.assertEqual(sim.state.knockout_round, "semi")
        for m in sim.current_knockout_matches():
            sim.set_score(m.id, 1, 0)
        self.assertEqual(sim.next_round(), "knockout_final")
        self.assertEqual(sim.state.knockout_round, "final")
        final = sim.match_by_id("FINAL")
        self.assertIsNotNone(final)
        assert final is not None
        sim.set_score("FINAL", 2, 1)
        self.assertEqual(sim.next_round(), "tournament_complete")
        self.assertIsNotNone(sim.get_champion())

    def test_penalty_winner_on_knockout_draw_at_set_score(self) -> None:
        sim = Simulation(load_tournament())
        for m in sim.group_matches():
            sim.set_score(m.id, 1, 0)
        while sim.next_round() == "advanced":
            pass
        sim.start_knockout()
        semi = sim.current_knockout_matches()[0]
        winner = sim.set_score(semi.id, 0, 0)
        self.assertIsNotNone(winner)
        self.assertIn(semi.id, sim.state.penalty_winners)
        self.assertEqual(sim.state.penalty_winners[semi.id], winner)

    def test_load_knockout_state(self) -> None:
        sim = Simulation(load_tournament())
        for m in sim.group_matches():
            sim.set_score(m.id, 0, 0)
        for _ in range(3):
            sim.next_round()
        sim.start_knockout()
        data = sim.to_dict()
        loaded = Simulation.from_dict(data)
        self.assertEqual(loaded.state.knockout_round, "semi")
        self.assertEqual(len(loaded.current_knockout_matches()), 2)
