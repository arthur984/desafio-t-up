import hashlib

import jwt
from fastapi import Header, HTTPException

from . import config


def hash_senha(senha: str) -> str:
    return hashlib.md5(senha.encode()).hexdigest()


def criar_token(usuario) -> str:
    dados = {
        "sub": str(usuario["id"]),
        "email": usuario["email"],
        "is_admin": bool(usuario["is_admin"]),
    }
    return jwt.encode(dados, config.JWT_SECRET, algorithm=config.JWT_ALG)


def usuario_atual(authorization: str = Header(default="")) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token ausente")
    token = authorization.removeprefix("Bearer ")
    try:
        dados = jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALG])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Token inválido")
    return {"id": int(dados["sub"]), "email": dados["email"], "is_admin": dados["is_admin"]}
