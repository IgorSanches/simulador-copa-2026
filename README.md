# Simulador Copa do Mundo 2026

**Versão 0.2.0** — simulador de resultados da Copa FIFA 2026: fase de grupos com desempate FIFA, mini mata-mata (semi + final) e pênaltis simulados em caso de empate.

## Status do projeto

| Fase | Status | Entregável |
|------|--------|------------|
| 0 — Esqueleto | Concluída | Estrutura, modelos, dados MVP |
| 1 — CLI + grupos MVP | Concluída | 2 grupos, 12 jogos, persistência |
| 2 — Desempate FIFA | **Concluída** | H2H, saldo geral, fair play, ranking |
| 3 — Mini mata-mata | **Concluída** | SF-01, SF-02, FINAL; campeão |
| 4 — Copa completa | Pendente | 48 times, Anexo C, 32 avos |
| 5 — Web | Pendente | FastAPI + HTML/CSS/JS |

**Na v0.2.0:** grupos + semifinais + final no terminal, com save/load e auto-save.

## Documentação

| Arquivo | Conteúdo |
|---------|----------|
| [docs/USO_CLI.md](docs/USO_CLI.md) | **Guia do usuário** — menu, fluxo completo |
| [docs/AULA_SISTEMA.txt](docs/AULA_SISTEMA.txt) | Aula do sistema (professor/aluno) |
| [docs/ESTRUTURA.md](docs/ESTRUTURA.md) | Desenvolvimento, fases, arquitetura |
| [docs/PUBLICAR_GITHUB.md](docs/PUBLICAR_GITHUB.md) | Git e GitHub |

## Como rodar

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m src.cli
```

### Fluxo resumido

1. Informar placares dos jogos de grupos (`A1`…`B6`) por rodada.
2. Opção **4** avança rodadas (auto-save); após rodada 3 inicia **mata-mata**.
3. Semifinais `SF-01` (1ºA×2ºB), `SF-02` (1ºB×2ºA) → opção **4** gera a **FINAL**.
4. Placar da final → campeão (empate decide nos pênaltis, indicado com `(p)`).

### Menu

| Opção | Ação |
|-------|------|
| **1** | Ver jogos da fase atual (grupos / semi / final) |
| **2** | Informar placar (`A1`, `SF-01`, `FINAL`, …) |
| **3** | Classificação dos grupos (regras FIFA) |
| **4** | Avançar rodada ou fase (auto-save) |
| **5** / **6** | Salvar / carregar `data/saves/simulacao.json` |
| **0** | Sair |

## Testes

```powershell
python -m unittest discover -s tests -v
```

## Versão

- Código: `src/__init__.py` → `__version__ = "0.2.0"`
- Tag Git sugerida: `v0.2.0`

## Próximo passo

**Fase 4** — Copa 2026 completa (72 jogos, 8 melhores terceiros). Ver [docs/ESTRUTURA.md](docs/ESTRUTURA.md).
