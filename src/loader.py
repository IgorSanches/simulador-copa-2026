"""
Carregamento e persistência de JSON.

Fase de implementação: 0 (load_tournament, load_teams).
Fase 1+: save_state / load_state para data/saves/.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.models import Match, Team, Tournament

# Raiz do projeto (pasta que contém data/ e src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def load_json(path: Path) -> dict | list:
    """Carrega um arquivo JSON."""
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def load_teams(path: Path | None = None) -> dict[str, Team]:
    """
    Carrega seleções de data/teams.json.

    Retorna dicionário code -> Team.
    """
    file_path = path or DATA_DIR / "teams.json"
    raw = load_json(file_path)
    teams_list = raw.get("teams", raw) if isinstance(raw, dict) else raw
    return {
        item["code"]: Team(
            code=item["code"],
            name=item["name"],
            fifa_ranking=item["fifa_ranking"],
            fair_play=item.get("fair_play", 0),
        )
        for item in teams_list
    }


def _match_from_dict(data: dict) -> Match:
    return Match(
        id=data["id"],
        grupo=data.get("grupo"),
        rodada=data.get("rodada"),
        fase=data["fase"],
        mandante=data["mandante"],
        visitante=data["visitante"],
        data=data["data"],
        gols_mandante=data.get("gols_mandante"),
        gols_visitante=data.get("gols_visitante"),
    )


def load_tournament(relative_path: str = "groups/mvp_2grupos.json") -> Tournament:
    """
    Carrega torneio de data/{relative_path}.

    Exemplo: load_tournament("groups/mvp_2grupos.json")
    """
    file_path = DATA_DIR / relative_path
    raw = load_json(file_path)
    matches = [_match_from_dict(m) for m in raw["matches"]]
    return Tournament(
        name=raw.get("tournament", "Torneio"),
        description=raw.get("description", ""),
        groups=raw["groups"],
        team_codes=raw.get("teams", []),
        matches=matches,
    )


def save_state(state: dict, filename: str = "simulacao.json") -> Path:
    """Salva estado em data/saves/. Implementar na Fase 1."""
    saves_dir = DATA_DIR / "saves"
    saves_dir.mkdir(parents=True, exist_ok=True)
    out = saves_dir / filename
    with out.open("w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    return out


def load_state(filename: str = "simulacao.json") -> dict | None:
    """Carrega estado salvo. Retorna None se não existir."""
    path = DATA_DIR / "saves" / filename
    if not path.exists():
        return None
    return load_json(path)
