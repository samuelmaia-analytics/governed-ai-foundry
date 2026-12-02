import pytest
import yaml

from src import governance_rag as rag


@pytest.fixture
def index():
    chunks = rag.split_document(
        "dataset: gold_fact_orders\nowner: analytics_engineering\n"
        "quality_rules:\n  - no_duplicate_primary_key\n"
        "publication_policy:\n  allowed_if_quality_score_min: 90\n"
        "  allowed_if_lgpd_risk_score_max: 60",
        source="contracts/gold_fact_orders_contract.yml", sha256="a" * 64,
        dataset="gold_fact_orders", owner="analytics_engineering",
    )
    return rag.LocalIndex(chunks)


def write_source(tmp_path, text, *, path="contracts/orders.yml", approved=True, digest=None):
    source = tmp_path / path
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_text(text, encoding="utf-8")
    manifest = tmp_path / "manifest.yml"
    manifest.write_text(yaml.safe_dump({"version": 1, "sources": [{
        "path": path, "approved": approved,
        "sha256": digest or rag.document_digest(source.read_bytes()),
    }]}), encoding="utf-8")
    return manifest


def test_chunk_boundaries_overlap_metadata_and_long_lines():
    text = "\n".join(f"rule_{number}: " + "x" * 30 for number in range(20))
    chunks = rag.split_document(text, source="contracts/orders.yml", sha256="a" * 64,
                               dataset="orders", owner="team", max_chars=150, overlap_lines=1)
    assert len(chunks) > 1
    assert chunks[0].end_line == chunks[1].start_line
    assert all(len(chunk.text) <= 150 for chunk in chunks)
    assert all(chunk.source == "contracts/orders.yml" and chunk.dataset == "orders" and chunk.owner == "team" for chunk in chunks)
    assert all(chunk.sha256 == "a" * 64 for chunk in chunks)
    long = rag.split_document("z" * 410, source="contracts/orders.yml", sha256="a" * 64, max_chars=150, overlap_lines=0)
    assert "".join(chunk.text for chunk in long) == "z" * 410
    assert all(chunk.start_line == chunk.end_line == 1 for chunk in long)
    assert not rag.split_document("\n\n", source="contracts/orders.yml", sha256="a" * 64)
    with pytest.raises(ValueError):
        rag.split_document(text, source="contracts/orders.yml", sha256="a" * 64, max_chars=0)


def test_ingestion_requires_approval_and_hash_preserves_metadata(tmp_path):
    text = "dataset: orders\nowner: governance\nquality_rules: [unique_order_id]"
    manifest = write_source(tmp_path, text, approved=False)
    assert not rag.load_corpus(tmp_path, manifest).chunks
    manifest = write_source(tmp_path, text)
    corpus = rag.load_corpus(tmp_path, manifest)
    assert corpus.chunks[0].dataset == "orders"
    assert corpus.chunks[0].owner == "governance"
    assert corpus.chunks[0].modified_at
    assert corpus.chunks[0].start_line == 1
    (tmp_path / "contracts/orders.yml").write_text(text + "\nchanged: true", encoding="utf-8")
    changed = rag.load_corpus(tmp_path, manifest)
    assert not changed.chunks
    assert "alterada" in changed.notices[0]
    manifest = write_source(tmp_path, text, digest="missing")
    with pytest.raises(rag.RagError, match="hash"):
        rag.load_corpus(tmp_path, manifest)


@pytest.mark.parametrize("path", [".env", "data/raw/orders.md", "docs/other.md", "contracts/../policies/a.md", "contracts/.env.yml", "contracts/secrets/key.yml"])
def test_rejects_unauthorized_paths(tmp_path, path):
    with pytest.raises(rag.RagError):
        rag._source_path(tmp_path, path)


@pytest.mark.parametrize("text", ["api_key: sk-example123456789", "Contact person@example.org", "CPF 123.456.789-00", "-----BEGIN PRIVATE KEY-----"])
def test_sensitive_sources_excluded(tmp_path, text):
    manifest = write_source(tmp_path, text)
    corpus = rag.load_corpus(tmp_path, manifest)
    assert not corpus.chunks
    assert "sensivel" in corpus.notices[0]


def test_missing_and_invalid_manifest_errors_are_safe(tmp_path):
    with pytest.raises(rag.RagError, match="Manifesto"):
        rag.load_corpus(tmp_path, tmp_path / "absent.yml")
    manifest = tmp_path / "bad.yml"
    manifest.write_text("sources: [", encoding="utf-8")
    with pytest.raises(rag.RagError, match="Manifesto"):
        rag.load_corpus(tmp_path, manifest)
