"""
Ranqueamento dos terceiros colocados e seleção dos 8 melhores.

Fase de implementação: 4.

Critérios (sem confronto direto entre grupos):
  pontos → saldo → gols → fair play → ranking FIFA
"""

from __future__ import annotations

from src.models import GroupStanding, Team


def rank_third_places(
    third_by_group: dict[str, GroupStanding],
    teams: dict[str, Team],
) -> list[tuple[str, GroupStanding]]:
    """
    Ranqueia os 12 terceiros colocados entre si.

    Retorna lista ordenada (grupo, standing), melhor primeiro.
    """
    raise NotImplementedError("Implementar na Fase 4")


def qualifying_eight(
    third_by_group: dict[str, GroupStanding],
    teams: dict[str, Team],
) -> list[str]:
    """Retorna códigos dos grupos cujo 3º colocado classificou (8 grupos)."""
    ranked = rank_third_places(third_by_group, teams)
    return [group for group, _ in ranked[:8]]


def combination_key(qualifying_groups: list[str]) -> str:
    """Chave alfabética para lookup no anexo_c_495.json."""
    return "".join(sorted(qualifying_groups))
