# Publicar no GitHub (v0.1.0)

## O que já foi feito neste computador

1. `git init` — repositório local criado
2. `git add` + commit — 30 arquivos (sem `data/saves/simulacao.json`)
3. Branch `main`
4. Tag `v0.1.0`

## O que você precisa fazer (uma vez)

### Passo 1 — Login no GitHub CLI

Abra o PowerShell na pasta do projeto e execute:

```powershell
& "C:\Program Files\GitHub CLI\gh.exe" auth login
```

Escolha: **GitHub.com** → **HTTPS** → autenticar pelo **navegador** (ou token).

### Passo 2 — Criar repositório e enviar

```powershell
cd "c:\Users\igor.c.silva\OneDrive - Accenture\06-Pessoal\05 - Training\Simulador Copa do mundo com Cursor"

$git = "C:\Users\igor.c.silva\AppData\Local\Programs\Git\bin\git.exe"
$gh  = "C:\Program Files\GitHub CLI\gh.exe"

# Cria repo público e faz push (ajuste o nome se quiser)
& $gh repo create simulador-copa-2026 --public --source=. --remote=origin --push

# Envia a tag da versão
& $git push origin v0.1.0
```

### Passo 3 — Release no GitHub (opcional)

No site: **Releases** → **Draft a new release** → tag `v0.1.0` → descrever Fase 1.

## Alternativa sem `gh`

1. Crie um repositório vazio em https://github.com/new (sem README).
2. Execute:

```powershell
$git = "C:\Users\igor.c.silva\AppData\Local\Programs\Git\bin\git.exe"
cd "c:\Users\igor.c.silva\OneDrive - Accenture\06-Pessoal\05 - Training\Simulador Copa do mundo com Cursor"
& $git remote add origin https://github.com/SEU_USUARIO/NOME_DO_REPO.git
& $git push -u origin main
& $git push origin v0.1.0
```

## Versão no código

`src/__init__.py` → `__version__ = "0.1.0"`
