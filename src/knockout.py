"""
Lógica do mata-mata: resolver partida e avançar rodada.

Fase 3: semifinais + final do MVP.
"""

from __future__ import annotations

from src.bracket import build_final_match
from src.models import Match
from src.penalties import resolve


def resolve_match(
    match: Match,
    penalty_winners: dict[str, str],
) -> str:
    """
    Retorna código do vencedor.

    Empate → penalties.resolve com seed=match.id.
    """
    if not match.is_played:
        raise ValueError(f"Jogo {match.id} ainda não tem placar")

    gm = match.gols_mandante or 0
    gv = match.gols_visitante or 0

    if gm > gv:
        return match.mandante
    if gv > gm:
        return match.visitante

    winner = resolve(match.mandante, match.visitante, seed=match.id)
    penalty_winners[match.id] = winner
    return winner


def winner_label(
    match: Match,
    penalty_winners: dict[str, str],
    team_name_fn,
) -> str:
    """Nome do vencedor com sufixo (p) se foi nos pênaltis."""
    winner = resolve_match(match, penalty_winners)
    name = team_name_fn(winner)
    if match.id in penalty_winners:
        return f"{name} ({winner}) (p)"
    return f"{name} ({winner})"


def create_final_from_semis(
    semi_matches: list[Match],
    penalty_winners: dict[str, str],
) -> Match:
    """Cria jogo da final com vencedores de SF-01 e SF-02."""
    by_id = {m.id: m for m in semi_matches}
    w1 = resolve_match(by_id["SF-01"], penalty_winners)
    w2 = resolve_match(by_id["SF-02"], penalty_winners)
    return build_final_match(w1, w2)
