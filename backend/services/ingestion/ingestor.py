from chunker import chunk_markdown_file
from embedder import BGEM3Embedder
import chromadb
import os
from dotenv import load_dotenv
load_dotenv(".env")
chroma_client = chromadb.HttpClient(
    host=os.getenv("CHROMA_HOST"),
    port=int(os.getenv("CHROMA_PORT"))
)
chroma_collection = chroma_client.get_or_create_collection(name="document_chunks", metadata={"hnsw:space": "cosine"})
model = BGEM3Embedder()
def ingest_file(file_path: str):
    chunks = chunk_markdown_file(file_path=file_path, doc_id=1, chunk_size=1000, chunk_overlap=150, strip_headers=False)
    if not chunks:
        return
    doc_id = chunks["doc_id"]
    chroma_collection = chroma_collection.delete(where={"doc_id": doc_id})
    embeddings = model.embed([chunk.page_content for chunk in chunks])
    chroma_collection.upsert(
            ids=[f"{os.path.basename(file_path)}_chunk_{i}" for i in range(len(chunks))],
            documents=[chunk.page_content for chunk in chunks],
            embeddings=embeddings,
            metadatas=[chunk.metadata for chunk in chunks])
    print(f"Successfully pushed {len(chunks)} chunks from '{os.path.basename(file_path)}' to Chroma.")
ingest_file("backend/services/ingestion/sample.md")