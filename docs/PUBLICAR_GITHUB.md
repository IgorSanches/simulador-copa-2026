# Publicar no GitHub

Guia para versionamento e envio do **Simulador Copa 2026** (versão **0.1.0**).

Documentação geral do projeto: [ESTRUTURA.md](ESTRUTURA.md) · [README.md](../README.md)

---

## Versão 0.1.0 — o que inclui

- Fase de grupos MVP (grupos A e B, 12 jogos)
- CLI com menu 0–6 (placares, tabelas, avançar, salvar, carregar)
- Auto-save ao avançar rodada
- Tag Git: `v0.1.0`
- Código: `src/__init__.py` → `__version__ = "0.1.0"`

**Não versionado:** `data/saves/simulacao.json` (progresso local do usuário).

---

## O que já foi feito neste computador (setup local)

1. `git init` — repositório local
2. Commits iniciais na branch `main`
3. Tag anotada `v0.1.0`

Se você clonou de outra máquina, pule para [Publicar pela primeira vez](#publicar-pela-primeira-vez).

---

## Publicar pela primeira vez

### Passo 1 — Login no GitHub CLI

```powershell
& "C:\Program Files\GitHub CLI\gh.exe" auth login
```

Escolha: **GitHub.com** → **HTTPS** → login pelo **navegador** (ou token pessoal).

### Passo 2 — Criar repositório e enviar

```powershell
cd "c:\Users\igor.c.silva\OneDrive - Accenture\06-Pessoal\05 - Training\Simulador Copa do mundo com Cursor"

$git = "$env:LOCALAPPDATA\Programs\Git\bin\git.exe"
$gh  = "C:\Program Files\GitHub CLI\gh.exe"

& $gh repo create simulador-copa-2026 --public --source=. --remote=origin --push
& $git push origin v0.1.0
```

Ajuste `simulador-copa-2026` se quiser outro nome.

### Passo 3 — Release no GitHub (opcional)

No repositório: **Releases** → **Draft a new release** → tag `v0.1.0`.

Sugestão de notas:

- CLI fase de grupos (2 grupos, 3 rodadas)
- Salvar / carregar / auto-save
- Classificação por pontos, saldo e gols

---

## Alternativa sem GitHub CLI

1. Crie repositório vazio em https://github.com/new (sem README inicial).
2. Execute:

```powershell
$git = "$env:LOCALAPPDATA\Programs\Git\bin\git.exe"
cd "c:\Users\igor.c.silva\OneDrive - Accenture\06-Pessoal\05 - Training\Simulador Copa do mundo com Cursor"
& $git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPO.git
& $git push -u origin main
& $git push origin v0.1.0
```

---

## Comandos Git úteis (após setup)

```powershell
$git = "$env:LOCALAPPDATA\Programs\Git\bin\git.exe"
cd "c:\Users\igor.c.silva\OneDrive - Accenture\06-Pessoal\05 - Training\Simulador Copa do mundo com Cursor"

& $git status
& $git log --oneline -5
& $git tag -l
```

### Novo commit após mudanças

```powershell
& $git add .
& $git commit -m "descricao da mudanca"
& $git push
```

### Nova versão (ex.: 0.2.0)

1. Atualizar `__version__` em `src/__init__.py`
2. Atualizar histórico em `docs/ESTRUTURA.md` (seção 13)
3. `git tag -a v0.2.0 -m "..."` e `git push origin v0.2.0`

---

## Git no PATH (Windows)

Se `git` não for reconhecido no terminal, use o caminho completo:

`%LOCALAPPDATA%\Programs\Git\bin\git.exe`

Ou reinicie o terminal após instalar o [Git for Windows](https://git-scm.com/).

---

## OneDrive

O projeto pode estar sincronizado pelo OneDrive. Para evitar conflitos de `.git` entre PCs, prefira clonar do GitHub em uma pasta de trabalho local.
