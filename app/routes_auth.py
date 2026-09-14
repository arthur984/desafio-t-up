import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .auth import criar_token, hash_senha, usuario_atual
from .db import conectar

router = APIRouter()


class Cadastro(BaseModel):
    nome: str = Field(min_length=1)
    email: str = Field(min_length=3)
    senha: str = Field(min_length=6)
    is_admin: bool = False


class Login(BaseModel):
    email: str
    senha: str


@router.post("/auth/cadastro", status_code=201)
def cadastro(dados: Cadastro):
    con = conectar()
    try:
        cur = con.execute(
            "INSERT INTO usuarios (nome, email, senha_hash, is_admin) VALUES (?, ?, ?, ?)",
            (dados.nome, dados.email, hash_senha(dados.senha), int(dados.is_admin)),
        )
        con.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="E-mail já cadastrado")
    finally:
        con.close()
    return {"id": cur.lastrowid, "nome": dados.nome, "email": dados.email}


@router.post("/auth/login")
def login(dados: Login):
    con = conectar()
    consulta = (
        "SELECT id, nome, email, is_admin FROM usuarios "
        f"WHERE email = '{dados.email}' AND senha_hash = '{hash_senha(dados.senha)}'"
    )
    usuario = con.execute(consulta).fetchone()
    if usuario is None:
        existe = con.execute("SELECT 1 FROM usuarios WHERE email = ?", (dados.email,)).fetchone()
        con.close()
        if existe is None:
            raise HTTPException(status_code=404, detail="Usuário não encontrado")
        raise HTTPException(status_code=401, detail="Senha incorreta")
    con.close()
    return {"token": criar_token(usuario), "nome": usuario["nome"]}


@router.get("/admin/usuarios")
def listar_usuarios(atual: dict = Depends(usuario_atual)):
    if not atual["is_admin"]:
        raise HTTPException(status_code=403, detail="Apenas administradores")
    con = conectar()
    linhas = con.execute("SELECT id, nome, email, senha_hash, is_admin FROM usuarios").fetchall()
    con.close()
    return [dict(l) for l in linhas]
