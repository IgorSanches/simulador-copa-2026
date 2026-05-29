# Dados do simulador

## Arquivos

| Arquivo | Fase | Descrição |
|---------|------|-----------|
| `teams.json` | 0+ | Seleções, ranking FIFA e fair play inicial |
| `groups/mvp_2grupos.json` | 1–3 | 2 grupos, 12 jogos (desenvolvimento) |
| `groups/copa_2026.json` | 4 | 12 grupos, 72 jogos (calendário oficial) |
| `bracket/round_of_32_base.json` | 4 | Confrontos fixos entre 1º e 2º de cada grupo |
| `bracket/anexo_c_495.json` | 4 | Lookup das 495 combinações de 3º colocados |
| `saves/` | 1+ | Estado da simulação (não versionado) |

## Fontes para preencher dados

- [FIFA — grupos e tie-breakers](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/groups-how-teams-qualify-tie-breakers)
- [Regulations for the FIFA World Cup 26 (PDF)](https://www.wk2026voetbal.nl/wk-2026-reglement.pdf)

## Anexo C — 495 combinações (Fase 4)

Quando a fase de grupos termina, **8 dos 12 grupos** terão o 3º colocado classificado. São C(12,8) = **495** combinações possíveis.

O arquivo `bracket/anexo_c_495.json` deve mapear cada combinação para os confrontos das 32 avos de final. Exemplo de chave e valor:

```json
{
  "_meta": {
    "key_format": "8 letras dos grupos com 3º classificado, em ordem alfabética",
    "example_key": "CDEFGIKL"
  },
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
```

**Como obter o arquivo completo**

1. Extrair o Anexo C do PDF oficial da FIFA.
2. Ou usar dataset comunitário (ex.: artigos sobre encoding das 495 combinações no DEV.to).
3. Validar uma combinação conhecida antes de integrar em `src/bracket.py`.

O placeholder atual contém apenas metadados; as 495 entradas serão adicionadas na Fase 4.
