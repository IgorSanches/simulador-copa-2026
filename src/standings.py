"""
Classificação e desempate FIFA na fase de grupos.

Fase 2: compute_group_table com critérios FIFA (H2H, geral, fair play, ranking).
"""

from __future__ import annotations

from src.models import GroupStanding, Match, Team


def compute_group_table(
    group_id: str,
    matches: list[Match],
    teams: dict[str, Team],
) -> list[GroupStanding]:
    """Calcula a tabela de um grupo com desempate FIFA 2026."""
    group_matches = [m for m in matches if m.grupo == group_id and m.is_played]
    codes = _team_codes_in_group(group_id, matches, teams)
    table = {code: GroupStanding(team_code=code) for code in codes}

    for m in group_matches:
        _apply_result(table[m.mandante], table[m.visitante], m)

    by_points: dict[int, list[str]] = {}
    for row in table.values():
        by_points.setdefault(row.points, []).append(row.team_code)

    ranked_codes: list[str] = []
    for pts in sorted(by_points.keys(), reverse=True):
        tied = by_points[pts]
        if len(tied) == 1:
            ranked_codes.append(tied[0])
        else:
            ranked_codes.extend(rank_teams_fifa(tied, group_matches, teams, table))

    return [table[code] for code in ranked_codes]


def rank_teams_fifa(
    tied_codes: list[str],
    matches: list[Match],
    teams: dict[str, Team],
    overall: dict[str, GroupStanding] | None = None,
) -> list[str]:
    """
    Ordena times empatados em pontos conforme regulamento FIFA 2026.

    Passo 1: confronto direto (com reaplicação se 3+ empatados).
    Passo 2: saldo geral, gols, fair play.
    Passo 3: ranking FIFA (menor = melhor).
    """
    if len(tied_codes) <= 1:
        return list(tied_codes)

    if overall is None:
        overall = {c: GroupStanding(team_code=c) for c in tied_codes}

    return _order_tied_h2h_then_overall(tied_codes, matches, teams, overall)


def _order_tied_h2h_then_overall(
    codes: list[str],
    matches: list[Match],
    teams: dict[str, Team],
    overall: dict[str, GroupStanding],
) -> list[str]:
    if len(codes) <= 1:
        return list(codes)

    h2h = _h2h_standings(codes, matches)

    def h2h_key(code: str) -> tuple[int, int, int]:
        s = h2h[code]
        return (s.points, s.goal_difference, s.goals_for)

    if len(set(h2h_key(c) for c in codes)) == len(codes):
        return sorted(codes, key=lambda c: (-h2h_key(c)[0], -h2h_key(c)[1], -h2h_key(c)[2]))

    by_h2h = sorted(codes, key=lambda c: (-h2h_key(c)[0], -h2h_key(c)[1], -h2h_key(c)[2]))

    result: list[str] = []
    i = 0
    while i < len(by_h2h):
        j = i + 1
        while j < len(by_h2h) and h2h_key(by_h2h[j]) == h2h_key(by_h2h[i]):
            j += 1
        subgroup = by_h2h[i:j]
        if len(subgroup) == 1:
            result.append(subgroup[0])
        elif len(subgroup) == len(codes):
            result.extend(_order_by_overall_fifa(subgroup, overall, teams))
        else:
            result.extend(_order_tied_h2h_then_overall(subgroup, matches, teams, overall))
        i = j
    return result


def _order_by_overall_fifa(
    codes: list[str],
    overall: dict[str, GroupStanding],
    teams: dict[str, Team],
) -> list[str]:
    return sorted(
        codes,
        key=lambda c: (
            -overall[c].goal_difference,
            -overall[c].goals_for,
            -teams[c].fair_play,
            teams[c].fifa_ranking,
        ),
    )


def _h2h_standings(codes: list[str], matches: list[Match]) -> dict[str, GroupStanding]:
    code_set = set(codes)
    table = {code: GroupStanding(team_code=code) for code in codes}
    for m in matches:
        if not m.is_played:
            continue
        if m.mandante in code_set and m.visitante in code_set:
            _apply_result(table[m.mandante], table[m.visitante], m)
    return table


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
