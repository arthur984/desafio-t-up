# API de Tarefas

Backend em que cada pessoa organiza suas tarefas. Há uma rota de IA que recebe um texto livre
("preciso estudar para a prova de sexta e terminar o trabalho de história até quarta") e
transforma em tarefas organizadas.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # edite a ADMIN_SENHA
python seed.py
uvicorn app.main:app --reload
```

A documentação interativa das rotas fica em http://localhost:8000/docs.

## Rotas

| Método | Rota | O que faz |
| --- | --- | --- |
| POST | /auth/cadastro | Cria um usuário |
| POST | /auth/login | Devolve um token |
| GET | /tarefas | Lista as tarefas do usuário logado |
| POST | /tarefas | Cria uma tarefa |
| GET, PUT, DELETE | /tarefas/{id} | Vê, edita ou exclui uma tarefa |
| POST | /ia/organizar | Transforma texto livre em tarefas |
| GET | /admin/usuarios | Lista os usuários (apenas administradores) |

As rotas, exceto cadastro e login, pedem o cabeçalho `Authorization: Bearer <token>`.

## Rota de IA

Configure no `.env`:

- `LLM_PROVIDER=simulado`: não usa modelo nenhum, só separa o texto em frases. Serve para subir a aplicação.
- `LLM_PROVIDER=ollama`: modelo local. Defina `LLM_MODEL` (por exemplo `llama3.1`).
- `LLM_PROVIDER=openai`: qualquer API compatível com o formato da OpenAI. Defina `LLM_BASE_URL`, `LLM_API_KEY` e `LLM_MODEL`.
