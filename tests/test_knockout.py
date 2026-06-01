"""
Testes do mata-mata e pênaltis simulados — Fase 3.
"""

import unittest

from src.models import Match
from src.penalties import resolve
from src.knockout import resolve_match, create_final_from_semis
from src.bracket import build_mini_bracket


class TestPenalties(unittest.TestCase):
    def test_penalties_reproducible_with_seed(self) -> None:
        a = resolve("BRA", "ARG", seed="FINAL")
        b = resolve("BRA", "ARG", seed="FINAL")
        self.assertEqual(a, b)
        self.assertIn(a, ("BRA", "ARG"))


class TestKnockout(unittest.TestCase):
    def test_resolve_match_by_score(self) -> None:
        m = Match(
            id="SF-01",
            grupo=None,
            rodada=None,
            fase="semi",
            mandante="BRA",
            visitante="ARG",
            data="2026-07-01",
            gols_mandante=2,
            gols_visitante=1,
        )
        winners: dict[str, str] = {}
        self.assertEqual(resolve_match(m, winners), "BRA")
        self.assertNotIn("SF-01", winners)

    def test_resolve_match_penalties_on_draw(self) -> None:
        m = Match(
            id="SF-01",
            grupo=None,
            rodada=None,
            fase="semi",
            mandante="BRA",
            visitante="ARG",
            data="2026-07-01",
            gols_mandante=1,
            gols_visitante=1,
        )
        winners: dict[str, str] = {}
        winner = resolve_match(m, winners)
        self.assertIn(winner, ("BRA", "ARG"))
        self.assertEqual(winners["SF-01"], winner)

    def test_build_mini_bracket_and_final(self) -> None:
        qualified = {
            "A": [(1, "MEX"), (2, "RSA")],
            "B": [(1, "CAN"), (2, "SUI")],
        }
        semis = build_mini_bracket(qualified)
        self.assertEqual(len(semis), 2)
        self.assertEqual(semis[0].mandante, "MEX")
        self.assertEqual(semis[0].visitante, "SUI")
        semis[0].gols_mandante = 1
        semis[0].gols_visitante = 0
        semis[1].gols_mandante = 2
        semis[1].gols_visitante = 1
        winners: dict[str, str] = {}
        final = create_final_from_semis(semis, winners)
        self.assertEqual(final.id, "FINAL")
        self.assertEqual(final.mandante, "MEX")
        self.assertEqual(final.visitante, "CAN")
