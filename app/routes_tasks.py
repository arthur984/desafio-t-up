from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .auth import usuario_atual
from .db import conectar

router = APIRouter()


class TarefaEntrada(BaseModel):
    titulo: str = Field(min_length=1)
    descricao: str = ""
    prazo: Optional[str] = None
    prioridade: Literal["baixa", "media", "alta"] = "media"
    status: Literal["pendente", "concluida"] = "pendente"


def _buscar(con, tarefa_id: int):
    linha = con.execute("SELECT * FROM tarefas WHERE id = ?", (tarefa_id,)).fetchone()
    if linha is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return linha


@router.get("/tarefas")
def listar(atual: dict = Depends(usuario_atual)):
    con = conectar()
    linhas = con.execute("SELECT * FROM tarefas WHERE usuario_id = ?", (atual["id"],)).fetchall()
    con.close()
    return [dict(l) for l in linhas]


@router.post("/tarefas", status_code=201)
def criar(dados: TarefaEntrada, atual: dict = Depends(usuario_atual)):
    con = conectar()
    cur = con.execute(
        "INSERT INTO tarefas (usuario_id, titulo, descricao, prazo, prioridade, status) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (atual["id"], dados.titulo, dados.descricao, dados.prazo, dados.prioridade, dados.status),
    )
    con.commit()
    tarefa = dict(_buscar(con, cur.lastrowid))
    con.close()
    return tarefa


@router.get("/tarefas/{tarefa_id}")
def ver(tarefa_id: int, atual: dict = Depends(usuario_atual)):
    con = conectar()
    tarefa = dict(_buscar(con, tarefa_id))
    con.close()
    return tarefa


@router.put("/tarefas/{tarefa_id}")
def editar(tarefa_id: int, dados: TarefaEntrada, atual: dict = Depends(usuario_atual)):
    con = conectar()
    _buscar(con, tarefa_id)
    con.execute(
        "UPDATE tarefas SET titulo = ?, descricao = ?, prazo = ?, prioridade = ?, status = ? "
        "WHERE id = ?",
        (dados.titulo, dados.descricao, dados.prazo, dados.prioridade, dados.status, tarefa_id),
    )
    con.commit()
    tarefa = dict(_buscar(con, tarefa_id))
    con.close()
    return tarefa


@router.delete("/tarefas/{tarefa_id}", status_code=204)
def excluir(tarefa_id: int, atual: dict = Depends(usuario_atual)):
    con = conectar()
    _buscar(con, tarefa_id)
    con.execute("DELETE FROM tarefas WHERE id = ?", (tarefa_id,))
    con.commit()
    con.close()
