"""
Orquestração da simulação: placares, rodadas e transição de fases.

Fase 1: fase de grupos completa com tabelas e classificados.
"""

from __future__ import annotations

from src.loader import load_teams, load_tournament
from src.models import GroupStanding, Match, Phase, SimulationState, Tournament
from src.standings import compute_group_table


class Simulation:
    """Controla o estado da simulação em memória."""

    def __init__(
        self,
        tournament: Tournament | None = None,
        state: SimulationState | None = None,
    ) -> None:
        self.tournament = tournament or load_tournament()
        self.teams = load_teams()
        self.state = state or SimulationState(
            tournament_file="groups/mvp_2grupos.json",
            fase_atual=Phase.GROUPS,
            rodada_atual=1,
        )
        self._apply_scores_to_matches()

    def _apply_scores_to_matches(self) -> None:
        for m in self.tournament.matches:
            if m.id in self.state.scores:
                s = self.state.scores[m.id]
                m.gols_mandante = s["gols_mandante"]
                m.gols_visitante = s["gols_visitante"]

    def match_by_id(self, match_id: str) -> Match | None:
        for m in self.tournament.matches:
            if m.id == match_id:
                return m
        return None

    def group_matches(self) -> list[Match]:
        return [m for m in self.tournament.matches if m.fase == "grupos"]

    def current_round_matches(self) -> list[Match]:
        """Jogos da rodada atual na fase de grupos."""
        if self.state.fase_atual != Phase.GROUPS or self.state.groups_finished:
            return []
        return [
            m
            for m in self.group_matches()
            if m.rodada == self.state.rodada_atual
        ]

    def max_group_round(self) -> int:
        return max((m.rodada or 0 for m in self.group_matches()), default=3)

    def set_score(self, match_id: str, gols_mandante: int, gols_visitante: int) -> None:
        """Registra placar de um jogo."""
        if gols_mandante < 0 or gols_visitante < 0:
            raise ValueError("Placar não pode ser negativo")
        match = self.match_by_id(match_id)
        if match is None:
            raise KeyError(f"Jogo não encontrado: {match_id}")
        if self.state.groups_finished:
            raise ValueError("A fase de grupos já foi encerrada.")
        self.state.scores[match_id] = {
            "gols_mandante": gols_mandante,
            "gols_visitante": gols_visitante,
        }
        match.gols_mandante = gols_mandante
        match.gols_visitante = gols_visitante

    def can_advance_round(self) -> bool:
        """True se todos os jogos da rodada atual têm placar."""
        if self.state.groups_finished:
            return False
        current = self.current_round_matches()
        if not current:
            return False
        return all(m.is_played for m in current)

    def next_round(self) -> str:
        """
        Avança para a próxima rodada ou encerra a fase de grupos.

        Returns:
            'advanced' — foi para a próxima rodada
            'groups_complete' — rodada 3 concluída; grupos encerrados
            'blocked' — ainda faltam placares ou já encerrado
        """
        if self.state.groups_finished:
            return "blocked"
        if not self.can_advance_round():
            return "blocked"

        if self.state.rodada_atual < self.max_group_round():
            self.state.rodada_atual += 1
            return "advanced"

        self.state.groups_finished = True
        return "groups_complete"

    def is_groups_phase_complete(self) -> bool:
        return self.state.groups_finished

    def get_group_table(self, group_id: str) -> list[GroupStanding]:
        return compute_group_table(
            group_id,
            self.group_matches(),
            self.teams,
        )

    def get_all_group_tables(self) -> dict[str, list[GroupStanding]]:
        return {g: self.get_group_table(g) for g in self.tournament.groups}

    def get_qualified_teams(self) -> dict[str, list[tuple[int, str]]]:
        """
        Retorna {grupo: [(posição, código), ...]} com 1º e 2º de cada grupo.

        Disponível após todos os jogos de grupos terem placar.
        """
        result: dict[str, list[tuple[int, str]]] = {}
        for group_id in self.tournament.groups:
            table = self.get_group_table(group_id)
            result[group_id] = [
                (pos, row.team_code) for pos, row in enumerate(table[:2], start=1)
            ]
        return result

    def pending_matches_count(self) -> int:
        return sum(1 for m in self.current_round_matches() if not m.is_played)

    def team_name(self, code: str) -> str:
        team = self.teams.get(code)
        return team.name if team else code

    def to_dict(self) -> dict:
        return {
            "tournament_file": self.state.tournament_file,
            "fase_atual": self.state.fase_atual.value,
            "rodada_atual": self.state.rodada_atual,
            "groups_finished": self.state.groups_finished,
            "scores": self.state.scores,
            "penalty_winners": self.state.penalty_winners,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Simulation:
        tournament = load_tournament(data["tournament_file"])
        state = SimulationState(
            tournament_file=data["tournament_file"],
            fase_atual=Phase(data.get("fase_atual", Phase.GROUPS.value)),
            rodada_atual=data.get("rodada_atual", 1),
            groups_finished=data.get("groups_finished", False),
            scores=data.get("scores", {}),
            penalty_winners=data.get("penalty_winners", {}),
        )
        return cls(tournament=tournament, state=state)
