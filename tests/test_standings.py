"""
Testes de classificação — Fase 1 (ordenação simples).
"""

import unittest

from src.models import Match, Team
from src.standings import compute_group_table


def _team(code: str) -> Team:
    return Team(code=code, name=code, fifa_ranking=99)


def _match(
    mid: str,
    group: str,
    home: str,
    away: str,
    gh: int,
    ga: int,
) -> Match:
    return Match(
        id=mid,
        grupo=group,
        rodada=1,
        fase="grupos",
        mandante=home,
        visitante=away,
        data="2026-01-01",
        gols_mandante=gh,
        gols_visitante=ga,
    )


class TestStandings(unittest.TestCase):
    def test_simple_group_order_by_points(self) -> None:
        teams = {c: _team(c) for c in ("AAA", "BBB", "CCC", "DDD")}
        matches = [
            _match("1", "A", "AAA", "BBB", 3, 0),
            _match("2", "A", "CCC", "DDD", 1, 1),
            _match("3", "A", "AAA", "CCC", 1, 1),
            _match("4", "A", "BBB", "DDD", 0, 2),
        ]
        table = compute_group_table("A", matches, teams)
        order = [r.team_code for r in table]
        # AAA 4 pts; DDD 4 pts (SG +2); CCC 2 pts
        self.assertEqual(order[0], "AAA")
        self.assertEqual(order[1], "DDD")
        self.assertEqual(order[2], "CCC")

    def test_tiebreak_goal_difference(self) -> None:
        """Dois times com 4 pts: melhor saldo de gols fica à frente."""
        teams = {c: _team(c) for c in ("AAA", "BBB", "CCC", "DDD")}
        matches = [
            _match("1", "A", "AAA", "BBB", 1, 0),
            _match("2", "A", "CCC", "DDD", 3, 0),
            _match("3", "A", "AAA", "CCC", 0, 0),
            _match("4", "A", "BBB", "DDD", 1, 1),
        ]
        table = compute_group_table("A", matches, teams)
        # AAA e CCC com 4 pts; CCC SG +3, AAA SG +1
        self.assertEqual(table[0].team_code, "CCC")
        self.assertEqual(table[1].team_code, "AAA")
