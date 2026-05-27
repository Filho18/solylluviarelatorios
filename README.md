# SolyLluvia · Dashboard de Negativação

Ferramenta de revisão diária de termos de pesquisa Google Ads para a conta SolyLluvia (120-531-4362). Mostra todos os termos com métricas e permite marcá-los como **Manter** ou **Negativar**.

## Funcionalidades

- Virtual scroll — flui suavemente com milhares de termos
- Tabs por campanha: Toldos | Pérgola
- Filtros: Todos / Pendentes / Mantidos / Negativar / Conv>0
- Ordenação: Custo, Cliques, Impressões, Conv
- Decisões salvas em localStorage (sobrevivem ao refresh)
- Copiar lista de negativar para clipboard
- Envio via WhatsApp (requer ZAPI configurado em `index.html`)
- Página de relatório com resumo

## Como usar

**1. Gerar dados (ontem por defeito):**
```bash
python3 gerar.py
```

**Data específica:**
```bash
python3 gerar.py --date 2026-05-26
```

**Período:**
```bash
python3 gerar.py --from 2026-05-01 --to 2026-05-31
```

**2. Abrir no browser** — o Netlify serve automaticamente via deploy.

## Requisitos

- Python 3.10+
- `google-ads` SDK: `pip install google-ads`
- Credenciais em `.claude/skills/google-ads-ratos/.env`

## Estrutura

```
negativacao/
├── index.html     — UI (sem dados embutidos)
├── termos.json    — dados gerados por gerar.py
├── gerar.py       — puxa dados do Google Ads API
└── README.md
```

`termos.json` é carregado via `fetch()` — o HTML fica leve independentemente do volume de dados.

## Conta

- **SolyLluvia** — Customer ID 120-531-4362
- MCC: 223-494-4239
- Campanhas: Toldos · Pérgola Bioclimática
