import os
from dataclasses import dataclass

from socanalyst.llm.providers import ModelCatalog

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@dataclass(frozen=True)
class Settings:
    ai: ModelCatalog
    knowledge_dir: str
    chroma_dir: str
    threat_intel_dir: str
    repository_url: str = "https://github.com/MehreenFatimaI/ai-soc-analyst"
    contact_email: str = ""

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            ai=ModelCatalog.from_environment(os.environ),
            knowledge_dir=os.environ.get("KNOWLEDGE_DIR", os.path.join(PROJECT_ROOT, "knowledge_docs")),
            chroma_dir=os.environ.get("CHROMA_DIR", os.path.join(PROJECT_ROOT, "chroma_db")),
            threat_intel_dir=os.environ.get("THREAT_INTEL_DIR", os.path.join(PROJECT_ROOT, "threat_intel")),
            contact_email=os.environ.get("CONTACT_EMAIL", "").strip(),
        )
