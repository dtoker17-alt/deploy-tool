# deploy-tool

<h3 align="center">⚽ Automatización de eSoccer Scraping + GitHub Push + Netlify Deploy</h3>

<p align="center">
  <b>deploy-tool</b> scrapea datos de eSoccer de múltiples fuentes,
  genera analytics y un dashboard visual, y sube todo a GitHub + Netlify.
</p>

---

## 🚀 Comandos

```bash
# Scraper + Analytics + Dashboard
python deploy.py scrape --demo              # App completa con datos demo
python deploy.py scrape                     # Scraping de fuentes reales
python deploy.py scrape --demo --push       # Scrapea + push a GitHub

# Git + GitHub
python deploy.py status                     # Ver estado de git + Netlify
python deploy.py push -m "mensaje"          # Commit + push
python deploy.py go -m "mensaje"            # Push + Netlify deploy
python deploy.py go -m "v1.0" --prod        # Push + deploy a producción

# Netlify
python deploy.py netlify                    # Deploy draft
python deploy.py netlify --prod             # Deploy a producción
```

## 📊 Dashboard

El scraper genera un **dashboard HTML** con:

- 🏆 **Tabla de posiciones** con PJ, G, E, P, GF, GC, DG, Pts
- 🔮 **Predicciones** con rating de forma y tendencias
- 📊 **Head-to-Head** con historial de enfrentamientos
- 📁 Datos exportados a `output/analytics.json` y `output/matches.json`

El dashboard se abre en `output/index.html` o se puede desplegar a Netlify.

## 🏗️ Estructura

```
deploy-tool/
├── deploy.py           # CLI principal (scrape, push, netlify)
├── scraper/
│   ├── run.py          # Orquestador del scraper
│   ├── esoccerbet.py   # Scraper para esoccerbet.org
│   ├── h2hggl.py       # Scraper para h2hggl.com
│   ├── demo.py         # Datos demo para pruebas
│   ├── analytics.py    # Motor de estadísticas
│   ├── dashboard.py    # Generador HTML
│   └── config.py       # Configuración de fuentes
├── output/             # Datos generados (JSON + HTML)
├── requirements.txt
├── netlify.toml
└── .gitignore
```

## ⚙️ Requisitos

- Python 3.12+
- pip install -r requirements.txt
- Git
- [Netlify CLI](https://docs.netlify.com/cli/get-started/) (`npm install -g netlify-cli`)

## 🔌 Fuentes de datos

| Fuente | Tipo | Estado |
|--------|------|--------|
| **Demo** | Datos sintéticos | ✅ Siempre disponible |
| **esoccerbet.org** | Web scraping | ⚡ Beta (carga JS) |
| **h2hggl.com** | Web scraping | ⚡ Beta (carga JS) |

> 💡 Las fuentes reales cargan datos con JavaScript. Usa `--demo` para probar la app completa ahora.
> Se planea integrar Playwright para scraping real en el futuro.

## 🌐 Despliegue

```bash
# Scrapea, genera dashboard, commit, push y deploy a Netlify en un solo comando
python deploy.py scrape --demo
python deploy.py push -m "update esoccer data"
python deploy.py netlify --prod
```

Repo: https://github.com/dtoker17-alt/deploy-tool
Netlify: https://deploy-tool.netlify.app
