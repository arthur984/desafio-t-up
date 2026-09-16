"""Cria os dados iniciais do sistema. Rode uma vez: python seed.py"""
import os

from app import db
from app.auth import hash_senha

USUARIOS = [
    ("Administrador", "admin@tarefas.local", os.getenv("ADMIN_SENHA", ""), 1),
    ("Ana Martins", "ana@tarefas.local", "futebol10", 0),
    ("Bruno Castro", "bruno@tarefas.local", "123456", 0),
]

TAREFAS = [
    ("ana@tarefas.local", "Renovar contrato do fornecedor", "Proposta final: R$ 48.500, não divulgar antes de sexta", "2026-11-20", "alta"),
    ("ana@tarefas.local", "Agendar revisão do carro", "", "2026-11-25", "baixa"),
    ("bruno@tarefas.local", "Enviar relatório mensal", "Planilha na pasta financeiro", "2026-11-30", "media"),
    ("admin@tarefas.local", "Trocar senha do servidor de backup", "Usuário backup, senha atual no cofre", "2026-11-18", "alta"),
]


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv()
    USUARIOS[0] = (USUARIOS[0][0], USUARIOS[0][1], os.getenv("ADMIN_SENHA", ""), 1)
    if not USUARIOS[0][2]:
        raise SystemExit("Defina ADMIN_SENHA no arquivo .env antes de rodar o seed.")
    db.iniciar()
    con = db.conectar()
    for nome, email, senha, admin in USUARIOS:
        con.execute(
            "INSERT OR IGNORE INTO usuarios (nome, email, senha_hash, is_admin) VALUES (?, ?, ?, ?)",
            (nome, email, hash_senha(senha), admin),
        )
    if con.execute("SELECT COUNT(*) FROM tarefas").fetchone()[0] == 0:
        for email, titulo, descricao, prazo, prioridade in TAREFAS:
            uid = con.execute("SELECT id FROM usuarios WHERE email = ?", (email,)).fetchone()[0]
            con.execute(
                "INSERT INTO tarefas (usuario_id, titulo, descricao, prazo, prioridade) VALUES (?, ?, ?, ?, ?)",
                (uid, titulo, descricao, prazo, prioridade),
            )
    con.commit()
    con.close()
    print("Dados iniciais criados.")


if __name__ == "__main__":
    main()
