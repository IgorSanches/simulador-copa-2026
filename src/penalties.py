"""
Simulação de disputa de pênaltis (vencedor aleatório).

Fase de implementação: 3.
"""

from __future__ import annotations

import random


def resolve(
    mandante: str,
    visitante: str,
    seed: str | None = None,
) -> str:
    """
    Define vencedor em caso de empate no mata-mata.

    Args:
        mandante: código do time mandante
        visitante: código do time visitante
        seed: se informado, torna o sorteio reproduzível (ex.: match_id)

    Returns:
        Código do time vencedor.
    """
    if seed is not None:
        rng = random.Random(seed)
        return rng.choice([mandante, visitante])
    return random.choice([mandante, visitante])
