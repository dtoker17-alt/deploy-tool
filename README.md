# deploy-tool

Herramienta de automatización para deploy con **GitHub + Netlify**.

## Uso rápido

```bash
# Verificar estado
python deploy.py status

# Hacer commit + push + deploy
python deploy.py go -m "mensaje del commit"

# Solo push
python deploy.py push -m "mensaje"

# Solo deploy a Netlify
python deploy.py netlify

# Deploy a producción
python deploy.py go -m "v1.0" --prod
```

## Requisitos

- Python 3.12+
- Git
- [Netlify CLI](https://docs.netlify.com/cli/get-started/) (`npm install -g netlify-cli`)
- Token de GitHub (opcional, para crear repos vía API)

## Setup inicial

```bash
# Clonar
git clone https://github.com/dtoker17-alt/deploy-tool.git
cd deploy-tool

# Configurar Netlify (una vez)
netlify login
netlify init

# Probar deploy
python deploy.py go -m "primer deploy"
```
