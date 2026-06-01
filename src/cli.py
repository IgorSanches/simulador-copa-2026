"""
Interface de linha de comando — Fases 1–3.

Menu: grupos, mata-mata (semi + final), salvar/carregar.
Sem lógica FIFA aqui — apenas chama simulation.py.
"""

from __future__ import annotations

from src.knockout import winner_label
from src.loader import load_state, load_tournament, save_state
from src.simulation import Simulation


def main() -> None:
    """Ponto de entrada da CLI."""
    print("=" * 50)
    print("  Simulador Copa do Mundo 2026  (v0.2.0)")
    print("=" * 50)
    print()

    sim = _ask_load_or_new()
    print(f"Torneio: {sim.tournament.name}")
    print(f"Grupos: {', '.join(sim.tournament.groups)}")
    print()

    _run_menu(sim)


def _ask_load_or_new() -> Simulation:
    saved = load_state()
    if saved and _confirm_yes("Simulação salva encontrada. Carregar? (s/n): "):
        print("Simulação carregada.\n")
        return Simulation.from_dict(saved)
    return Simulation(load_tournament())


def _run_menu(sim: Simulation) -> None:
    while True:
        _print_status(sim)
        print("--- Menu ---")
        print("1. Ver jogos da fase atual")
        print("2. Informar placar de um jogo")
        print("3. Ver classificação dos grupos")
        print("4. Avançar rodada / fase")
        print("5. Salvar simulação")
        print("6. Carregar simulação salva")
        print("0. Sair")
        opcao = input("Opção: ").strip()
        print()

        if opcao == "0":
            _offer_save_on_exit(sim)
            print("Até logo!")
            break
        if opcao == "1":
            _list_matches(sim)
        elif opcao == "2":
            _enter_score(sim)
        elif opcao == "3":
            _show_standings(sim)
        elif opcao == "4":
            _advance(sim)
        elif opcao == "5":
            _save_simulation(sim)
        elif opcao == "6":
            sim = _load_simulation(sim)
        else:
            print("Opção inválida.\n")


def _print_status(sim: Simulation) -> None:
    if sim.is_tournament_complete():
        print("Status: torneio encerrado — campeão definido")
    elif sim.state.knockout_round == "semi":
        pend = sim.pending_matches_count()
        print(f"Status: semifinais ({pend} jogo(s) sem placar)")
    elif sim.state.knockout_round == "final":
        pend = sim.pending_matches_count()
        print(f"Status: final ({pend} jogo(s) sem placar)")
    elif sim.state.groups_finished and sim.state.knockout_round == "none":
        print("Status: grupos encerrados — use opção 4 para iniciar o mata-mata")
    elif sim.is_groups_phase_complete():
        print("Status: fase de grupos encerrada")
    else:
        pend = sim.pending_matches_count()
        print(
            f"Status: rodada {sim.state.rodada_atual} de {sim.max_group_round()} "
            f"({pend} jogo(s) sem placar nesta rodada)"
        )
    print()


def _list_matches(sim: Simulation) -> None:
    if sim.is_tournament_complete():
        print("Todos os jogos do torneio:\n")
        jogos = sorted(sim.all_matches(), key=lambda m: (m.fase, m.id))
    elif sim.state.knockout_round in ("semi", "final"):
        jogos = sim.current_knockout_matches()
        fase = "semifinal" if sim.state.knockout_round == "semi" else "final"
        print(f"Jogos da {fase}:\n")
        if not jogos:
            print("Nenhum jogo nesta fase.\n")
            return
    elif sim.state.groups_finished:
        print("Fase de grupos — todos os jogos:\n")
        jogos = sorted(sim.group_matches(), key=lambda m: (m.rodada or 0, m.id))
    else:
        jogos = sim.current_round_matches()
        if not jogos:
            print("Nenhum jogo nesta rodada.\n")
            return
        print(f"Jogos da rodada {sim.state.rodada_atual}:\n")

    for j in jogos:
        placar = (
            f"{j.gols_mandante} x {j.gols_visitante}"
            if j.is_played
            else "— x —"
        )
        extra = ""
        if j.is_played and j.id in sim.state.penalty_winners:
            w = sim.state.penalty_winners[j.id]
            extra = f"  -> {sim.team_name(w)} (p)"
        grupo = f"Grupo {j.grupo} | " if j.grupo else ""
        fase = f"{j.fase} | " if j.fase != "grupos" else ""
        print(
            f"  [{j.id}] {fase}{grupo}{sim.team_name(j.mandante)} "
            f"{placar} {sim.team_name(j.visitante)}{extra}"
        )
    print()


def _enter_score(sim: Simulation) -> None:
    if sim.is_tournament_complete():
        print("O torneio já foi encerrado.\n")
        return

    if sim.state.groups_finished and sim.state.knockout_round == "none":
        print("Use a opção 4 para iniciar o mata-mata antes de novos placares eliminatórios.\n")
        return

    match_id = input("ID do jogo (ex.: A1, SF-01, FINAL): ").strip().upper()
    match = sim.match_by_id(match_id)
    if match is None:
        print(f"Jogo '{match_id}' não encontrado.\n")
        return

    if match.fase == "grupos" and sim.state.groups_finished:
        print("A fase de grupos já foi encerrada.\n")
        return

    rodada = f"rodada {match.rodada}" if match.rodada else match.fase
    print(
        f"{sim.team_name(match.mandante)} x {sim.team_name(match.visitante)} ({rodada})"
    )

    try:
        gols_m = _read_non_negative_int("Gols do mandante: ")
        gols_v = _read_non_negative_int("Gols do visitante: ")
        penalty_winner = sim.set_score(match_id, gols_m, gols_v)
        print(f"Placar registrado: {gols_m} x {gols_v}")
        if penalty_winner is not None:
            print(
                f"Empate — vencedor nos pênaltis: "
                f"{sim.team_name(penalty_winner)} ({penalty_winner}) (p)"
            )
        print()
    except (ValueError, KeyError) as e:
        print(f"Erro: {e}\n")


def _read_non_negative_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value < 0:
                print("Informe um número inteiro maior ou igual a zero.")
                continue
            return value
        except ValueError:
            print("Informe um número inteiro válido.")


def _show_standings(sim: Simulation) -> None:
    tables = sim.get_all_group_tables()
    if not any(tables[g] and tables[g][0].played > 0 for g in tables):
        print("Nenhum jogo disputado ainda — tabelas vazias.\n")
        return

    for group_id in sim.tournament.groups:
        table = tables[group_id]
        print(f"Grupo {group_id}")
        print(f"  {'#':<3} {'Time':<22} {'P':>3} {'J':>3} {'V':>3} {'E':>3} {'D':>3} {'SG':>4} {'GP':>3}")
        for i, row in enumerate(table, start=1):
            name = sim.team_name(row.team_code)
            print(
                f"  {i:<3} {name:<22} {row.points:>3} {row.played:>3} "
                f"{row.wins:>3} {row.draws:>3} {row.losses:>3} "
                f"{row.goal_difference:>4} {row.goals_for:>3}"
            )
        print()
    print("(Ordenação: regras FIFA 2026 — pontos, confronto direto, saldo, gols, fair play, ranking)\n")


def _advance(sim: Simulation) -> None:
    if sim.is_tournament_complete():
        _show_champion(sim)
        return

    if sim.state.groups_finished and sim.state.knockout_round == "none":
        sim.start_knockout()
        print("Mata-mata iniciado!")
        print("Semifinais: SF-01 (1ºA x 2ºB), SF-02 (1ºB x 2ºA)\n")
        _autosave(sim)
        return

    if sim.state.knockout_round in ("semi", "final"):
        if not sim.can_advance_knockout():
            pend = sim.pending_matches_count()
            print(f"Não é possível avançar: faltam placares em {pend} jogo(s).\n")
            return
        result = sim.next_round()
        if result == "knockout_final":
            print("Semifinais encerradas. Final gerada: FINAL\n")
            _autosave(sim)
        elif result == "tournament_complete":
            print("Final encerrada!\n")
            _show_champion(sim)
            _autosave(sim)
        else:
            print("Não foi possível avançar.\n")
        return

    if sim.is_groups_phase_complete() and sim.state.knockout_round != "none":
        _show_qualified(sim)
        return

    if not sim.can_advance_round():
        pend = sim.pending_matches_count()
        print(
            f"Não é possível avançar: faltam placares em {pend} jogo(s) "
            f"da rodada {sim.state.rodada_atual}.\n"
        )
        return

    result = sim.next_round()
    if result == "advanced":
        print(f"Rodada {sim.state.rodada_atual} iniciada.")
        _autosave(sim)
    elif result == "groups_complete":
        print("Fase de grupos encerrada!")
        _show_qualified(sim)
        sim.start_knockout()
        print("Mata-mata iniciado: semifinais SF-01 e SF-02.")
        _autosave(sim)
    else:
        print("Não foi possível avançar a rodada.\n")


def _show_qualified(sim: Simulation) -> None:
    qualified = sim.get_qualified_teams()
    print("Classificados (1º e 2º de cada grupo):")
    for group_id in sim.tournament.groups:
        places = qualified[group_id]
        labels = []
        for pos, code in places:
            labels.append(f"{pos}º {sim.team_name(code)} ({code})")
        print(f"  Grupo {group_id}: {', '.join(labels)}")
    print()


def _show_champion(sim: Simulation) -> None:
    champion = sim.get_champion()
    if champion is None:
        print("Campeão ainda não definido.\n")
        return
    final = sim.match_by_id("FINAL")
    if final and final.is_played:
        label = winner_label(final, sim.state.penalty_winners, sim.team_name)
        print(f"Campeão do torneio MVP: {label}\n")
    else:
        print(f"Campeão: {sim.team_name(champion)} ({champion})\n")


def _autosave(sim: Simulation) -> None:
    path = save_state(sim.to_dict())
    print(f"(Salvo automaticamente em {path.name})\n")


def _save_simulation(sim: Simulation) -> None:
    path = save_state(sim.to_dict())
    print(f"Simulação salva em: {path}\n")


def _confirm_yes(prompt: str) -> bool:
    resp = input(prompt).strip().lower()
    return resp in ("s", "sim", "y", "yes")


def _load_simulation(sim: Simulation) -> Simulation:
    saved = load_state()
    if saved is None:
        print("Nenhuma simulação salva encontrada.\n")
        return sim

    if sim.state.scores and not _confirm_yes(
        "Carregar substitui o progresso atual não salvo. Continuar? (s/n): "
    ):
        print("Carregamento cancelado.\n")
        return sim

    loaded = Simulation.from_dict(saved)
    n_scores = len(loaded.state.scores)
    if loaded.is_tournament_complete():
        print("Simulação carregada: torneio encerrado.")
    elif loaded.state.knockout_round == "semi":
        print("Simulação carregada: semifinais.")
    elif loaded.state.knockout_round == "final":
        print("Simulação carregada: final.")
    elif loaded.is_groups_phase_complete():
        print("Simulação carregada: grupos encerrados.")
    else:
        print(
            f"Simulação carregada: rodada {loaded.state.rodada_atual} "
            f"de {loaded.max_group_round()}."
        )
    print(f"Jogos com placar: {n_scores}\n")
    return loaded


def _offer_save_on_exit(sim: Simulation) -> None:
    if not sim.state.scores:
        return
    if _confirm_yes("Salvar simulação antes de sair? (s/n): "):
        _save_simulation(sim)


if __name__ == "__main__":
    main()
