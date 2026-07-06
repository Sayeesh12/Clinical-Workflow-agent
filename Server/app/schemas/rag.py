from pydantic import BaseModel


class SOPChunk(BaseModel):
    content: str
    source: str
    page: int | None = None


class SOPRetrievalResult(BaseModel):
    chunks: list[SOPChunk]
    count: int
