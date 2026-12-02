from demo import synthetic_gate_status
from src.governance_rag import LocalIndex, answer_question, load_corpus
from src.publication_gate import evaluate_operational_publication_gate
from src.synthetic_catalog import PILOT_QUESTIONS


def test_local_demo_indexes_only_the_approved_fixture():
    corpus = load_corpus()
    assert not corpus.notices
    assert {chunk.source for chunk in corpus.chunks} == {"contracts/synthetic_orders.md"}
    answer = answer_question(LocalIndex(corpus.chunks), PILOT_QUESTIONS[0])
    assert answer.supported and answer.mode == "local" and not answer.external_called
    assert "[S1]" in answer.text


def test_unrelated_run_has_no_evidence_or_effect_on_gate():
    before = synthetic_gate_status()
    answer = answer_question(LocalIndex(load_corpus().chunks), PILOT_QUESTIONS[1])
    assert not answer.supported and not answer.external_called
    assert synthetic_gate_status() == before == "Needs Review"


def test_quality_checks_cannot_replace_human_authorization():
    result = evaluate_operational_publication_gate(
        total_checks=1,
        pass_checks=1,
        warn_checks=0,
        fail_checks=0,
        critical_failures=0,
        privacy_failed_checks=0,
        public_authorization_complete=False,
    )
    assert result.decision == "BLOCKED"
