# Quick Start Guide — Multimodal RAG Application

## 🚀 Installation

### 1. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# Copy the environment template
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

## 🎯 Running the Application

```bash
streamlit run app/streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 How to Use

### Step 1: Upload Documents
- Click **Browse files** in the sidebar
- Upload PDFs, Word docs, text files, or images
- Supported formats: `.pdf`, `.txt`, `.docx`, `.png`, `.jpg`, `.jpeg`, `.webp`

### Step 2: Index Your Data
- Click **⚡ Process & Index**
- Wait for the pipeline to complete:
  - 📥 Ingesting files
  - ✂️ Chunking documents
  - 🔢 Generating embeddings
  - 💾 Storing in ChromaDB

### Step 3: Ask Questions
- Type your question in the main panel
- Click **🔍 Search & Answer**
- View the AI-generated answer with sources
- Expand **📎 Retrieved Context** to see evidence

## ⚙️ Configuration

Edit `config/config.yaml` to customize:

### Chunking Parameters
```yaml
chunking:
  text_chunk_size: 512        # Smaller = more granular
  text_chunk_overlap: 64      # Context preservation
  image_tile_size: [224, 224] # CLIP-optimized size
```

### Retrieval Settings
```yaml
chromadb:
  top_k: 5                    # Results per modality
  distance_metric: "cosine"   # cosine | l2 | ip
```

### LLM Configuration
```yaml
llm:
  provider: "openai"          # openai | huggingface
  model_name: "gpt-4o"
  temperature: 0.2            # Lower = more focused
  max_tokens: 1024
```

## 🧪 Running Tests

```bash
# Install pytest
pip install pytest

# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_embeddings.py

# Run with verbose output
pytest -v tests/
```

## 🔧 Troubleshooting

### Issue: OpenAI API Error
**Solution:** Check that `OPENAI_API_KEY` in `.env` is valid

### Issue: ChromaDB Permission Error
**Solution:** Ensure `data/chroma_db/` directory is writable

### Issue: Model Download Failures
**Solution:** 
- Check internet connection
- Models download on first run (may take time)
- `sentence-transformers` downloads ~90MB
- CLIP model downloads ~600MB

### Issue: Out of Memory
**Solution:** Reduce batch size in `embeddings/embedder_factory.py`:
```python
BATCH_SIZE = 16  # Default is 32
```

## 📊 Project Structure

```
rag_multimodal/
├── app/                    # Streamlit UI
├── ingestion/              # Document loaders
├── chunking/               # Text & image splitters
├── embeddings/             # SentenceTransformer & CLIP
├── vectorstore/            # ChromaDB wrapper
├── retriever/              # Multimodal search
├── generator/              # LLM response generation
├── utils/                  # Logging, file helpers
├── config/                 # YAML config & settings
├── data/                   # Storage (gitignored)
└── tests/                  # Unit tests
```

## 🎓 Architecture Flow

```
1. USER UPLOADS FILES
   ↓
2. INGESTION MODULE
   - PDF → PyMuPDF
   - DOCX → python-docx
   - Images → PIL
   ↓
3. CHUNKING MODULE
   - Text → RecursiveCharacterTextSplitter (512 tokens, 64 overlap)
   - Images → 224x224 tiles
   ↓
4. EMBEDDING MODULE
   - Text → all-MiniLM-L6-v2 (384-dim)
   - Images → CLIP ViT-B/32 (512-dim)
   ↓
5. VECTORSTORE MODULE
   - Store in ChromaDB (persistent disk)
   - Two collections: text_chunks, image_chunks
   ↓
6. USER ASKS QUERY
   ↓
7. RETRIEVER MODULE
   - Embed query with SentenceTransformer
   - Search both collections
   - Merge & rank by similarity
   ↓
8. GENERATOR MODULE
   - Build prompt with context
   - Call OpenAI GPT-4o
   - Return grounded answer
```

## 🚀 Next Steps

### Stretch Goals (Optional Enhancements)

1. **Hybrid Search**: Combine semantic + keyword (BM25) ranking
2. **Streaming Responses**: Use `st.write_stream` for real-time output
3. **Chat History**: Multi-turn conversation with context
4. **CLIP Text Encoder**: Better image query matching
5. **Source Filtering**: Query specific documents only
6. **Document Management**: Delete indexed sources via UI

### Example Modifications

**Switch to HuggingFace LLM:**
```yaml
# config/config.yaml
llm:
  provider: "huggingface"
  model_name: "mistralai/Mistral-7B-Instruct-v0.2"
```

**Increase chunk size for longer context:**
```yaml
chunking:
  text_chunk_size: 1024
  text_chunk_overlap: 128
```

**Change embedding models:**
```yaml
embeddings:
  text_model: "sentence-transformers/all-mpnet-base-v2"
  image_model: "openai/clip-vit-large-patch14"
```

## 📚 Additional Resources

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Sentence Transformers](https://www.sbert.net/)
- [OpenAI API Reference](https://platform.openai.com/docs/)

## ❓ Getting Help

1. Check logs in the Streamlit terminal
2. Review `utils/logger.py` output
3. Run tests to verify modules: `pytest tests/`
4. Check ChromaDB stats in sidebar
