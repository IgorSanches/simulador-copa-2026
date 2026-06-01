"""
Montagem da chave do mata-mata.

Fase 3: chave reduzida — 1A×2B, 1B×2A, final entre vencedores.
Fase 4: build_round_of_32 com Anexo C.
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


def build_mini_bracket(
    qualified: dict[str, list[tuple[int, str]]],
) -> list[Match]:
    """
    Semifinais do MVP: 1A×2B e 1B×2A.

    qualified: {grupo: [(posição, código), ...]} com 1º e 2º de cada grupo.
  A final é criada ao avançar da semifinal.
    """
    first: dict[str, str] = {}
    second: dict[str, str] = {}
    for group_id, places in qualified.items():
        for pos, code in places:
            if pos == 1:
                first[group_id] = code
            elif pos == 2:
                second[group_id] = code

    return [
        Match(
            id="SF-01",
            grupo=None,
            rodada=None,
            fase="semi",
            mandante=first["A"],
            visitante=second["B"],
            data="2026-07-04",
        ),
        Match(
            id="SF-02",
            grupo=None,
            rodada=None,
            fase="semi",
            mandante=first["B"],
            visitante=second["A"],
            data="2026-07-05",
        ),
    ]


def build_final_match(winner_sf01: str, winner_sf02: str) -> Match:
    """Final entre vencedores das semifinais."""
    return Match(
        id="FINAL",
        grupo=None,
        rodada=None,
        fase="final",
        mandante=winner_sf01,
        visitante=winner_sf02,
        data="2026-07-10",
    )


def build_round_of_32(
    group_winners: dict[str, str],
    group_runners_up: dict[str, str],
    third_place_groups: list[str],
    third_place_teams: dict[str, str],
) -> list[Match]:
    """Fase 4: montar 32 avos com Anexo C."""
    raise NotImplementedError("Implementar na Fase 4")
