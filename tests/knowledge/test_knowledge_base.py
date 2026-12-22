import hashlib
import re

import chromadb
import pytest
from chromadb import Documents, EmbeddingFunction, Embeddings

from socanalyst.knowledge import DocumentLoader, KnowledgeBase, Passage

ATTACK_DOC = """# MITRE ATT&CK
URL: https://attack.mitre.org/

## MITRE ATT&CK T1110 | Brute Force
Adversaries guess passwords many times to gain access to accounts, for example repeated failed SSH logins.

## MITRE ATT&CK T1190 | Exploit Public-Facing Application
Adversaries exploit a weakness in an internet-facing web application, for example SQL injection.

## MITRE ATT&CK T1595 | Active Scanning
Adversaries scan victim infrastructure, for example probing many web paths or ports to find weaknesses.
"""

PLAYBOOK_DOC = """# SOC Response Playbooks
URL: https://example.org/playbooks

## Playbook PB-01 | Brute force response
Block the source IP, reset the targeted password and enable multi-factor authentication.

## Playbook PB-02 | Web attack response
Block the source IP at the firewall, review the application for injection flaws and patch it.
"""


@pytest.fixture
def docs(tmp_path) -> str:
    (tmp_path / "mitre_attack.md").write_text(ATTACK_DOC, encoding="utf-8")
    (tmp_path / "playbooks.md").write_text(PLAYBOOK_DOC, encoding="utf-8")
    (tmp_path / "notes.txt").write_text("not a reference document", encoding="utf-8")
    return str(tmp_path)


class WordHashEmbedding(EmbeddingFunction[Documents]):
    """Offline stand-in for a real embedding model: a bag of hashed words."""

    def __init__(self) -> None:
        pass

    def __call__(self, input: Documents) -> Embeddings:
        return [self._embed(text) for text in input]

    @staticmethod
    def name() -> str:
        return "word-hash-test"

    def get_config(self) -> dict:
        return {}

    @staticmethod
    def build_from_config(config: dict) -> "WordHashEmbedding":
        return WordHashEmbedding()

    @staticmethod
    def _embed(text: str) -> list[float]:
        vector = [0.0] * 256
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % 256] += 1.0
        length = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / length for value in vector]


@pytest.fixture
def knowledge_base(request):
    client = chromadb.EphemeralClient()
    name = f"test_{request.node.name}"[:60]
    collection = client.get_or_create_collection(name, embedding_function=WordHashEmbedding())
    yield KnowledgeBase(collection)
    client.delete_collection(collection.name)


def test_loader_reads_every_section_with_source_and_url(docs):
    passages = DocumentLoader().load_folder(docs)

    brute_force = next(p for p in passages if p.reference == "MITRE ATT&CK T1110")
    assert brute_force.title == "Brute Force"
    assert brute_force.source == "MITRE ATT&CK"
    assert brute_force.url == "https://attack.mitre.org/"
    assert len(passages) == 5


def test_parse_joins_section_lines():
    markdown = "# Source A\nURL: https://a.example\n\n## A-1 | First\nline one\nline two\n\n## A-2 | Second\ntext\n"

    assert DocumentLoader().parse(markdown) == [
        Passage("A-1", "First", "Source A", "https://a.example", "line one line two"),
        Passage("A-2", "Second", "Source A", "https://a.example", "text"),
    ]


def test_ensure_built_ingests_once(knowledge_base, docs):
    assert knowledge_base.ensure_built(docs) == 5
    assert knowledge_base.ensure_built(docs) == 5


def test_search_returns_top_passages_with_sources(knowledge_base, docs):
    knowledge_base.ensure_built(docs)

    results = knowledge_base.search("repeated failed SSH password guesses", top_k=2)

    assert len(results) == 2
    assert "MITRE ATT&CK T1110" in {result.reference for result in results}
    assert all(result.source and result.url for result in results)


def test_search_on_empty_store_returns_nothing(knowledge_base):
    assert knowledge_base.search("anything") == []


def test_get_returns_a_passage_by_reference(knowledge_base, docs):
    knowledge_base.ensure_built(docs)

    assert knowledge_base.get("MITRE ATT&CK T1190").title == "Exploit Public-Facing Application"
    assert knowledge_base.get("MITRE ATT&CK T0000") is None
