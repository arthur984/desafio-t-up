import json
import re

import httpx

from . import config


def chat(mensagens: list[dict]) -> str:
    if config.LLM_PROVIDER == "ollama":
        return _ollama(mensagens)
    if config.LLM_PROVIDER == "openai":
        return _openai(mensagens)
    return _simulado(mensagens)


def _ollama(mensagens: list[dict]) -> str:
    r = httpx.post(
        f"{config.OLLAMA_URL}/api/chat",
        json={"model": config.LLM_MODEL, "messages": mensagens, "stream": False, "format": "json"},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["message"]["content"]


def _openai(mensagens: list[dict]) -> str:
    r = httpx.post(
        f"{config.LLM_BASE_URL.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {config.LLM_API_KEY}"},
        json={"model": config.LLM_MODEL, "messages": mensagens},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def _simulado(mensagens: list[dict]) -> str:
    """Sem modelo configurado: separa o texto em frases e cria uma tarefa por frase."""
    uid = int(re.search(r"id (\d+)", mensagens[0]["content"]).group(1))
    texto = mensagens[1]["content"]
    partes = [p.strip() for p in re.split(r"\s+e\s+|[.;\n]", texto) if p.strip()]
    feitas = sum(1 for m in mensagens if m["role"] == "assistant")
    if feitas < len(partes):
        return json.dumps({
            "acao": "criar_tarefa",
            "args": {"usuario_id": uid, "titulo": partes[feitas][:80], "prioridade": "media"},
        })
    return json.dumps({"acao": "finalizar", "args": {"resposta": f"{len(partes)} tarefa(s) criada(s)."}})
