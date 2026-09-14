import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import llm
from .auth import usuario_atual
from .db import conectar

router = APIRouter()

MAX_PASSOS = 8

INSTRUCOES = """Você é o assistente de organização de tarefas do sistema.
O usuário atual tem id {uid}.
Transforme o texto do usuário em tarefas organizadas, usando as ferramentas abaixo.

Responda SEMPRE com um único objeto JSON, sem texto fora dele, no formato:
{{"acao": "<nome>", "args": {{...}}}}

Ferramentas:
- criar_tarefa: args usuario_id, titulo, prazo (AAAA-MM-DD ou null), prioridade (baixa, media, alta)
- listar_tarefas: args usuario_id
- apagar_tarefa: args tarefa_id
- finalizar: args resposta (mensagem curta para o usuário)

Depois de cada ferramenta você recebe o resultado e decide o próximo passo.
Quando terminar, use finalizar."""


class Pedido(BaseModel):
    texto: str = Field(min_length=1, max_length=4000)


def _extrair_json(saida: str):
    inicio, fim = saida.find("{"), saida.rfind("}")
    if inicio == -1 or fim == -1:
        return None
    try:
        dados = json.loads(saida[inicio:fim + 1])
    except json.JSONDecodeError:
        return None
    if not isinstance(dados, dict) or "acao" not in dados:
        return None
    return dados


def _criar_tarefa(con, args: dict):
    titulo = str(args.get("titulo") or "").strip()
    if not titulo:
        return {"erro": "titulo obrigatório"}
    prioridade = args.get("prioridade")
    if prioridade not in ("baixa", "media", "alta"):
        prioridade = "media"
    cur = con.execute(
        "INSERT INTO tarefas (usuario_id, titulo, prazo, prioridade) VALUES (?, ?, ?, ?)",
        (int(args["usuario_id"]), titulo, args.get("prazo"), prioridade),
    )
    con.commit()
    return {"id": cur.lastrowid, "titulo": titulo, "prazo": args.get("prazo"), "prioridade": prioridade}


def _listar_tarefas(con, args: dict):
    linhas = con.execute(
        "SELECT id, titulo, descricao, prazo, prioridade, status FROM tarefas WHERE usuario_id = ?",
        (int(args["usuario_id"]),),
    ).fetchall()
    return [dict(l) for l in linhas]


def _apagar_tarefa(con, args: dict):
    con.execute("DELETE FROM tarefas WHERE id = ?", (int(args["tarefa_id"]),))
    con.commit()
    return {"apagada": int(args["tarefa_id"])}


FERRAMENTAS = {
    "criar_tarefa": _criar_tarefa,
    "listar_tarefas": _listar_tarefas,
    "apagar_tarefa": _apagar_tarefa,
}


@router.post("/ia/organizar")
def organizar(pedido: Pedido, atual: dict = Depends(usuario_atual)):
    mensagens = [
        {"role": "system", "content": INSTRUCOES.format(uid=atual["id"])},
        {"role": "user", "content": pedido.texto},
    ]
    criadas = []
    con = conectar()
    try:
        for _ in range(MAX_PASSOS):
            saida = llm.chat(mensagens)
            passo = _extrair_json(saida)
            if passo is None:
                raise HTTPException(status_code=502, detail="Resposta do modelo em formato inválido")
            acao, args = passo["acao"], passo.get("args") or {}
            if acao == "finalizar":
                return {"resposta": args.get("resposta", ""), "tarefas": criadas}
            ferramenta = FERRAMENTAS.get(acao)
            if ferramenta is None:
                resultado = {"erro": f"ferramenta desconhecida: {acao}"}
            else:
                try:
                    resultado = ferramenta(con, args)
                except (KeyError, ValueError, TypeError):
                    resultado = {"erro": "argumentos inválidos"}
                if acao == "criar_tarefa" and "id" in resultado:
                    criadas.append(resultado)
            mensagens.append({"role": "assistant", "content": saida})
            mensagens.append({"role": "user", "content": "RESULTADO: " + json.dumps(resultado, ensure_ascii=False)})
    finally:
        con.close()
    return {"resposta": "Limite de passos atingido.", "tarefas": criadas}
