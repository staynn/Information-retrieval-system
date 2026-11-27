import chromadb
from embedder import BGEM3Embedder

client = chromadb.HttpClient(host="localhost", port=8001)
collection = client.get_collection(name="document_chunks")
print(collection.metadata)
print("------------------------------")
embedder = BGEM3Embedder()

queries = [
    "How do you keep context from getting cut off at the edges when splitting text?",
    "Comment découper un document Markdown en gardant la structure des titres intacte ?",
    "ما هو حجم المتجه الناتج عن نموذج التضمين؟",
    "What is the best recipe for baking sourdough bread?",
]

for q in queries:
    query_vec = embedder.embed([q])  # Shape: (1, 1024)
    results = collection.query(
        query_embeddings=query_vec,
        n_results=2,
        include=["documents", "metadatas", "distances"]
    )
    print(f"\nQuery: {q}")
    for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        print(f"  Distance: {dist:.4f} | Section: {meta.get('section')} | Text: {doc[:90]}...")
"""
import chromadb

client = chromadb.HttpClient(host="localhost", port=8001)
collection = client.get_collection(name="document_chunks")

print("Total chunks stored:", collection.count())

results = collection.get(
    limit=5,
    include=["documents", "metadatas", "embeddings"]  # <-- Added "embeddings" here
)

for i in range(len(results["ids"])):
    print(f"\n--- Chunk {i+1} ---")
    print("ID:", results["ids"][i])
    print("Metadata:", results["metadatas"][i])
    print("Text preview:", results["documents"][i][:150], "...")
    print("Embedding (first 5):", results["embeddings"][i][:5])  # <-- Index [i] then [:5]
    print("Embedding length:", len(results["embeddings"][i]))      # Should be 1024
"""