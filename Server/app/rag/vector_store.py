from langchain_chroma import Chroma

from app.core.config import settings
from app.core.embeddings import embeddings


def get_vector_store() -> Chroma:
    return Chroma(
        persist_directory=settings.chroma_persist_directory,
        embedding_function=embeddings,
    )
