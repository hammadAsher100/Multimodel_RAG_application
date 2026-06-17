# Development Guide

## 🛠️ Extending the Multimodal RAG System

This guide covers how to add new features, integrate additional models, and customize the pipeline.

## 📋 Table of Contents
1. [Adding New Document Loaders](#adding-new-document-loaders)
2. [Switching Embedding Models](#switching-embedding-models)
3. [Implementing Hybrid Search](#implementing-hybrid-search)
4. [Adding Streaming Responses](#adding-streaming-responses)
5. [Custom Chunking Strategies](#custom-chunking-strategies)
6. [Debugging Tips](#debugging-tips)

---

## Adding New Document Loaders

### Example: Adding Excel Support

**Step 1: Update file_utils.py**
```python
# utils/file_utils.py
SUPPORTED_TEXT_EXTENSIONS = {".pdf", ".txt", ".docx", ".xlsx"}  # Add .xlsx
```

**Step 2: Create loader function**
```python
# ingestion/text_loader.py
import pandas as pd

def load_xlsx(file_path: Path) -> Generator[dict, None, None]:
    """Yield one dict per worksheet from an Excel file."""
    try:
        excel_file = pd.ExcelFile(str(file_path))
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            content = df.to_string(index=False)
            if content.strip():
                yield {
                    "content": content,
                    "source": file_path.name,
                    "page": 0,
                    "type": "text",
                    "sheet": sheet_name
                }
        logger.info(f"Loaded XLSX: {file_path.name}")
    except Exception as e:
        logger.error(f"Failed to load XLSX {file_path}: {e}")
```

**Step 3: Register in router**
```python
# ingestion/text_loader.py
def load_text_file(file_path: str | Path) -> list[dict]:
    path = Path(file_path)
    ext = path.suffix.lower()
    loaders = {
        ".pdf": load_pdf,
        ".txt": load_txt,
        ".docx": load_docx,
        ".xlsx": load_xlsx  # Add here
    }
    loader = loaders.get(ext)
    if loader is None:
        raise ValueError(f"Unsupported text format: {ext}")
    return list(loader(path))
```

**Step 4: Update Streamlit UI**
```python
# app/streamlit_app.py
uploaded_files = st.file_uploader(
    "Upload documents or images",
    type=["pdf", "txt", "docx", "xlsx", "png", "jpg", "jpeg", "webp"],  # Add xlsx
    accept_multiple_files=True,
)
```

---

## Switching Embedding Models

### Text Embeddings

**Option 1: Smaller/Faster Model**
```yaml
# config/config.yaml
embeddings:
  text_model: "all-MiniLM-L6-v2"  # 384-dim, fast
  text_embedding_dim: 384
```

**Option 2: Better Quality**
```yaml
embeddings:
  text_model: "sentence-transformers/all-mpnet-base-v2"  # 768-dim, slower
  text_embedding_dim: 768
```

**Option 3: Multilingual**
```yaml
embeddings:
  text_model: "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
  text_embedding_dim: 768
```

### Image Embeddings

**Larger CLIP Model**
```yaml
embeddings:
  image_model: "openai/clip-vit-large-patch14"
  image_embedding_dim: 768
```

**No Code Changes Required** — models auto-download on first run.

---

## Implementing Hybrid Search

Combine semantic search with keyword (BM25) search for better retrieval.

**Step 1: Install BM25**
```bash
pip install rank-bm25
```

**Step 2: Create BM25 index**
```python
# vectorstore/bm25_index.py
from rank_bm25 import BM25Okapi
import pickle
from pathlib import Path

class BM25Index:
    def __init__(self, persist_path: str = "data/bm25_index.pkl"):
        self.persist_path = Path(persist_path)
        self.corpus = []
        self.bm25 = None
        self._load()
    
    def add_documents(self, texts: list[str], ids: list[str]):
        """Add documents to BM25 index."""
        tokenized = [doc.lower().split() for doc in texts]
        self.corpus.extend(zip(ids, tokenized))
        self._rebuild()
    
    def _rebuild(self):
        """Rebuild BM25 index from corpus."""
        if not self.corpus:
            return
        _, tokenized_corpus = zip(*self.corpus)
        self.bm25 = BM25Okapi(list(tokenized_corpus))
        self._save()
    
    def search(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        """Return (doc_id, score) tuples."""
        if not self.bm25:
            return []
        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        doc_ids = [doc_id for doc_id, _ in self.corpus]
        ranked = sorted(zip(doc_ids, scores), key=lambda x: x[1], reverse=True)
        return ranked[:top_k]
    
    def _save(self):
        with open(self.persist_path, 'wb') as f:
            pickle.dump(self.corpus, f)
    
    def _load(self):
        if self.persist_path.exists():
            with open(self.persist_path, 'rb') as f:
                self.corpus = pickle.load(f)
            self._rebuild()
```

**Step 3: Modify ChromaStore to index both**
```python
# vectorstore/chroma_store.py
from vectorstore.bm25_index import BM25Index

class ChromaStore:
    def __init__(self):
        # ... existing code ...
        self.bm25_text = BM25Index("data/bm25_text.pkl")
    
    def add_text_chunks(self, chunks: list[dict]) -> None:
        # Existing ChromaDB upsert
        # ... existing code ...
        
        # Add to BM25
        texts = [c["text"] for c in chunks]
        ids = [c["chunk_id"] for c in chunks]
        self.bm25_text.add_documents(texts, ids)
```

**Step 4: Create hybrid retriever**
```python
# retriever/hybrid_retriever.py
class HybridRetriever(MultimodalRetriever):
    def retrieve(self, query: str, top_k: int = TOP_K, alpha: float = 0.5, **kwargs):
        """
        Hybrid retrieval: alpha * semantic + (1-alpha) * BM25
        alpha=1.0 → pure semantic
        alpha=0.0 → pure keyword
        """
        # Semantic scores
        semantic_results = super().retrieve(query, top_k=top_k*2, **kwargs)
        semantic_scores = {c.chunk_id: c.similarity_score for c in semantic_results}
        
        # BM25 scores
        bm25_results = self._store.bm25_text.search(query, top_k=top_k*2)
        bm25_scores = {doc_id: score for doc_id, score in bm25_results}
        
        # Normalize scores to [0, 1]
        max_semantic = max(semantic_scores.values()) if semantic_scores else 1.0
        max_bm25 = max(bm25_scores.values()) if bm25_scores else 1.0
        
        # Merge with weighted sum
        all_ids = set(semantic_scores.keys()) | set(bm25_scores.keys())
        hybrid_scores = {}
        for chunk_id in all_ids:
            sem = semantic_scores.get(chunk_id, 0.0) / max_semantic
            bm = bm25_scores.get(chunk_id, 0.0) / max_bm25
            hybrid_scores[chunk_id] = alpha * sem + (1 - alpha) * bm
        
        # Sort and return top-k
        ranked_ids = sorted(hybrid_scores, key=hybrid_scores.get, reverse=True)[:top_k]
        return [c for c in semantic_results if c.chunk_id in ranked_ids]
```

---

## Adding Streaming Responses

Enable real-time token streaming from OpenAI.

**Modify response_generator.py:**
```python
def _openai_generate_stream(prompt: str, sources: list[str], chunk_count: int):
    """Stream OpenAI response token-by-token."""
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    stream = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": LLM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        stream=True  # Enable streaming
    )
    
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
```

**Update Streamlit UI:**
```python
# app/streamlit_app.py
if st.button("🔍 Search & Answer"):
    # ... existing retrieval code ...
    
    st.subheader("💬 Answer")
    answer_placeholder = st.empty()
    full_answer = ""
    
    for token in _openai_generate_stream(prompt, sources, len(results)):
        full_answer += token
        answer_placeholder.markdown(full_answer + "▌")  # Blinking cursor
    
    answer_placeholder.markdown(full_answer)  # Final answer
```

---

## Custom Chunking Strategies

### Semantic Chunking

Split by topic boundaries instead of fixed size.

```python
# chunking/semantic_chunker.py
from sentence_transformers import SentenceTransformer
import numpy as np

def chunk_by_semantics(text: str, threshold: float = 0.5) -> list[str]:
    """
    Split text at points where semantic similarity drops below threshold.
    """
    sentences = text.split('. ')
    if len(sentences) < 2:
        return [text]
    
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(sentences)
    
    # Calculate cosine similarity between adjacent sentences
    similarities = []
    for i in range(len(embeddings) - 1):
        sim = np.dot(embeddings[i], embeddings[i+1])
        similarities.append(sim)
    
    # Split where similarity drops
    chunks = []
    current_chunk = [sentences[0]]
    
    for i, sim in enumerate(similarities):
        if sim < threshold:
            chunks.append('. '.join(current_chunk) + '.')
            current_chunk = [sentences[i+1]]
        else:
            current_chunk.append(sentences[i+1])
    
    if current_chunk:
        chunks.append('. '.join(current_chunk) + '.')
    
    return chunks
```

---

## Debugging Tips

### Enable Verbose Logging

```python
# utils/logger.py
def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s:%(lineno)d — %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)  # Change from INFO to DEBUG
    return logger
```

### Inspect ChromaDB Collections

```python
# debug_chroma.py
from vectorstore.chroma_store import ChromaStore

store = ChromaStore()
stats = store.stats()
print(f"Text chunks: {stats['text_chunks']}")
print(f"Image chunks: {stats['image_chunks']}")

# Peek at a few text chunks
results = store._text_col.get(limit=3, include=["metadatas", "documents"])
for meta, doc in zip(results["metadatas"], results["documents"]):
    print(f"\nSource: {meta['source']}")
    print(f"Text: {doc[:100]}...")
```

### Test Individual Modules

```bash
# Test text loader
python -m ingestion.text_loader sample.pdf

# Test embeddings
python -c "from embeddings.text_embedder import embed_texts; print(embed_texts(['test']).shape)"

# Test image loader
python -m ingestion.image_loader sample.png
```

### Profile Performance

```python
import cProfile
import pstats

# Profile the ingestion pipeline
cProfile.run('ingest_files(["large_doc.pdf"])', 'profile_stats')
stats = pstats.Stats('profile_stats')
stats.sort_stats('cumulative')
stats.print_stats(20)
```

---

## Common Pitfalls

### 1. Embedding Dimension Mismatch
**Error**: `RuntimeError: mat1 and mat2 shapes cannot be multiplied`

**Solution**: Ensure `text_embedding_dim` in config matches model output
```python
from embeddings.text_embedder import embed_texts
print(embed_texts(["test"]).shape)  # Check actual dimension
```

### 2. ChromaDB Lock Error
**Error**: `sqlite3.OperationalError: database is locked`

**Solution**: Only one ChromaStore instance should exist. Use `@st.cache_resource`:
```python
@st.cache_resource
def get_store():
    return ChromaStore()
```

### 3. Out of Memory on GPU
**Solution**: Reduce batch size or force CPU:
```python
# embeddings/image_embedder.py
import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""  # Disable GPU
```

### 4. Slow Streamlit Reruns
**Solution**: Cache expensive operations:
```python
@st.cache_data
def expensive_operation(param):
    # Heavy computation here
    return result
```

---

## Contribution Guidelines

### Code Style
- Follow PEP 8
- Use type hints everywhere
- Docstrings in Google style
- Max line length: 100 characters

### Testing
- Write unit tests for new features
- Aim for >80% coverage
- Use `pytest` fixtures for shared setup

### Pull Request Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation

## Testing
Describe tests performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Added unit tests
- [ ] Updated documentation
- [ ] All tests pass
```

---

## Resources

- [Sentence Transformers Docs](https://www.sbert.net/)
- [ChromaDB API](https://docs.trychroma.com/api-reference)
- [Streamlit Components](https://docs.streamlit.io/library/components)
- [CLIP Paper](https://arxiv.org/abs/2103.00020)
