# Simulador Copa do Mundo 2026

Simulador de resultados da Copa do Mundo FIFA 2026: placares por rodada, classificação com regras FIFA e mata-mata com desempate por pênaltis simulados.

## Documentação

Guia completo de desenvolvimento: [docs/ESTRUTURA.md](docs/ESTRUTURA.md)

## Requisitos

- Python 3.11+

## Como rodar (CLI)

```bash
python -m venv .venv
.venv\Scripts\activate
python -m src.cli
```

**Fase 1:** menu com placares, tabelas, avançar rodada (1→2→3). A opção **4** salva automaticamente ao avançar; **5** salva manualmente; **6** carrega `data/saves/simulacao.json` (também oferecido ao abrir o programa).

```bash
python -m pytest tests/ -q
```

## Estrutura rápida

- `data/` — JSON de times, jogos e chaves
- `src/` — motor Python
- `tests/` — testes automatizados (Fase 2+)
- `web/` — API e front (Fase 5)
