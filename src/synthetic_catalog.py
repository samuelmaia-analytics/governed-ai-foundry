"""Fixed synthetic questions shared by the local demonstration and MCP."""

from src.governance_rag import Hit, LocalIndex, load_corpus

PILOT_QUESTIONS = (
    "Como validar a duplicidade de pedidos ficticios do Projeto Farol?",
    "Por que a publicacao run_demo foi bloqueada?",
)


def retrieve_synthetic_hits(question: str) -> tuple[Hit, ...]:
    if question not in PILOT_QUESTIONS:
        return ()
    return LocalIndex(load_corpus().chunks).retrieve(question, top_k=1)
