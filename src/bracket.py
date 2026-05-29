"""
Montagem da chave do mata-mata (32 avos com Anexo C).

Fase 3: chave reduzida para mini torneio (4 classificados).
Fase 4: build_round_of_32 com round_of_32_base.json e anexo_c_495.json.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.loader import DATA_DIR, load_json
from src.models import Match


def load_anexo_c() -> dict[str, Any]:
    """Carrega data/bracket/anexo_c_495.json."""
    raw = load_json(DATA_DIR / "bracket" / "anexo_c_495.json")
    return raw.get("mappings", raw)


def build_round_of_32(
    group_winners: dict[str, str],
    group_runners_up: dict[str, str],
    third_place_groups: list[str],
    third_place_teams: dict[str, str],
) -> list[Match]:
    """
    Monta os 16 jogos das 32 avos de final.

    Fase 4: usar combination_key + lookup no Anexo C.
    """
    raise NotImplementedError("Implementar na Fase 4")


def build_mini_bracket(
    qualified: list[tuple[str, int]],
) -> list[Match]:
    """
    Chave simplificada para Fase 3: 4 times (2 grupos × top 2).

    qualified: [(team_code, posicao_no_grupo), ...]
    """
    raise NotImplementedError("Implementar na Fase 3")
