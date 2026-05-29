"""
Testes dos 8 melhores terceiros colocados.

Fase 4: implementar rank_third_places.
"""

import unittest

from src.third_place import combination_key


class TestThirdPlace(unittest.TestCase):
    def test_combination_key_alphabetical(self) -> None:
        self.assertEqual(
            combination_key(["L", "A", "C", "B", "E", "D", "G", "F"]),
            "ABCDEFGL",
        )


@unittest.skip("Implementar na Fase 4")
class TestEightBestThirdPlaces(unittest.TestCase):
    def test_eight_best_third_places(self) -> None:
        ...
