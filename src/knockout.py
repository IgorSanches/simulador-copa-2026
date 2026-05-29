"""
Lógica do mata-mata: resolver partida e avançar rodada.

Fase de implementação: 3 (mini) e 4 (completo).
"""

from __future__ import annotations

from src.models import Match
from src.penalties import resolve


def resolve_match(
    match: Match,
    penalty_winners: dict[str, str],
) -> str:
    """
    Retorna código do vencedor.

    Usa placar do jogo; empate → penalties.resolve com seed=match.id.
    Registra em penalty_winners se decidir nos pênaltis.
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


def advance_round(
    matches: list[Match],
    penalty_winners: dict[str, str],
) -> list[Match]:
    """
    Gera jogos da próxima fase a partir dos vencedores.

    Fase 3/4: implementar pareamento da chave.
    """
    raise NotImplementedError("Implementar na Fase 3")
