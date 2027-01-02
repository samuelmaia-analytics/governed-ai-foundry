"""Run the self-contained local governance demonstration."""

import argparse

import yaml

from src.governance_rag import (
    MANIFEST_PATH,
    LocalIndex,
    RagError,
    answer_question,
    evaluate,
    load_corpus,
)
from src.publication_gate import evaluate_publication_readiness
from src.synthetic_catalog import PILOT_QUESTIONS


def synthetic_gate_status() -> str:
    decision = evaluate_publication_readiness(
        data_quality_score=85,
        privacy_risk_score=30,
        critical_rule_failures=0,
        freshness_status="warning",
        schema_contract_status="passed",
        has_sensitive_data_without_protection=False,
    )
    return decision.decision


def print_evaluation(index: LocalIndex) -> None:
    cases = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))["evaluation"]
    report = evaluate(index, cases)
    answered, abstained = report["answerable"], report["unanswerable"]
    print(f"Com resposta na base, documento certo em primeiro: {answered['correct']} de {answered['total']}")
    print(f"Sem resposta na base, abstenção correta: {abstained['correct']} de {abstained['total']}")
    print("\nErros:")
    for case in report["cases"]:
        if not case["correct"]:
            print(f"- {case['question']} ({case['first_source'] or 'nenhuma citação'})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Demonstração local com evidências sintéticas.")
    parser.add_argument("--question", default=PILOT_QUESTIONS[0])
    parser.add_argument("--evaluate", action="store_true", help="Medir as perguntas avaliadas.")
    args = parser.parse_args()
    try:
        corpus = load_corpus()
        if args.evaluate:
            print_evaluation(LocalIndex(corpus.chunks))
            return
        answer = answer_question(LocalIndex(corpus.chunks), args.question)
    except RagError as error:
        parser.exit(1, f"{error}\n")
    print(f"Publication Gate (cenário sintético) · {synthetic_gate_status()}")
    print(answer.text)
    for hit in answer.hits:
        chunk = hit.chunk
        print(f"[{hit.citation}] {chunk.source}:{chunk.start_line}-{chunk.end_line} SHA-256 (LF)={chunk.sha256}")
    for notice in corpus.notices:
        print(notice)


if __name__ == "__main__":
    main()
