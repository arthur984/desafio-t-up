import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import db, routes_ai, routes_auth, routes_tasks

app = FastAPI(title="API de Tarefas", version="0.3.0")

db.iniciar()

app.include_router(routes_auth.router, tags=["autenticação"])
app.include_router(routes_tasks.router, tags=["tarefas"])
app.include_router(routes_ai.router, tags=["ia"])


@app.exception_handler(Exception)
async def erro_inesperado(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"erro": str(exc), "detalhe": traceback.format_exc()},
    )
