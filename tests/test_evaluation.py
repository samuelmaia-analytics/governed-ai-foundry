import sys

import yaml

import demo
from src.governance_rag import (
    MANIFEST_PATH,
    PROJECT_ROOT,
    LocalIndex,
    evaluate,
    load_corpus,
)

CASES = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))["evaluation"]

# Erros conhecidos da busca por termos. Se a lista mudar, revise também os números do README
# e do diagrama: uma pergunta a mais aqui é piora, e uma a menos precisa ser explicada.
NOT_FOUND = {
    "Com que frequência os dados chegam?",
    "Consigo ver o nome de quem comprou?",
    "Como consigo entrar nas tabelas?",
    "Como o faturamento é calculado?",
}
CITED_WITHOUT_ANSWER = {
    "Qual é o prazo de entrega dos pedidos do Projeto Farol?",
    "Quem é o diretor da equipe de governança?",
    "A equipe responsável trabalha no fim de semana?",
    "Quantos pedidos foram entregues ontem?",
}


def run():
    return evaluate(LocalIndex(load_corpus().chunks), CASES)


def test_every_document_is_approved_and_has_a_question():
    files = {path.relative_to(PROJECT_ROOT).as_posix() for path in (PROJECT_ROOT / "contracts").iterdir()}
    corpus = load_corpus()
    assert not corpus.notices
    assert {chunk.source for chunk in corpus.chunks} == files
    assert {source for case in CASES for source in case["expected_sources"]} == files
    assert len({case["question"] for case in CASES}) == len(CASES) == 30


def test_evaluation_has_only_the_known_errors():
    report = run()
    wrong = {case["question"] for case in report["cases"] if not case["correct"]}
    assert wrong == NOT_FOUND | CITED_WITHOUT_ANSWER
    assert report["answerable"] == {"correct": 16, "total": 20}
    assert report["unanswerable"] == {"correct": 6, "total": 10}


def test_the_right_document_must_come_first():
    index = LocalIndex(load_corpus().chunks)
    question = "Qual é o prazo de entrega dos pedidos do Projeto Farol?"
    second = index.retrieve(question)[1].chunk.source
    report = evaluate(index, [{"question": question, "expected_sources": [second]}])
    assert report["cases"][0]["hit_at_k"] and not report["cases"][0]["correct"]


def test_demo_prints_the_evaluation_with_its_errors(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["demo", "--evaluate"])
    demo.main()
    output = capsys.readouterr().out
    assert "16 de 20" in output and "6 de 10" in output
    assert all(question in output for question in NOT_FOUND | CITED_WITHOUT_ANSWER)


def test_published_numbers_match_the_measurement():
    report = run()
    for language, readme, word in (("pt", "README.md", "de"), ("en", "README.en.md", "of")):
        names = ("dark", "light", "dark-mobile", "light-mobile")
        pages = [readme, *(f"docs/answer-flow-{language}-{name}.svg" for name in names)]
        for page in pages:
            text = (PROJECT_ROOT / page).read_text(encoding="utf-8")
            for group in (report["answerable"], report["unanswerable"]):
                assert f"{group['correct']} {word} {group['total']}" in text, page
