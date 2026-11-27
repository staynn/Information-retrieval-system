# Retrieval-Augmented Generation (RAG) Architecture Guide

## 1. Overview
Retrieval-Augmented Generation (RAG) combines dense semantic search with large language models to answer questions grounded in private or up-to-date documents. Instead of relying solely on parametric weights, the system fetches relevant context chunks from a vector database before generating a response.

## 2. Document Ingestion Pipeline
A reliable ingestion pipeline transforms raw user uploads into searchable vector representations through three core stages:

### 2.1 Chunking Strategy
Documents are split into smaller, semantically coherent passages so each embedding captures focused meaning:
* **Fixed-size chunking:** Splits text by character or token count with a small overlap (e.g., 10–15%) to preserve boundary context.
* **Markdown-aware chunking:** Splits along structural headers (`#`, `##`, `###`) so sections remain intact.
* **Semantic chunking:** Groups sentences together based on embedding similarity shifts.

### 2.2 Multilingual Embedding Generation
Each text chunk is encoded into a fixed-length 1,024-dimensional dense vector using `BAAI/bge-m3`. Because BGE-M3 supports over 100 languages and context windows up to 8,192 tokens, queries in one language can retrieve matching passages written in another language.

| Parameter | Value | Purpose |
| :--- | :--- | :--- |
| Model | `BAAI/bge-m3` | Multilingual dense, sparse, and multi-vector embeddings |
| Vector Dimension | 1024 | Fixed 1D float array per chunk |
| Normalization | L2 (`True`) | Unit-length vectors for fast cosine/L2 similarity |
| Max Sequence Length | 8192 tokens | Handles long paragraphs without premature truncation |

### 2.3 Vector Storage in ChromaDB
Once embedded, chunks, vectors, and metadata are pushed over HTTP to a containerized ChromaDB instance.

```python
collection.add(
    ids=["sample_chunk_01"],
    documents=["Example chunk text stored alongside its vector."],
    embeddings=[[0.012, -0.034, 0.056]],
    metadatas=[{"source": "sample.md", "section": "Vector Storage"}]
)
```

## 3. Multilingual Test Passages
Use the following passages to verify cross-lingual semantic retrieval in your ChromaDB collection:

* **English:** Hardware acceleration on a GPU significantly reduces embedding latency when processing large batches of long technical documents.
* **French:** L'accélération matérielle sur un processeur graphique réduit considérablement la latence d'encodage lors du traitement de grands lots de documents techniques.
* **Arabic:** يؤدي تسريع الأجهزة باستخدام معالج الرسوميات إلى تقليل زمن استجابة التضمين بشكل كبير عند معالجة دفعات كبيرة من المستندات التقنية الطويلة.

## 4. Retrieval Evaluation Checklist
1. Confirm that every chunk stored in ChromaDB has an embedding length of `1024`.
2. Verify that querying in French or Arabic retrieves the matching English technical passage with high similarity.
3. Check that metadata filters (`source == "sample.md"`) isolate results to the uploaded file.
