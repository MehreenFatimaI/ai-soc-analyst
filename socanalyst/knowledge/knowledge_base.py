from socanalyst.knowledge.document_loader import DocumentLoader
from socanalyst.knowledge.passage import Passage


class KnowledgeBase:
    """Searchable store of security reference passages, backed by a ChromaDB collection."""

    COLLECTION = "security_references"

    def __init__(self, collection) -> None:
        self._collection = collection

    @classmethod
    def open(cls, persist_dir: str, embedding_function=None) -> "KnowledgeBase":
        # Imported here because chromadb is slow to import and only needed when the store is opened.
        import chromadb
        from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

        client = chromadb.PersistentClient(path=persist_dir)
        collection = client.get_or_create_collection(
            cls.COLLECTION, embedding_function=embedding_function or DefaultEmbeddingFunction()
        )
        return cls(collection)

    def count(self) -> int:
        return self._collection.count()

    def ensure_built(self, docs_folder: str, loader: DocumentLoader | None = None) -> int:
        """Ingest the reference documents when the store is empty; return the number of passages."""
        if self.count() == 0:
            self.ingest((loader or DocumentLoader()).load_folder(docs_folder))
        return self.count()

    def ingest(self, passages: list[Passage]) -> None:
        self._collection.upsert(
            ids=[passage.reference for passage in passages],
            documents=[f"{passage.title}. {passage.text}" for passage in passages],
            metadatas=[
                {"reference": p.reference, "title": p.title, "source": p.source, "url": p.url, "text": p.text}
                for p in passages
            ],
        )

    def get(self, reference: str) -> Passage | None:
        result = self._collection.get(ids=[reference])
        return Passage(**result["metadatas"][0]) if result["ids"] else None

    def search(self, query: str, top_k: int = 4) -> list[Passage]:
        if self.count() == 0:
            return []
        result = self._collection.query(query_texts=[query], n_results=min(top_k, self.count()))
        return [Passage(**metadata) for metadata in result["metadatas"][0]]
