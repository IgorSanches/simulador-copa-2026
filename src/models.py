"""
Modelos de domínio do simulador.

Fase de implementação: 0 (tipos e estruturas básicas).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Phase(str, Enum):
    """Fases do torneio."""

    GROUPS = "grupos"
    ROUND_OF_32 = "round_of_32"
    ROUND_OF_16 = "round_of_16"
    QUARTER = "quarter"
    SEMI = "semi"
    THIRD_PLACE = "third_place"
    FINAL = "final"


@dataclass
class Team:
    """Seleção participante."""

    code: str
    name: str
    fifa_ranking: int
    fair_play: int = 0


@dataclass
class Match:
    """Partida do torneio."""

    id: str
    grupo: str | None
    rodada: int | None
    fase: str
    mandante: str
    visitante: str
    data: str
    gols_mandante: int | None = None
    gols_visitante: int | None = None

    @property
    def is_played(self) -> bool:
        return self.gols_mandante is not None and self.gols_visitante is not None


@dataclass
class GroupStanding:
    """Linha da tabela de classificação de um grupo."""

    team_code: str
    points: int = 0
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0

    @property
    def goal_difference(self) -> int:
        return self.goals_for - self.goals_against


@dataclass
class Tournament:
    """Pacote de dados de um torneio carregado do JSON."""

    name: str
    groups: list[str]
    team_codes: list[str]
    matches: list[Match]
    description: str = ""


@dataclass
class SimulationState:
    """Estado persistível da simulação em andamento."""

    tournament_file: str
    fase_atual: Phase = Phase.GROUPS
    rodada_atual: int = 1
    groups_finished: bool = False
    knockout_round: str = "none"  # none | semi | final | complete
    scores: dict[str, dict[str, int]] = field(default_factory=dict)
    penalty_winners: dict[str, str] = field(default_factory=dict)
    knockout_matches: list[dict[str, Any]] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)
