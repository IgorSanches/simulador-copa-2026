"""
Orquestração da simulação: placares, rodadas, grupos e mata-mata MVP.

Fase 2: desempate FIFA.
Fase 3: mini mata-mata (semi + final).
"""

from __future__ import annotations

from src.bracket import build_mini_bracket
from src.knockout import create_final_from_semis, resolve_match
from src.loader import load_teams, load_tournament
from src.models import GroupStanding, Match, Phase, SimulationState, Tournament
from src.standings import compute_group_table


def _match_to_dict(m: Match) -> dict:
    return {
        "id": m.id,
        "grupo": m.grupo,
        "rodada": m.rodada,
        "fase": m.fase,
        "mandante": m.mandante,
        "visitante": m.visitante,
        "data": m.data,
        "gols_mandante": m.gols_mandante,
        "gols_visitante": m.gols_visitante,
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
        self._knockout_matches: list[Match] = [
            _match_from_dict(d) for d in self.state.knockout_matches
        ]
        self._apply_scores_to_matches()

    def _apply_scores_to_matches(self) -> None:
        for m in self.all_matches():
            if m.id in self.state.scores:
                s = self.state.scores[m.id]
                m.gols_mandante = s["gols_mandante"]
                m.gols_visitante = s["gols_visitante"]

    def all_matches(self) -> list[Match]:
        return self.group_matches() + self._knockout_matches

    def match_by_id(self, match_id: str) -> Match | None:
        for m in self.all_matches():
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

    def current_knockout_matches(self) -> list[Match]:
        """Jogos ativos do mata-mata (semi ou final)."""
        if self.state.knockout_round == "semi":
            return [m for m in self._knockout_matches if m.fase == "semi"]
        if self.state.knockout_round == "final":
            return [m for m in self._knockout_matches if m.fase == "final"]
        return []

    def current_active_matches(self) -> list[Match]:
        """Jogos em que o usuário pode informar placar agora."""
        if self.state.knockout_round in ("semi", "final"):
            return self.current_knockout_matches()
        if not self.state.groups_finished:
            return self.current_round_matches()
        return []

    def max_group_round(self) -> int:
        return max((m.rodada or 0 for m in self.group_matches()), default=3)

    def set_score(
        self, match_id: str, gols_mandante: int, gols_visitante: int
    ) -> str | None:
        """
        Registra placar de um jogo (grupos ou mata-mata).

        Returns:
            Código do vencedor nos pênaltis se mata-mata empatado; None caso contrário.
        """
        if gols_mandante < 0 or gols_visitante < 0:
            raise ValueError("Placar não pode ser negativo")
        match = self.match_by_id(match_id)
        if match is None:
            raise KeyError(f"Jogo não encontrado: {match_id}")
        if match.fase == "grupos":
            if self.state.groups_finished:
                raise ValueError("A fase de grupos já foi encerrada.")
        elif self.state.knockout_round == "complete":
            raise ValueError("O torneio já foi encerrado.")
        elif self.state.knockout_round == "none":
            raise ValueError("O mata-mata ainda não começou.")

        self.state.scores[match_id] = {
            "gols_mandante": gols_mandante,
            "gols_visitante": gols_visitante,
        }
        match.gols_mandante = gols_mandante
        match.gols_visitante = gols_visitante

        if match.fase == "grupos":
            return None

        if gols_mandante == gols_visitante:
            return resolve_match(match, self.state.penalty_winners)

        self.state.penalty_winners.pop(match_id, None)
        return None

    def can_advance_round(self) -> bool:
        """True se todos os jogos da rodada de grupos atual têm placar."""
        if self.state.groups_finished:
            return False
        current = self.current_round_matches()
        if not current:
            return False
        return all(m.is_played for m in current)

    def can_advance_knockout(self) -> bool:
        if self.state.knockout_round == "semi":
            semis = [m for m in self._knockout_matches if m.fase == "semi"]
            return bool(semis) and all(m.is_played for m in semis)
        if self.state.knockout_round == "final":
            finals = [m for m in self._knockout_matches if m.fase == "final"]
            return bool(finals) and finals[0].is_played
        return False

    def can_advance(self) -> bool:
        if self.state.knockout_round in ("semi", "final"):
            return self.can_advance_knockout()
        if not self.state.groups_finished:
            return self.can_advance_round()
        return False

    def next_round(self) -> str:
        """
        Avança rodada de grupos ou fase do mata-mata.

        Returns:
            'advanced' | 'groups_complete' | 'knockout_final' | 'tournament_complete' | 'blocked'
        """
        if self.state.knockout_round == "semi":
            return self._advance_from_semi()
        if self.state.knockout_round == "final":
            return self._advance_from_final()
        if self.state.groups_finished:
            return "blocked"
        if not self.can_advance_round():
            return "blocked"

        if self.state.rodada_atual < self.max_group_round():
            self.state.rodada_atual += 1
            return "advanced"

        self.state.groups_finished = True
        return "groups_complete"

    def start_knockout(self) -> None:
        """Inicia mata-mata MVP após fase de grupos."""
        if not self.state.groups_finished:
            raise ValueError("Encerre a fase de grupos antes do mata-mata.")
        if self.state.knockout_round != "none":
            return

        qualified = self.get_qualified_teams()
        self._knockout_matches = build_mini_bracket(qualified)
        self.state.knockout_round = "semi"
        self.state.fase_atual = Phase.SEMI
        self._sync_knockout_to_state()

    def _advance_from_semi(self) -> str:
        if not self.can_advance_knockout():
            return "blocked"
        semis = [m for m in self._knockout_matches if m.fase == "semi"]
        final = create_final_from_semis(semis, self.state.penalty_winners)
        self._knockout_matches.append(final)
        self.state.knockout_round = "final"
        self.state.fase_atual = Phase.FINAL
        self._sync_knockout_to_state()
        return "knockout_final"

    def _advance_from_final(self) -> str:
        if not self.can_advance_knockout():
            return "blocked"
        self.state.knockout_round = "complete"
        self.state.fase_atual = Phase.FINAL
        return "tournament_complete"

    def _sync_knockout_to_state(self) -> None:
        self.state.knockout_matches = [_match_to_dict(m) for m in self._knockout_matches]

    def is_groups_phase_complete(self) -> bool:
        return self.state.groups_finished

    def is_tournament_complete(self) -> bool:
        return self.state.knockout_round == "complete"

    def get_group_table(self, group_id: str) -> list[GroupStanding]:
        return compute_group_table(
            group_id,
            self.group_matches(),
            self.teams,
        )

    def get_all_group_tables(self) -> dict[str, list[GroupStanding]]:
        return {g: self.get_group_table(g) for g in self.tournament.groups}

    def get_qualified_teams(self) -> dict[str, list[tuple[int, str]]]:
        result: dict[str, list[tuple[int, str]]] = {}
        for group_id in self.tournament.groups:
            table = self.get_group_table(group_id)
            result[group_id] = [
                (pos, row.team_code) for pos, row in enumerate(table[:2], start=1)
            ]
        return result

    def get_champion(self) -> str | None:
        if not self.is_tournament_complete():
            return None
        final = next(m for m in self._knockout_matches if m.id == "FINAL")
        return resolve_match(final, self.state.penalty_winners)

    def pending_matches_count(self) -> int:
        return sum(1 for m in self.current_active_matches() if not m.is_played)

    def team_name(self, code: str) -> str:
        team = self.teams.get(code)
        return team.name if team else code

    def to_dict(self) -> dict:
        self._sync_knockout_to_state()
        return {
            "tournament_file": self.state.tournament_file,
            "fase_atual": self.state.fase_atual.value,
            "rodada_atual": self.state.rodada_atual,
            "groups_finished": self.state.groups_finished,
            "knockout_round": self.state.knockout_round,
            "scores": self.state.scores,
            "penalty_winners": self.state.penalty_winners,
            "knockout_matches": self.state.knockout_matches,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Simulation:
        tournament = load_tournament(data["tournament_file"])
        state = SimulationState(
            tournament_file=data["tournament_file"],
            fase_atual=Phase(data.get("fase_atual", Phase.GROUPS.value)),
            rodada_atual=data.get("rodada_atual", 1),
            groups_finished=data.get("groups_finished", False),
            knockout_round=data.get("knockout_round", "none"),
            scores=data.get("scores", {}),
            penalty_winners=data.get("penalty_winners", {}),
            knockout_matches=data.get("knockout_matches", []),
        )
        return cls(tournament=tournament, state=state)
