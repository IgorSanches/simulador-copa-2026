# Guia de uso — CLI (v0.2.0)

Manual do simulador no terminal: **grupos + mata-mata** (semifinal e final).

---

## Iniciar

```powershell
python -m src.cli
```

---

## Fluxo completo

### Fase de grupos (rodadas 1–3)

1. Opção **1** — veja jogos da rodada (`A1`, `A2`, `B1`, `B2` na rodada 1).
2. Opção **2** — informe placares.
3. Opção **3** — tabelas com **regras FIFA 2026**.
4. Opção **4** — avança rodada (auto-save). Na rodada 3, encerra grupos e **inicia o mata-mata**.

### Mata-mata

| Jogo | Confronto |
|------|-----------|
| `SF-01` | 1º grupo A × 2º grupo B |
| `SF-02` | 1º grupo B × 2º grupo A |
| `FINAL` | vencedor SF-01 × vencedor SF-02 |

5. Informe placares de `SF-01` e `SF-02`.
6. Opção **4** — gera a final.
7. Informe placar da `FINAL`.
8. Opção **4** — exibe o **campeão** (com `(p)` se houve pênaltis).

---

## Menu

| Opção | Ação |
|-------|------|
| 1 | Ver jogos da fase atual |
| 2 | Informar placar (`A1`, `SF-01`, `FINAL`, …) |
| 3 | Classificação dos grupos |
| 4 | Avançar rodada/fase (auto-save) |
| 5 | Salvar |
| 6 | Carregar save |
| 0 | Sair |

---

## IDs dos jogos de grupos

| Rodada | Jogos |
|--------|-------|
| 1 | A1, A2, B1, B2 |
| 2 | A3, A4, B3, B4 |
| 3 | A5, A6, B5, B6 |

---

## Dicas

- Empate no mata-mata: ao registrar o placar, o programa já informa o vencedor nos pênaltis `(p)` (sorteio reproduzível no mesmo save).
- Saves antigos da v0.1.0 continuam válidos; `knockout_round` inicia como `none`.
- Se grupos encerraram mas o mata-mata não começou: opção **4** inicia as semifinais.
