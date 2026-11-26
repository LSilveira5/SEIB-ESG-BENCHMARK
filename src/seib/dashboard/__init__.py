"""Dashboard interativo local do SEIB (arquivo estático, sem rede).

O código da interface fica em `template/` (HTML, CSS e JavaScript puros, versionados). Os dados
NUNCA ficam aqui: `build.py` lê `exports/ciclo2/dashboard_data.json` (ignorado pelo git) e grava
o dashboard pronto em `exports/ciclo2/dashboard/`.
"""
