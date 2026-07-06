from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.core.config import settings


embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.gemini_embedding_model,
    google_api_key=settings.gemini_api_key,
    batch_size=settings.embed_ingest_batch_size,
)
