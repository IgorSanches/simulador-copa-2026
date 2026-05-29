# Estrutura de desenvolvimento — Simulador Copa do Mundo 2026

Guia mestre para implementar o simulador: motor em Python, CLI primeiro, interface web depois.

---

## 1. Visão e escopo

| Item | Valor |
|------|-------|
| Torneio | FIFA World Cup 2026 (México, Canadá, EUA) |
| Seleções | 48 |
| Grupos | 12 (A–L), 4 times cada |
| Jogos na fase de grupos | 72 (3 por time) |
| Classificados ao mata-mata | 32 (24 automáticos + 8 melhores 3º) |
| Total de jogos | 104 |

**Comportamento do simulador**

- O usuário informa placares **por rodada** (rodada 1 → 2 → 3 na fase de grupos).
- O motor calcula classificação com **regras FIFA** (confronto direto, saldo, etc.).
- No mata-mata, o placar informado é tratado como resultado após 90 minutos.
- **Empate no mata-mata** → vencedor definido por **pênaltis simulados** (`random.choice` entre mandante e visitante).

**Stack**

| Camada | Tecnologia | Fases |
|--------|------------|-------|
| Motor | Python 3.11+ (stdlib nas fases 0–4) | 0–5 |
| Interface v1 | CLI (`src/cli.py`) | 1–4 |
| Interface v2 | FastAPI + HTML/CSS/JS | 5 |
| Dados | JSON estático em `data/` | Todas |
| Testes | `pytest` (opcional) | 2+ |

---

## 2. Árvore de diretórios

```
Simulador Copa do mundo com Cursor/
├── docs/
│   └── ESTRUTURA.md              # este arquivo
├── data/
│   ├── README.md
│   ├── teams.json
│   ├── groups/
│   │   ├── mvp_2grupos.json      # Fase 1–3
│   │   └── copa_2026.json        # Fase 4 (a preencher)
│   ├── bracket/
│   │   ├── round_of_32_base.json
│   │   └── anexo_c_495.json      # Fase 4 (495 entradas)
│   └── saves/                    # estado do usuário (.gitignore)
├── src/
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
├── web/                          # Fase 5
│   ├── api/main.py
│   └── static/
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 3. Fases de desenvolvimento

Siga esta ordem. Não pule fases sem cumprir o **Definition of Done (DoD)**.

### Fase 0 — Esqueleto

**Escopo:** pastas, modelos, loader, JSON MVP, documentação.

**DoD**

- [x] Estrutura de pastas criada
- [x] `src/models.py` e `src/loader.py` carregam `mvp_2grupos.json` sem erro
- [x] `python -m src.cli` exibe mensagem de “em construção” ou menu mínimo

### Fase 1 — CLI + 2 grupos (MVP)

**Escopo:** 12 jogos (grupos A e B fictícios ou oficiais), 3 rodadas, classificação **simples**: pontos → saldo geral → gols marcados.

**DoD**

- [x] Usuário vê jogos da rodada atual
- [x] Usuário digita placares; validação (números ≥ 0)
- [x] Tabela do grupo atualizada após cada jogo
- [x] Botão/comando “avançar rodada” só quando todos os jogos da rodada têm placar
- [x] Após rodada 3, exibe 1º e 2º de cada grupo (sem 3º colocados ainda)

### Fase 2 — Desempate FIFA no grupo

**Escopo:** critérios completos para times empatados no mesmo grupo.

**DoD**

- [ ] Passo 1: pontos H2H → saldo H2H → gols H2H (com reaplicação se 3+ empatados)
- [ ] Passo 2: saldo geral → gols gerais → fair play
- [ ] Passo 3: ranking FIFA (`teams.json`)
- [ ] Testes em `tests/test_standings.py` com casos de empate duplo e triplo

### Fase 3 — Mini mata-mata

**Escopo:** 4 classificados (2 grupos × top 2) → chave reduzida (semi + final ou 2 jogos de “oitavas”).

**DoD**

- [ ] Transição automática de “grupos” para “mata-mata”
- [ ] Empate → `penalties.resolve()` com indicador `(p)` no vencedor
- [ ] Campeão do mini-torneio exibido no CLI

### Fase 4 — Copa 2026 completa

**Escopo:** 72 jogos, 8 melhores 3º, Anexo C, 32 avos → final + 3º lugar.

**DoD**

- [ ] `data/groups/copa_2026.json` com 72 jogos (datas e confrontos oficiais)
- [ ] `third_place.py` ranqueia 12 terceiros e seleciona 8
- [ ] `anexo_c_495.json` com lookup por chave alfabética dos 8 grupos com 3º classificado
- [ ] Chave completa até a final
- [ ] 104 jogos contabilizados no fluxo

### Fase 5 — Interface web

**Escopo:** FastAPI + front estático.

**DoD**

- [ ] Endpoints documentados na seção 8 funcionando
- [ ] Página lista jogos da rodada com inputs numéricos
- [ ] Classificação e chave atualizam via API
- [ ] Mesma lógica que o CLI (sem duplicar regras FIFA no JS)

---

## 4. Modelo de dados (contratos JSON)

### 4.1 Jogo (`Match`)

Arquivo: `data/groups/*.json` — array `matches`.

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

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `id` | string | Único. Grupos: `{Grupo}{n}` (ex. `A1`). Mata-mata: `R32-01`, `R16-01`, `QF-01`, `SF-01`, `FINAL` |
| `fase` | string | `grupos`, `round_of_32`, `round_of_16`, `quarter`, `semi`, `third_place`, `final` |
| `gols_*` | int \| null | Preenchido durante a simulação |

### 4.2 Seleção (`Team`)

Arquivo: `data/teams.json` — array `teams`.

```json
{
  "code": "BRA",
  "name": "Brasil",
  "fifa_ranking": 5,
  "fair_play": 0
}
```

`fair_play` pode ser atualizado por jogo (cartões) na Fase 2+.

### 4.3 Pacote de torneio

```json
{
  "tournament": "FIFA World Cup 2026",
  "groups": ["A", "B"],
  "teams": ["MEX", "RSA", "KOR", "CZE", "CAN", "BIH", "QAT", "SUI"],
  "matches": []
}
```

### 4.4 Estado salvo

Arquivo: `data/saves/simulacao.json` (gerado em runtime).

```json
{
  "tournament_file": "groups/mvp_2grupos.json",
  "fase_atual": "grupos",
  "rodada_atual": 2,
  "scores": {
    "A1": { "gols_mandante": 2, "gols_visitante": 1 }
  },
  "penalty_winners": {
    "R32-01": "BRA"
  },
  "group_standings": {},
  "knockout_bracket": []
}
```

---

## 5. Regras de negócio (FIFA 2026)

### 5.1 Pontuação na fase de grupos

- Vitória: 3 pontos
- Empate: 1 ponto cada
- Derrota: 0 pontos

### 5.2 Desempate no mesmo grupo (times empatados em pontos)

**Passo 1 — confronto direto** (entre os empatados):

1. Maior número de pontos nos jogos entre eles
2. Saldo de gols nos jogos entre eles
3. Gols marcados nos jogos entre eles

Se 3 ou mais times empatados e o passo 1 não separar todos, **reaplicar** 1–3 apenas entre os que continuam empatados.

**Passo 2 — todos os jogos do grupo** (se ainda empatados):

4. Saldo de gols em todos os jogos do grupo
5. Gols marcados em todos os jogos do grupo
6. Fair play (cartões: −1 amarelo, −3 segundo amarelo, −4 vermelho direto)

**Passo 3:**

7. Ranking FIFA (`fifa_ranking` menor = melhor posição)

### 5.3 Oito melhores terceiros colocados

Sem confronto direto entre grupos. Ordem:

1. Pontos → 2. Saldo → 3. Gols → 4. Fair play → 5. Ranking FIFA

Os **4 piores** terceiros ficam de fora.

### 5.4 Round of 32 — Anexo C (495 cenários)

- Existem C(12,8) = **495** combinações de quais 8 grupos enviam o 3º colocado.
- Chave do lookup: letras dos 8 grupos **em ordem alfabética** (ex.: `CDEFGIKL`).
- Valor: mapa de slot → time (ex.: `"1A": "3E"` = 1º do A enfrenta 3º do E).
- Fonte: Anexo C do [Regulations for the FIFA World Cup 26](https://www.wk2026voetbal.nl/wk-2026-reglement.pdf).

### 5.5 Mata-mata

```
se gols_mandante > gols_visitante → mandante vence
se gols_mandante < gols_visitante → visitante vence
se empate → penalties.resolve(mandante, visitante, seed=match_id)
```

Não simular prorrogação nem placar de pênaltis na v1.

---

## 6. Módulos Python — responsabilidades

| Módulo | Fase | Funções principais |
|--------|------|-------------------|
| `models.py` | 0 | `Team`, `Match`, `GroupStanding`, `Phase`, `SimulationState` |
| `loader.py` | 0 | `load_tournament(path)`, `load_teams()`, `save_state()`, `load_state()` |
| `standings.py` | 1–2 | `compute_group_table(group, matches, teams)` |
| `standings.py` | 2 | `rank_teams_fifa(tied, matches, teams)` |
| `third_place.py` | 4 | `rank_third_places(all_groups)`, `qualifying_eight()` |
| `bracket.py` | 4 | `third_place_combination_key(groups)`, `build_round_of_32(...)` |
| `penalties.py` | 3 | `resolve(home, away, seed=None)` |
| `knockout.py` | 3–4 | `resolve_match(match)`, `advance_round(bracket)` |
| `simulation.py` | 1+ | `set_score`, `can_advance_round`, `next_round`, `current_matches` |
| `cli.py` | 1+ | Menu; **sem** lógica FIFA — só chama `simulation` |

### Fluxo de dependências

```mermaid
flowchart LR
  cli --> simulation
  simulation --> loader
  simulation --> standings
  simulation --> third_place
  simulation --> bracket
  simulation --> knockout
  knockout --> penalties
  standings --> models
  bracket --> third_place
```

---

## 7. Fluxo do usuário (CLI)

```mermaid
stateDiagram-v2
  [*] --> MenuPrincipal
  MenuPrincipal --> VerJogosRodada: opcao_ver_jogos
  VerJogosRodada --> InserirPlacar: opcao_placar
  InserirPlacar --> VerJogosRodada
  VerJogosRodada --> VerTabelas: opcao_tabelas
  VerTabelas --> MenuPrincipal
  MenuPrincipal --> AvancarRodada: opcao_avancar
  AvancarRodada --> MenuPrincipal: faltam_placares
  AvancarRodada --> ProximaRodada: ok
  ProximaRodada --> MenuPrincipal: ainda_grupos
  ProximaRodada --> MataMata: fim_grupos
  MataMata --> MenuPrincipal
  MenuPrincipal --> [*]: opcao_sair
```

**Comandos sugeridos no menu**

1. Ver jogos da rodada atual  
2. Informar placar de um jogo  
3. Ver classificação dos grupos  
4. Avançar rodada / fase (ao concluir com sucesso, **salva automaticamente** em `data/saves/simulacao.json`)  
5. Salvar simulação (`data/saves/simulacao.json`)  
6. Carregar simulação salva (pergunta antes de substituir progresso não salvo)  
0. Sair  

Ao iniciar o programa, se existir arquivo salvo, também é oferecido carregar automaticamente.

---

## 8. API web planejada (Fase 5)

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/state` | Fase, rodada, lista de jogos pendentes |
| GET | `/api/matches?rodada=1` | Jogos filtrados |
| POST | `/api/matches/{id}/score` | Body: `{ "gols_mandante": 2, "gols_visitante": 1 }` |
| GET | `/api/standings/{group}` | Tabela do grupo |
| POST | `/api/advance-round` | Avança se todos os placares preenchidos |
| GET | `/api/bracket` | Chave do mata-mata |

Front em `web/static/`: inputs numéricos, fetch à API, sem reimplementar desempate no JavaScript.

---

## 9. Convenções de código

- Códigos de seleção: **3 letras** (`BRA`, `MEX`, `USA`).
- Type hints em todas as funções públicas de `src/`.
- Docstring em cada módulo indicando **fase** em que deve ser implementado.
- Lógica FIFA apenas em `standings`, `third_place`, `bracket`, `knockout`, `penalties`.
- Commits sugeridos: `fase-1: tabela simples`, `fase-2: desempate h2h`, etc.

---

## 10. Fontes oficiais

- [FIFA — grupos e tie-breakers 2026](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers)
- [Regulations for the FIFA World Cup 26 (PDF)](https://www.wk2026voetbal.nl/wk-2026-reglement.pdf) — Anexo C (495 combinações)
- Calendário oficial FIFA para preencher `copa_2026.json`

---

## 11. Como obter o Anexo C (Fase 4)

1. Extrair tabelas do PDF oficial ou usar dataset comunitário (ex.: artigos DEV sobre encoding das 495 combinações).
2. Gerar JSON: chave = 8 letras ordenadas; valor = objeto `{ "1A": "3E", ... }`.
3. Validar com um cenário conhecido da FIFA antes de integrar ao `bracket.py`.

---

## 12. Comandos úteis

```bash
# Ambiente virtual (recomendado)
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Rodar CLI (após Fase 1)
python -m src.cli

# Testes (após Fase 2)
pip install pytest
pytest tests/

# Web (Fase 5)
uvicorn web.api.main:app --reload
```

---

*Última atualização: estrutura inicial do projeto (Fase 0).*
