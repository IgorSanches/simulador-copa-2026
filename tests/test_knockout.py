"""
Testes do mata-mata e pênaltis simulados.

Fase 3: implementar knockout completo.
"""

import unittest

from src.penalties import resolve


class TestPenalties(unittest.TestCase):
    def test_penalties_reproducible_with_seed(self) -> None:
        a = resolve("BRA", "ARG", seed="FINAL")
        b = resolve("BRA", "ARG", seed="FINAL")
        self.assertEqual(a, b)
        self.assertIn(a, ("BRA", "ARG"))


@unittest.skip("Implementar na Fase 3")
class TestKnockout(unittest.TestCase):
    def test_knockout_winner_by_score(self) -> None:
        ...
