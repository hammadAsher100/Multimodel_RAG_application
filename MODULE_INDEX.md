# Module Index — Complete Reference

Quick reference for all 32 Python modules in the Multimodal RAG application.

---

## 📱 Application Layer

### `app/streamlit_app.py`
**Purpose:** Main Streamlit UI entry point  
**Features:**
- File upload interface (sidebar)
- Document indexing progress tracking
- Query input and search
- Answer display with sources
- Retrieved context viewer
- Database statistics
- Index reset functionality

**Key Functions:**
- `get_store()` — Cached ChromaDB initialization
- Upload handler with temp file management
- Query-answer workflow with streaming status

---

## 📥 Ingestion Layer

### `ingestion/text_loader.py`
**Purpose:** Load text from PDF, DOCX, TXT files  
**Functions:**
- `load_pdf(file_path)` — Extract text per page using PyMuPDF
- `load_txt(file_path)` — Read plain text files
- `load_docx(file_path)` — Parse Word documents
- `load_text_file(file_path)` — Router for all text formats

**Returns:** List of dicts with `content`, `source`, `page`, `type`

### `ingestion/image_loader.py`
**Purpose:** Load and preprocess images  
**Functions:**
- `_fallback_caption(file_path)` — Generate caption from filename
- `load_image_file(file_path)` — Load PNG/JPG/WEBP with PIL
- Auto-resize to 1024px max dimension

**Returns:** List of dicts with `content` (PIL Image), `caption`, `source`, `type`

### `ingestion/data_pipeline.py`
**Purpose:** Unified ingestion coordinator  
**Functions:**
- `ingest_files(file_paths)` — Process mixed file types
- Detects file type via extension
- Routes to appropriate loader
- Returns separate text_docs and image_docs lists

---

## ✂️ Chunking Layer

### `chunking/text_chunker.py`
**Purpose:** Split text into overlapping chunks  
**Functions:**
- `chunk_documents(docs)` — Process list of text documents
- Uses `RecursiveCharacterTextSplitter` from LangChain
- Parameters: 512 tokens, 64 overlap
- Preserves all metadata (source, page)

**Returns:** List of chunk dicts with `chunk_id`, `text`, `source`, `page`

### `chunking/image_chunker.py`
**Purpose:** Tile images into fixed-size regions  
**Functions:**
- `chunk_images(image_docs)` — Process list of images
- Tiles large images (≥448px) into 224x224 patches
- Small images treated as single chunk
- Preserves tile coordinates

**Returns:** List of chunk dicts with `chunk_id`, `image`, `caption`, `tile_coords`

---

## 🔢 Embeddings Layer

### `embeddings/text_embedder.py`
**Purpose:** Generate text embeddings using SentenceTransformer  
**Model:** `all-MiniLM-L6-v2` (384-dimensional)  
**Functions:**
- `_get_model()` — Singleton model loader
- `embed_texts(texts)` — Batch embedding with L2 normalization

**Returns:** `numpy.ndarray` of shape `(N, 384)`, dtype `float32`

### `embeddings/image_embedder.py`
**Purpose:** Generate image embeddings using CLIP  
**Model:** `openai/clip-vit-base-patch32` (512-dimensional)  
**Functions:**
- `_get_model()` — Singleton model + processor loader
- `embed_images(images)` — Batch embedding with L2 normalization

**Returns:** `numpy.ndarray` of shape `(N, 512)`, dtype `float32`

### `embeddings/embedder_factory.py`
**Purpose:** Batch embedding with type routing  
**Functions:**
- `batch_embed_chunks(chunks)` — Process mixed text/image chunks
- Separates by type, embeds in batches of 32
- Adds `embedding` key to each chunk dict in-place

**Returns:** Original list with embeddings added

---

## 🗄️ Vector Store Layer

### `vectorstore/schema.py`
**Purpose:** Shared data structures  
**Classes:**
- `ChunkMetadata` — Dataclass for chunk metadata
  - Fields: `chunk_id`, `source`, `chunk_type`, `text`, `caption`, `page`, `tile_coords`, `similarity_score`
  - Methods: `to_dict()`, `from_chroma_result()`

### `vectorstore/chroma_store.py`
**Purpose:** ChromaDB wrapper and interface  
**Collections:**
- `text_chunks` — SentenceTransformer embeddings
- `image_chunks` — CLIP embeddings

**Functions:**
- `__init__()` — Initialize persistent client
- `add_text_chunks(chunks)` — Upsert text embeddings
- `add_image_chunks(chunks)` — Upsert image embeddings
- `query_text(embedding, top_k)` — Search text collection
- `query_images(embedding, top_k)` — Search image collection
- `reset_collections()` — Delete and recreate
- `stats()` — Get collection counts
- `_parse_results(results)` — Convert ChromaDB results to ChunkMetadata

---

## 🔍 Retrieval Layer

### `retriever/retriever.py`
**Purpose:** Multimodal semantic search  
**Classes:**
- `MultimodalRetriever` — Main retrieval engine

**Functions:**
- `__init__(store)` — Initialize with ChromaStore
- `retrieve(query, top_k, include_images, source_filter)` — Main search
  - Embeds query with SentenceTransformer
  - Searches text collection
  - Optionally searches image collection
  - Merges, deduplicates, ranks by similarity
  - Returns top-K results

**Returns:** List of `ChunkMetadata` objects sorted by score

---

## 🤖 Generator Layer

### `generator/response_generator.py`
**Purpose:** LLM-based answer generation  
**Providers:** OpenAI GPT-4o, HuggingFace

**Functions:**
- `_build_prompt(query, chunks)` — Construct context-aware prompt
- `generate_response(query, chunks)` — Main generation function
- `_openai_generate(prompt, sources, count)` — Call OpenAI API
- `_hf_generate(prompt, sources, count)` — Use HuggingFace pipeline

**Returns:** Dict with `answer`, `sources`, `chunks_used`

---

## 🛠️ Utilities Layer

### `utils/logger.py`
**Purpose:** Centralized logging  
**Functions:**
- `get_logger(name)` — Get or create logger for module
- Formats: `[timestamp] LEVEL module — message`
- Level: INFO (change to DEBUG for verbose)

**Usage:** `logger = get_logger(__name__)`

### `utils/file_utils.py`
**Purpose:** File type detection and path helpers  
**Constants:**
- `SUPPORTED_TEXT_EXTENSIONS` — {.pdf, .txt, .docx}
- `SUPPORTED_IMAGE_EXTENSIONS` — {.png, .jpg, .jpeg, .webp}

**Functions:**
- `detect_file_type(path)` — Returns "text" or "image"
- `ensure_dir(path)` — Create directory if missing

### `utils/image_utils.py`
**Purpose:** PIL and image helpers  
**Functions:**
- `pil_to_base64(image, fmt)` — Convert PIL to base64 string
- `base64_to_pil(b64_str)` — Convert base64 to PIL Image
- `resize_image(image, max_dim)` — Proportional resize

---

## ⚙️ Configuration Layer

### `config/config.yaml`
**Purpose:** All tunable parameters  
**Sections:**
- `chunking` — Chunk sizes, overlap, tile dimensions
- `embeddings` — Model names and dimensions
- `chromadb` — Persist path, collection names, top-k, metric
- `llm` — Provider, model, temperature, tokens, system prompt
- `streamlit` — UI settings

### `config/settings.py`
**Purpose:** Config loader and environment manager  
**Loads:**
- YAML config from `config.yaml`
- Environment variables from `.env`

**Exports:**
- `CHUNK_SIZE`, `CHUNK_OVERLAP`
- `TEXT_MODEL`, `IMAGE_MODEL`
- `CHROMA_PERSIST_DIR`, `TOP_K`, `DISTANCE_METRIC`
- `LLM_PROVIDER`, `LLM_MODEL`, `LLM_TEMPERATURE`
- `OPENAI_API_KEY`, `HUGGINGFACE_TOKEN`

**Usage:** `from config.settings import TOP_K`

---

## 🧪 Test Layer

### `tests/test_ingestion.py`
**Tests:**
- `test_load_txt_file()` — Text file loading
- `test_unsupported_file_type()` — Error handling
- `test_ingest_files_mixed()` — Mixed text + image ingestion

### `tests/test_chunking.py`
**Tests:**
- `test_chunk_documents()` — Text splitting with overlap
- `test_chunk_images_small()` — Small images not tiled
- `test_chunk_images_large()` — Large images tiled to grid

### `tests/test_embeddings.py`
**Tests:**
- `test_embed_texts()` — Text embedding generation
- `test_embed_images()` — Image embedding generation
- `test_batch_embed_chunks()` — Mixed chunk embedding

### `tests/test_retriever.py`
**Tests:**
- `test_retriever_initialization()` — Retriever setup
- `test_retrieve_empty_db()` — Empty database handling

### `tests/test_generator.py`
**Tests:**
- `test_build_prompt()` — Prompt construction
- `test_generate_response_structure()` — Response format validation

---

## 📊 Module Statistics

| Layer | Modules | Total Lines | Key Dependencies |
|-------|---------|-------------|------------------|
| App | 1 | ~200 | streamlit |
| Ingestion | 3 | ~180 | fitz, docx, PIL |
| Chunking | 2 | ~100 | langchain |
| Embeddings | 3 | ~150 | sentence-transformers, transformers |
| Vector Store | 2 | ~300 | chromadb |
| Retrieval | 1 | ~80 | numpy |
| Generation | 1 | ~130 | openai |
| Utils | 3 | ~100 | logging, pathlib, PIL |
| Config | 2 | ~100 | yaml, dotenv |
| Tests | 5 | ~250 | pytest |
| **Total** | **22** | **~1,590** | **13 libraries** |

---

## 🔗 Module Dependencies Graph

```
streamlit_app.py
    ↓
data_pipeline.py → text_loader.py, image_loader.py
    ↓                   ↓
text_chunker.py    image_chunker.py
    ↓                   ↓
embedder_factory.py → text_embedder.py, image_embedder.py
    ↓
chroma_store.py ← schema.py
    ↓
retriever.py
    ↓
response_generator.py
    ↓
[Answer returned to UI]

[Cross-cutting]
logger.py ← [used by all modules]
settings.py ← [used by all modules]
file_utils.py ← [used by ingestion]
image_utils.py ← [used by ingestion + chunking]
```

---

## 🎯 Entry Points

### Main Application
```bash
streamlit run app/streamlit_app.py
```

### Module Demos
```bash
# Test text loader
python -m ingestion.text_loader sample.pdf

# Test image loader
python -m ingestion.image_loader image.png

# Verify setup
python verify_setup.py

# Run tests
pytest tests/ -v
```

---

## 📖 Quick Reference

### Import Patterns
```python
# Ingestion
from ingestion.data_pipeline import ingest_files

# Chunking
from chunking.text_chunker import chunk_documents
from chunking.image_chunker import chunk_images

# Embeddings
from embeddings.embedder_factory import batch_embed_chunks

# Vector Store
from vectorstore.chroma_store import ChromaStore
from vectorstore.schema import ChunkMetadata

# Retrieval
from retriever.retriever import MultimodalRetriever

# Generation
from generator.response_generator import generate_response

# Config
from config.settings import TOP_K, CHUNK_SIZE

# Utils
from utils.logger import get_logger
```

### Typical Workflow
```python
# 1. Ingest
text_docs, image_docs = ingest_files(["doc.pdf", "img.png"])

# 2. Chunk
text_chunks = chunk_documents(text_docs)
image_chunks = chunk_images(image_docs)

# 3. Embed
all_chunks = batch_embed_chunks(text_chunks + image_chunks)

# 4. Store
store = ChromaStore()
store.add_text_chunks([c for c in all_chunks if c["type"] == "text"])
store.add_image_chunks([c for c in all_chunks if c["type"] == "image"])

# 5. Retrieve
retriever = MultimodalRetriever(store)
results = retriever.retrieve("What is this about?", top_k=5)

# 6. Generate
answer = generate_response("What is this about?", results)
print(answer["answer"])
```

---

## 🔍 Finding Specific Functionality

| Need | Module | Function |
|------|--------|----------|
| Load PDF | `ingestion/text_loader.py` | `load_pdf()` |
| Load Image | `ingestion/image_loader.py` | `load_image_file()` |
| Split Text | `chunking/text_chunker.py` | `chunk_documents()` |
| Tile Image | `chunking/image_chunker.py` | `chunk_images()` |
| Embed Text | `embeddings/text_embedder.py` | `embed_texts()` |
| Embed Image | `embeddings/image_embedder.py` | `embed_images()` |
| Search DB | `retriever/retriever.py` | `retrieve()` |
| Call LLM | `generator/response_generator.py` | `generate_response()` |
| Log Message | `utils/logger.py` | `get_logger(__name__)` |
| Get Config | `config/settings.py` | Import constant |

---

**See individual module docstrings for detailed API documentation.**
