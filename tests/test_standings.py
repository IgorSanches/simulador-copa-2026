"""
Testes de classificação — Fase 2 (desempate FIFA).
"""

import unittest

from src.models import Match, Team
from src.standings import compute_group_table, rank_teams_fifa


def _team(code: str, ranking: int = 99, fair_play: int = 0) -> Team:
    return Team(code=code, name=code, fifa_ranking=ranking, fair_play=fair_play)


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
        self.assertEqual(order[0], "AAA")
        self.assertEqual(order[1], "DDD")

    def test_tiebreak_goal_difference_overall(self) -> None:
        teams = {c: _team(c) for c in ("AAA", "BBB", "CCC", "DDD")}
        matches = [
            _match("1", "A", "AAA", "BBB", 1, 0),
            _match("2", "A", "CCC", "DDD", 3, 0),
            _match("3", "A", "AAA", "CCC", 0, 0),
            _match("4", "A", "BBB", "DDD", 1, 1),
        ]
        table = compute_group_table("A", matches, teams)
        self.assertEqual(table[0].team_code, "CCC")
        self.assertEqual(table[1].team_code, "AAA")

    def test_head_to_head_two_teams(self) -> None:
        """Dois times empatados em pontos: confronto direto decide."""
        teams = {c: _team(c, i) for i, c in enumerate(("AAA", "BBB", "CCC", "DDD"))}
        matches = [
            _match("1", "A", "AAA", "BBB", 2, 0),
            _match("2", "A", "CCC", "DDD", 0, 0),
            _match("3", "A", "AAA", "CCC", 0, 0),
            _match("4", "A", "BBB", "DDD", 0, 0),
            _match("5", "A", "AAA", "DDD", 1, 0),
            _match("6", "A", "BBB", "CCC", 1, 0),
        ]
        table = compute_group_table("A", matches, teams)
        # AAA e BBB com 4 pts; H2H: BBB perdeu 0-2 para AAA
        self.assertEqual(table[0].team_code, "AAA")
        self.assertEqual(table[1].team_code, "BBB")

    def test_head_to_head_three_teams_subgroup(self) -> None:
        """Tres times empatados: mini tabela H2H entre eles."""
        teams = {c: _team(c) for c in ("AAA", "BBB", "CCC", "DDD")}
        matches = [
            _match("1", "A", "AAA", "BBB", 1, 1),
            _match("2", "A", "BBB", "CCC", 1, 1),
            _match("3", "A", "CCC", "AAA", 1, 1),
            _match("4", "A", "AAA", "DDD", 3, 0),
            _match("5", "A", "BBB", "DDD", 3, 0),
            _match("6", "A", "CCC", "DDD", 3, 0),
        ]
        table = compute_group_table("A", matches, teams)
        order = [r.team_code for r in table]
        self.assertEqual(order[:3], ["AAA", "BBB", "CCC"])
        self.assertEqual(order[3], "DDD")
        h2h_order = rank_teams_fifa(
            ["AAA", "BBB", "CCC"],
            matches,
            teams,
        )
        self.assertEqual(len(h2h_order), 3)
        self.assertEqual(set(h2h_order), {"AAA", "BBB", "CCC"})

    def test_fair_play_and_ranking_fallback(self) -> None:
        teams = {
            "AAA": _team("AAA", ranking=50, fair_play=0),
            "BBB": _team("BBB", ranking=99, fair_play=3),
        }
        matches = [_match("1", "A", "AAA", "BBB", 1, 1)]
        overall = {
            "AAA": compute_group_table("A", matches, teams)[0],
            "BBB": compute_group_table("A", matches, teams)[1],
        }
        order = rank_teams_fifa(["AAA", "BBB"], matches, teams, overall)
        self.assertEqual(order[0], "BBB")
