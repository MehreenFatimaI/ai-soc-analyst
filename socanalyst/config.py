import os
from dataclasses import dataclass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model: str
    knowledge_dir: str
    chroma_dir: str
    threat_intel_dir: str

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            gemini_api_key=os.environ.get("GEMINI_API_KEY", ""),
            gemini_model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            knowledge_dir=os.environ.get("KNOWLEDGE_DIR", os.path.join(PROJECT_ROOT, "knowledge_docs")),
            chroma_dir=os.environ.get("CHROMA_DIR", os.path.join(PROJECT_ROOT, "chroma_db")),
            threat_intel_dir=os.environ.get("THREAT_INTEL_DIR", os.path.join(PROJECT_ROOT, "threat_intel")),
        )
