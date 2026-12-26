# Dossiê de Vibe & Viés

Comparador forense de manchetes que analisa **temperatura emocional**, **sentimento**, **palavras-gatilho** e **divergência de enquadramento** entre fontes diferentes.

## Arquitetura (Zero Servidor)
1. **GitHub Actions** (`.github/workflows/update-dossier.yml`) executa diariamente.
2. **Pipeline Python** (`pipeline/collect.py` + `pipeline/analyzer.py`) coleta feeds RSS públicos, agrupa manchetes sobre o mesmo assunto por similaridade de cosseno e gera `docs/data/dossier.json`.
3. **Frontend estático** (`docs/`) consome o JSON gerado e exibe o dossiê lado a lado + um laboratório manual client-side para testar qualquer par de frases.

## Como testar localmente
```bash
# 1. Subir o frontend estático (já vem com dataset demo pré-carregado)
cd docs
python -m http.server 8000
# Abra http://localhost:8000 no navegador
```

## Como rodar a coleta ao vivo
```bash
pip install -r requirements.txt
python pipeline/collect.py
```

## Como publicar no GitHub Pages
1. Suba esta pasta para um repositório no GitHub.
2. Em **Settings → Pages**, escolha `Deploy from a branch` → branch `main` → pasta `/docs`.
3. Em **Settings → Actions → General**, habilite **Read and write permissions** para o workflow conseguir atualizar o `docs/data/dossier.json`.
