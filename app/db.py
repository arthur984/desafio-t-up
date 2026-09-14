import sqlite3

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tarefas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    titulo TEXT NOT NULL,
    descricao TEXT NOT NULL DEFAULT '',
    prazo TEXT,
    prioridade TEXT NOT NULL DEFAULT 'media',
    status TEXT NOT NULL DEFAULT 'pendente'
);
"""


def conectar() -> sqlite3.Connection:
    con = sqlite3.connect(config.DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def iniciar() -> None:
    con = conectar()
    con.executescript(SCHEMA)
    con.commit()
    con.close()
