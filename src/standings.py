"""
Classificação e desempate FIFA na fase de grupos.

Fase 1: compute_group_table com critérios simples (pontos, saldo, gols).
Fase 2: rank_teams_fifa com H2H, fair play e ranking FIFA.
"""

from __future__ import annotations

from src.models import GroupStanding, Match, Team


def compute_group_table(
    group_id: str,
    matches: list[Match],
    teams: dict[str, Team],
) -> list[GroupStanding]:
    """
    Calcula a tabela de um grupo.

    Fase 1: ordenar por pontos, saldo geral, gols marcados.
    Fase 2: aplicar desempate FIFA completo para times empatados.
    """
    group_matches = [
        m
        for m in matches
        if m.grupo == group_id and m.is_played
    ]
    codes = _team_codes_in_group(group_id, matches, teams)
    table = {code: GroupStanding(team_code=code) for code in codes}

    for m in group_matches:
        _apply_result(table[m.mandante], table[m.visitante], m)

    ranked = sorted(
        table.values(),
        key=lambda s: (s.points, s.goal_difference, s.goals_for),
        reverse=True,
    )
    return ranked


def rank_teams_fifa(
    tied_codes: list[str],
    matches: list[Match],
    teams: dict[str, Team],
) -> list[str]:
    """
    Ordena times empatados em pontos conforme regulamento FIFA 2026.

    Fase 2: implementar passos 1–3 (H2H, geral, fair play, ranking).
    """
    raise NotImplementedError("Implementar na Fase 2 — ver docs/ESTRUTURA.md seção 5")


def _team_codes_in_group(
    group_id: str,
    matches: list[Match],
    teams: dict[str, Team],
) -> list[str]:
    codes: set[str] = set()
    for m in matches:
        if m.grupo == group_id:
            codes.add(m.mandante)
            codes.add(m.visitante)
    return sorted(codes)


def _apply_result(home: GroupStanding, away: GroupStanding, match: Match) -> None:
    gh = match.gols_mandante or 0
    ga = match.gols_visitante or 0
    for row in (home, away):
        row.played += 1
    home.goals_for += gh
    home.goals_against += ga
    away.goals_for += ga
    away.goals_against += gh
    if gh > ga:
        home.points += 3
        home.wins += 1
        away.losses += 1
    elif gh < ga:
        away.points += 3
        away.wins += 1
        home.losses += 1
    else:
        home.points += 1
        away.points += 1
        home.draws += 1
        away.draws += 1
