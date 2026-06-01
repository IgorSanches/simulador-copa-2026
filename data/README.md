# Dados do simulador

Arquivos JSON estáticos consumidos por `src/loader.py` e `src/simulation.py`.

**Versão do projeto:** 0.1.0 — torneio ativo: `groups/mvp_2grupos.json`.

---

## Arquivos

| Arquivo | Fase | Status | Descrição |
|---------|------|--------|-----------|
| `teams.json` | 0+ | Em uso | 8 seleções do MVP (grupos A e B) + `fifa_ranking`, `fair_play` |
| `groups/mvp_2grupos.json` | 1 | **Em uso** | 2 grupos, 12 jogos, 3 rodadas |
| `groups/copa_2026.json` | 4 | Placeholder | 12 grupos, 72 jogos (a preencher) |
| `bracket/round_of_32_base.json` | 4 | Placeholder | Confrontos base 1º/2º |
| `bracket/anexo_c_495.json` | 4 | Placeholder | 495 cenários de 3º colocados |
| `saves/simulacao.json` | 1+ | Runtime | Estado da simulação (**não vai para o Git**) |
| `saves/.gitkeep` | — | Versionado | Mantém a pasta no repositório |

---

## Grupos MVP (v0.1.0)

**Arquivo:** `groups/mvp_2grupos.json`

| Grupo | Seleções (códigos) |
|-------|-------------------|
| A | MEX, RSA, KOR, CZE |
| B | CAN, BIH, QAT, SUI |

- **12 jogos:** 4 por rodada (2 no A + 2 no B)
- IDs: `A1`–`A6`, `B1`–`B6`
- Nomes completos em `teams.json`

---

## Estado salvo (`saves/simulacao.json`)

Criado ao:

- Salvar manualmente (menu opção **5**)
- Avançar rodada com sucesso (menu opção **4** — auto-save)
- Sair com confirmação de salvar

Estrutura (ver `Simulation.to_dict()` em `src/simulation.py`):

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

Para continuar depois: opção **6** no menu ou **s** ao iniciar o programa.

---

## Fontes oficiais (Copa 2026 completa)

- [FIFA — grupos e tie-breakers](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers)
- [Regulations for the FIFA World Cup 26 (PDF)](https://www.wk2026voetbal.nl/wk-2026-reglement.pdf)

---

## Anexo C — 495 combinações (Fase 4)

Quando a fase de grupos da Copa completa terminar, **8 dos 12 grupos** terão 3º colocado classificado → C(12,8) = **495** combinações.

O arquivo `bracket/anexo_c_495.json` mapeia cada combinação aos confrontes das 32 avos. Exemplo:

```json
{
  "_meta": {
    "key_format": "8 letras dos grupos com 3º classificado, ordem alfabética",
    "example_key": "CDEFGIKL"
  },
  "mappings": {
    "CDEFGIKL": {
      "1A": "3E",
      "1B": "3G",
      "1D": "3I",
      "1E": "3D",
      "1G": "3F",
      "1I": "3C",
      "1K": "3L",
      "1L": "3K"
    }
  }
}
```

**Como obter o arquivo completo**

1. Extrair o Anexo C do PDF oficial da FIFA.
2. Ou dataset comunitário (ex.: artigos sobre encoding das 495 combinações).
3. Validar um cenário conhecido antes de integrar em `src/bracket.py`.

O repositório contém apenas metadados em `mappings: {}` até a Fase 4.
