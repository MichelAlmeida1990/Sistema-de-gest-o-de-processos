# ============================================================
# PONTO DE ENTRADA DA API NA VERCEL (Python Function)
# ============================================================
# A Vercel trata cada arquivo em api/ como uma função serverless.
# Este arquivo expõe o MESMO app FastAPI de backend/app/main.py
# através do Mangum (adaptador ASGI -> Lambda/Vercel).
#
# lifespan="off": funções serverless não têm ciclo de vida
# persistente; o startup_event do FastAPI não roda aqui. Por isso
# o boot do app (main.py) não pode depender de create_all/seed —
# o banco é criado por migração Alembic (ver docs/DEPLOY_GRATUITO.md).
# ============================================================

import os
import sys

# O pacote `app` vive em backend/; a função roda a partir de api/.
sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"),
)

from mangum import Mangum  # noqa: E402

from app.main import app  # noqa: E402

# Handler da Vercel. As rotas chegam com o caminho completo
# (/api/v1/...) graças ao rewrite em vercel.json.
handler = Mangum(app, lifespan="off")
