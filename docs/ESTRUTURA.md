# Estrutura de desenvolvimento — Simulador Copa do Mundo 2026

Guia mestre para implementar e manter o simulador: motor em Python, CLI primeiro, interface web depois.

**Versão atual do projeto:** `0.2.0` (Fases 0–3 concluídas)

---

## 0. Status de implementação (v0.2.0)

### Implementado

| Área | Detalhe |
|------|---------|
| **Dados MVP** | Grupos A e B, 12 jogos em `data/groups/mvp_2grupos.json` |
| **CLI** | Menu 0–6; grupos + mata-mata (semi + final) |
| **Classificação** | Desempate FIFA 2026 em `standings.py` |
| **Mata-mata MVP** | `SF-01`, `SF-02`, `FINAL`; campeão; pênaltis `(p)` |
| **Persistência** | Save/load inclui `knockout_round` e `knockout_matches` |
| **Auto-save** | Ao avançar rodada ou fase (opção 4) |
| **Testes** | 16 testes (`unittest`), incluindo fluxo até campeão |

### Pendente

| Área | Fase |
|------|------|
| 48 times, 72 jogos, 8 melhores 3º, Anexo C | 4 |
| API FastAPI + front HTML | 5 |

---

## 1. Visão e escopo

| Item | Valor (Copa 2026 completa) | MVP atual (v0.2.0) |
|------|---------------------------|---------------------|
| Seleções | 48 | 8 (grupos A e B) |
| Grupos | 12 (A–L) | 2 (A, B) |
| Jogos na fase de grupos | 72 | 12 |
| Classificados ao mata-mata | 32 | 4 (top 2 × 2 grupos) |
| Total de jogos | 104 | 15 (12 grupos + 3 knockout) |

**Comportamento alvo do simulador**

- Usuário informa placares **por rodada** (rodada 1 → 2 → 3 na fase de grupos).
- Motor calcula classificação com **regras FIFA** (H2H, geral, fair play, ranking).
- No mata-mata (Fase 3+), placar = resultado após 90 min; **empate** → `penalties.resolve()` (sorteio reproduzível com `seed=match_id`).

**Stack**

| Camada | Tecnologia | Status |
|--------|------------|--------|
| Motor | Python 3.11+ (stdlib fases 0–4) | Ativo |
| Interface | CLI (`src/cli.py`) | Fase 1 OK |
| Interface web | FastAPI + HTML/CSS/JS | Esqueleto em `web/` |
| Dados | JSON em `data/` | MVP + placeholders |
| Testes | `unittest` (stdlib) | Fase 1 OK |

---

## 2. Árvore de diretórios

```
Simulador Copa do mundo com Cursor/
├── docs/
│   ├── ESTRUTURA.md              # este arquivo
│   ├── USO_CLI.md                # guia do usuário (CLI)
│   └── PUBLICAR_GITHUB.md        # Git e GitHub
├── data/
│   ├── README.md
│   ├── teams.json
│   ├── groups/
│   │   ├── mvp_2grupos.json      # em uso (Fase 1)
│   │   └── copa_2026.json        # placeholder Fase 4
│   ├── bracket/
│   │   ├── round_of_32_base.json
│   │   └── anexo_c_495.json
│   └── saves/                    # simulacao.json (.gitignore)
├── src/
│   ├── __init__.py               # __version__ = "0.2.0"
│   ├── __main__.py
│   ├── models.py
│   ├── loader.py
│   ├── standings.py
│   ├── third_place.py
│   ├── bracket.py
│   ├── knockout.py
│   ├── penalties.py
│   ├── simulation.py
│   └── cli.py
├── tests/
│   ├── test_standings.py
│   ├── test_simulation.py
│   ├── test_knockout.py
│   └── test_third_place.py
├── web/
│   ├── api/main.py
│   └── static/
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 3. Fases de desenvolvimento

### Fase 0 — Esqueleto — concluída

- [x] Estrutura de pastas e `docs/ESTRUTURA.md`
- [x] `models.py`, `loader.py`, JSON MVP
- [x] CLI mínima

### Fase 1 — CLI + 2 grupos (MVP) — concluída

- [x] 12 jogos, 3 rodadas, tabela (pontos → saldo → gols)
- [x] Menu: jogos, placar, tabelas, avançar rodada
- [x] Salvar (5), carregar (6 + ao iniciar), auto-save na opção 4
- [x] Classificados 1º/2º ao encerrar grupos
- [x] Testes `test_simulation`, `test_standings`

### Fase 2 — Desempate FIFA no grupo — concluída

- [x] `rank_teams_fifa()` e integração em `compute_group_table`
- [x] H2H com reaplicação; saldo geral; fair play; ranking FIFA
- [x] Testes empate duplo/triplo

### Fase 3 — Mini mata-mata — concluída

- [x] `build_mini_bracket()`, `create_final_from_semis()`
- [x] CLI: semi/final, campeão, `(p)` nos pênaltis
- [x] Estado `knockout_round` persistido no save

### Fase 4 — Copa 2026 completa — pendente

- [ ] `copa_2026.json` (72 jogos)
- [ ] 8 melhores 3º, `anexo_c_495.json` completo
- [ ] 32 avos → final

### Fase 5 — Interface web — pendente

- [ ] Endpoints seção 8; front sem duplicar regras FIFA

---

## 4. Modelo de dados (contratos JSON)

### 4.1 Jogo (`Match`)

```json
{
  "id": "A1",
  "grupo": "A",
  "rodada": 1,
  "fase": "grupos",
  "mandante": "MEX",
  "visitante": "RSA",
  "data": "2026-06-11",
  "gols_mandante": null,
  "gols_visitante": null
}
```

### 4.2 Seleção (`Team`) — `data/teams.json`

```json
{
  "code": "MEX",
  "name": "México",
  "fifa_ranking": 14,
  "fair_play": 0
}
```

### 4.3 Estado salvo — `data/saves/simulacao.json`

Gerado por `Simulation.to_dict()`; **não versionado no Git**.

```json
{
  "tournament_file": "groups/mvp_2grupos.json",
  "fase_atual": "grupos",
  "rodada_atual": 2,
  "groups_finished": false,
  "scores": {
    "A1": { "gols_mandante": 2, "gols_visitante": 1 }
  },
  "penalty_winners": {}
}
```

| Campo | Descrição |
|-------|-----------|
| `tournament_file` | Caminho relativo em `data/` |
| `fase_atual` | `grupos`, `round_of_32`, … (enum `Phase`) |
| `rodada_atual` | 1–3 na fase de grupos |
| `groups_finished` | `true` após rodada 3 avançada com sucesso |
| `scores` | Placares por `match_id` |
| `penalty_winners` | Vencedor por pênaltis (mata-mata, Fase 3+) |

---

## 5. Regras de negócio (FIFA 2026)

### 5.1 Pontuação (grupos)

Vitória 3 pts · Empate 1 pt · Derrota 0 pt

### 5.2 Desempate no grupo

**v0.1.0 (implementado):** pontos → saldo geral → gols marcados.

**Fase 2 (regulamento completo):**

1. H2H: pontos, saldo, gols entre empatados (reaplicar se 3+ times)
2. Geral: saldo, gols, fair play
3. Ranking FIFA

### 5.3 Oito melhores 3º — Fase 4

Pontos → saldo → gols → fair play → ranking (sem H2H entre grupos).

### 5.4 Anexo C — Fase 4

495 combinações C(12,8); lookup em `anexo_c_495.json`.

### 5.5 Mata-mata — Fase 3+

Maior placar vence; empate → `penalties.resolve(mandante, visitante, seed=match_id)`.

---

## 6. Módulos Python

| Módulo | Status v0.1.0 | Responsabilidade |
|--------|---------------|------------------|
| `models.py` | OK | `Team`, `Match`, `GroupStanding`, `Phase`, `SimulationState` |
| `loader.py` | OK | JSON, `save_state`, `load_state` |
| `standings.py` | Parcial | `compute_group_table` (simples); `rank_teams_fifa` stub Fase 2 |
| `simulation.py` | OK | Orquestração, rodadas, `to_dict`/`from_dict` |
| `cli.py` | OK | Menu; sem lógica FIFA |
| `penalties.py` | OK (isolado) | `resolve()` |
| `knockout.py` | Parcial | `resolve_match` OK; `advance_round` Fase 3 |
| `bracket.py` | Stub | Fase 3/4 |
| `third_place.py` | Stub | `combination_key` OK; ranking Fase 4 |

```mermaid
flowchart LR
  cli --> simulation
  simulation --> loader
  simulation --> standings
  simulation --> third_place
  simulation --> bracket
  simulation --> knockout
  knockout --> penalties
```

---

## 7. Fluxo do usuário (CLI v0.1.0)

```mermaid
stateDiagram-v2
  [*] --> Inicio
  Inicio --> MenuPrincipal: nova_ou_carregar_save
  MenuPrincipal --> VerJogos: opcao_1
  MenuPrincipal --> Placar: opcao_2
  MenuPrincipal --> Tabelas: opcao_3
  MenuPrincipal --> Avancar: opcao_4
  MenuPrincipal --> Salvar: opcao_5
  MenuPrincipal --> Carregar: opcao_6
  VerJogos --> MenuPrincipal
  Placar --> MenuPrincipal
  Tabelas --> MenuPrincipal
  Avancar --> AutoSave: sucesso
  AutoSave --> MenuPrincipal: nova_rodada
  AutoSave --> FimGrupos: rodada_3_ok
  FimGrupos --> MenuPrincipal
  Salvar --> MenuPrincipal
  Carregar --> MenuPrincipal
  MenuPrincipal --> [*]: opcao_0
```

**Menu**

| Opção | Comportamento |
|-------|----------------|
| 1 | Jogos da rodada atual (ou todos se grupos encerrados) |
| 2 | Placar por ID (`A1`, `B2`, …) |
| 3 | Tabelas A e B |
| 4 | Avança se rodada completa; **auto-save**; após R3 encerra grupos |
| 5 | Salva em `data/saves/simulacao.json` |
| 6 | Carrega save; confirma se há placares na sessão |
| 0 | Sair; opcional salvar |

**Ao iniciar:** se `simulacao.json` existir, pergunta carregar (s/n).

---

## 8. API web planejada (Fase 5)

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/state` | Fase, rodada, pendentes |
| GET | `/api/matches?rodada=1` | Jogos |
| POST | `/api/matches/{id}/score` | Placar |
| GET | `/api/standings/{group}` | Tabela |
| POST | `/api/advance-round` | Avançar + auto-save |
| GET | `/api/bracket` | Chave mata-mata |

---

## 9. Convenções

- Códigos de seleção: 3 letras (`BRA`, `MEX`)
- IDs grupo: `A1`…`A6`, `B1`…`B6`; mata-mata: `R32-01`, …
- CLI sem regras FIFA — só `simulation` / `standings`
- Versão: `src/__init__.py` e tag Git `v0.1.0`

---

## 10. Fontes oficiais

- [FIFA — grupos e tie-breakers 2026](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers)
- [Regulations PDF](https://www.wk2026voetbal.nl/wk-2026-reglement.pdf) — Anexo C

---

## 11. Anexo C (Fase 4)

Ver [data/README.md](../data/README.md). Placeholder em `data/bracket/anexo_c_495.json`.

---

## 12. Comandos úteis

```powershell
# CLI
python -m src.cli

# Testes
python -m unittest discover -s tests -v

# Git (caminho típico no Windows)
& "$env:LOCALAPPDATA\Programs\Git\bin\git.exe" status
& "$env:LOCALAPPDATA\Programs\Git\bin\git.exe" log -1 --oneline
```

Publicação no GitHub: [PUBLICAR_GITHUB.md](PUBLICAR_GITHUB.md).

---

## 13. Histórico de versões

| Versão | Conteúdo |
|--------|----------|
| **0.1.0** | Fase 0+1: CLI, 2 grupos, placares, tabelas, save/load/auto-save |
| **0.2.0** | Fase 2+3: desempate FIFA, mini mata-mata (semi + final), campeão |
| *0.3.0* | (planejado) Fase 4: Copa 2026 completa |

---

*Última atualização: v0.2.0 (Fases 2 e 3 concluídas).*
