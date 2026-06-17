# 🎯 Multimodal RAG Application

> A production-ready Retrieval-Augmented Generation system that understands both **text** and **images**. Upload documents (PDFs, Word, TXT) and images, then get AI-powered answers grounded in your content.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📖 What This Does

This application enables **semantic search** across your document collection using state-of-the-art AI models:

- **📄 Text Understanding**: PDFs, Word documents, plain text files
- **🖼️ Image Understanding**: PNG, JPG, JPEG, WEBP formats  
- **🔍 Intelligent Search**: Find relevant content using natural language queries
- **🤖 AI-Powered Answers**: Get synthesized responses with source citations
- **💾 Persistent Storage**: ChromaDB vector database for fast retrieval

### Use Cases

- "What are the key findings in the Q3 report?" *(searches PDFs)*
- "Summarize the contract terms" *(searches Word docs)*
- "What's shown in the product diagrams?" *(searches images)*
- "Compare the data from both charts" *(multimodal search)*

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Groq API key ([Get one free](https://console.groq.com/))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/hammadAsher100/Multimodel_RAG_application.git
   cd Multimodel_RAG_application
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API key**
   ```bash
   # Copy the example environment file
   copy .env.example .env  # Windows
   # or
   cp .env.example .env    # Linux/Mac
   
   # Edit .env and add your Groq API key
   GROQ_API_KEY=your_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app/streamlit_app.py
   ```

The app will open automatically at `http://localhost:8501` 🎉

---

## 🎨 Features

### 🔄 Complete RAG Pipeline

```
Upload Documents → Ingest → Chunk → Embed → Store in ChromaDB
                                                      ↓
    Query → Embed Query → Search Vector DB → LLM Generation → Answer
```

### 📚 Supported Formats

| Format | Extensions | Processing |
|--------|-----------|------------|
| PDF | `.pdf` | PyMuPDF page extraction |
| Word | `.docx` | python-docx parsing |
| Text | `.txt` | UTF-8 encoding |
| Images | `.png`, `.jpg`, `.jpeg`, `.webp` | PIL with auto-resize |

### 🧠 AI Models

- **Text Embeddings**: SentenceTransformer `all-MiniLM-L6-v2` (384-dim)
- **Image Embeddings**: CLIP `ViT-B/32` (512-dim)
- **LLM**: Groq's Llama 3.3 70B (ultra-fast inference)
- **Vector Database**: ChromaDB with persistent storage

### ✨ Key Capabilities

- ✅ **Multimodal Understanding**: Search across text and images simultaneously
- ✅ **Semantic Search**: Find content by meaning, not just keywords
- ✅ **Source Attribution**: Every answer shows which documents were used
- ✅ **Configurable**: Tune all parameters without changing code
- ✅ **Production-Ready**: Full error handling, logging, and testing
- ✅ **Type-Safe**: Complete type hints throughout codebase

---

## 📱 How to Use

### 1️⃣ Upload Documents

- Click **Browse files** in the sidebar
- Select PDFs, Word docs, text files, or images
- Multiple files supported

### 2️⃣ Index Your Data

- Click **⚡ Process & Index**
- Watch the progress:
  - 📥 Ingesting files
  - ✂️ Chunking documents
  - 🔢 Generating embeddings
  - 💾 Storing in ChromaDB

### 3️⃣ Ask Questions

- Type your question in the main panel
- Click **🔍 Search & Answer**
- View AI-generated answer with sources
- Expand **📎 Retrieved Context** to see evidence

### 4️⃣ Manage Your Database

- View statistics in sidebar (chunk counts)
- Click **🗑️ Reset index** to clear all data

---

## ⚙️ Configuration

All settings are in `config/config.yaml` — no code changes needed!

### Chunking Parameters

```yaml
chunking:
  text_chunk_size: 512        # Smaller = more granular search
  text_chunk_overlap: 64      # Context preservation between chunks
  image_tile_size: [224, 224] # CLIP-optimized dimensions
```

### Embedding Models

```yaml
embeddings:
  text_model: "all-MiniLM-L6-v2"              # Fast, 384-dim
  image_model: "openai/clip-vit-base-patch32" # Standard CLIP
```

### Retrieval Settings

```yaml
chromadb:
  top_k: 5                    # Results per query
  distance_metric: "cosine"   # cosine | l2 | ip
```

### LLM Configuration

```yaml
llm:
  provider: "groq"            # Using Groq for fast inference
  model_name: "llama-3.3-70b-versatile"
  temperature: 0.2            # Lower = more focused responses
  max_tokens: 1024
```

---

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                    STREAMLIT UI (app/)                       │
│  Upload → Index → Query → Answer                            │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────────┐
│               INGESTION LAYER (ingestion/)                   │
│  PDF/DOCX/TXT → PyMuPDF, python-docx                        │
│  Images       → PIL, auto-resize                            │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────────┐
│               CHUNKING LAYER (chunking/)                     │
│  Text   → 512 tokens, 64 overlap (LangChain)                │
│  Images → 224×224 tiles for CLIP                            │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────────┐
│             EMBEDDING LAYER (embeddings/)                    │
│  Text   → SentenceTransformer (384-dim)                     │
│  Images → CLIP ViT-B/32 (512-dim)                           │
│  Both   → L2-normalized for cosine similarity               │
└────────────┬────────────────────────────────────────────────┘
             │
┌────────────▼────────────────────────────────────────────────┐
│            VECTOR STORE (vectorstore/)                       │
│  ChromaDB with dual collections:                            │
│    • text_chunks   (SentenceTransformer embeddings)         │
│    • image_chunks  (CLIP embeddings)                        │
└────────────┬────────────────────────────────────────────────┘
             │
             │  USER QUERY
             ▼
┌──────────────────────────────────────────────────────────────┐
│             RETRIEVAL LAYER (retriever/)                     │
│  1. Embed query with SentenceTransformer                    │
│  2. Search text_chunks collection                           │
│  3. Search image_chunks collection                          │
│  4. Merge, deduplicate, rank by similarity                  │
└────────────┬─────────────────────────────────────────────────┘
             │
┌────────────▼─────────────────────────────────────────────────┐
│            GENERATION LAYER (generator/)                     │
│  Build prompt: System + Context + Question                  │
│  Call Groq Llama 3.3 70B                                    │
│  Return grounded answer + sources                           │
└──────────────────────────────────────────────────────────────┘
```

### Project Structure

```
Multimodel_RAG_application/
├── app/                          # 📱 Streamlit UI
│   └── streamlit_app.py          # Main application entry point
│
├── ingestion/                    # 📥 Document loaders
│   ├── text_loader.py            # PDF, DOCX, TXT processing
│   ├── image_loader.py           # Image loading with PIL
│   └── data_pipeline.py          # Unified file router
│
├── chunking/                     # ✂️ Content splitting
│   ├── text_chunker.py           # RecursiveCharacterTextSplitter
│   └── image_chunker.py          # Image tiling for CLIP
│
├── embeddings/                   # 🔢 Vector generation
│   ├── text_embedder.py          # SentenceTransformer wrapper
│   ├── image_embedder.py         # CLIP wrapper
│   └── embedder_factory.py       # Batch processing
│
├── vectorstore/                  # 💾 ChromaDB interface
│   ├── chroma_store.py           # Database operations
│   └── schema.py                 # Data models
│
├── retriever/                    # 🔍 Search logic
│   └── retriever.py              # MultimodalRetriever
│
├── generator/                    # 🤖 LLM integration
│   └── response_generator.py     # Groq API wrapper
│
├── utils/                        # 🛠️ Utilities
│   ├── logger.py                 # Centralized logging
│   ├── file_utils.py             # File type detection
│   └── image_utils.py            # Image helpers
│
├── config/                       # ⚙️ Configuration
│   ├── config.yaml               # All tunable parameters
│   └── settings.py               # Config loader
│
├── data/                         # 📂 Storage (gitignored)
│   ├── raw/                      # Uploaded files
│   ├── processed/                # Intermediate chunks
│   └── chroma_db/                # Vector database
│
├── tests/                        # 🧪 Unit tests
│   ├── test_ingestion.py
│   ├── test_chunking.py
│   ├── test_embeddings.py
│   ├── test_retriever.py
│   └── test_generator.py
│
├── .env.example                  # 🔒 API key template
├── requirements.txt              # 📦 Dependencies
└── README.md                     # 📖 This file
```

---

## 🧪 Testing

Run the test suite to verify all modules:

```bash
# Run all tests
pytest tests/ -v

# Run specific module
pytest tests/test_embeddings.py -v

# With coverage report
pytest tests/ --cov=. --cov-report=html
```

All tests should pass ✅

---

## 📊 Performance

### Resource Requirements

- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum, 16GB recommended
- **Disk**: 2GB for models + storage for documents
- **GPU**: Optional (speeds up image embedding 5×)

### Benchmarks (CPU)

- **Text Embedding**: ~100 chunks/second
- **Image Embedding**: ~20 tiles/second
- **Retrieval**: <100ms per query
- **LLM Response**: <1 second (Groq API)

---

## 🛠️ Development

### Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### Coding Standards

This project follows strict standards:

- ✅ Type hints on all functions
- ✅ Google-style docstrings
- ✅ Centralized logging (no `print()`)
- ✅ `pathlib.Path` for file operations
- ✅ Float32 embeddings with L2 normalization
- ✅ Comprehensive error handling

### Running Locally

```bash
# Activate virtual environment first (see above)

# Run the app
streamlit run app/streamlit_app.py

# Run tests
pytest tests/ -v

# Check logs
# All output appears in terminal where streamlit runs
```

---

## 🐛 Troubleshooting

### Models Won't Download

- Check internet connection
- First run takes 5-10 minutes to download models
- Models cached in `~/.cache/huggingface/`

### Out of Memory

- Reduce `top_k` in `config/config.yaml`
- Use smaller batch sizes in embedder modules
- Close other applications

### ChromaDB Errors

- Ensure `data/chroma_db/` directory is writable
- Only run one app instance at a time
- Try clicking "🗑️ Reset index" in sidebar

### Groq API Errors

- Verify `GROQ_API_KEY` in `.env` file
- Check API rate limits at [console.groq.com](https://console.groq.com/)
- Ensure API key has no extra spaces

---

## 🚢 Deployment

### Streamlit Cloud (Free)

1. Push your code to GitHub
2. Visit [share.streamlit.io](https://share.streamlit.io)
3. Connect your repository
4. Add `GROQ_API_KEY` in Secrets
5. Deploy!

### Docker

```bash
# Build image
docker build -t multimodal-rag .

# Run container
docker run -p 8501:8501 -e GROQ_API_KEY=your_key multimodal-rag
```

### Cloud VMs (AWS/GCP/Azure)

```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip
pip install -r requirements.txt

# Run with nohup
nohup streamlit run app/streamlit_app.py --server.port 8501 &
```

---

## 📚 Tech Stack

### Core Libraries

- **[Streamlit](https://streamlit.io)** — Web UI framework
- **[ChromaDB](https://www.trychroma.com/)** — Vector database
- **[Sentence Transformers](https://www.sbert.net/)** — Text embeddings
- **[Transformers](https://huggingface.co/docs/transformers/)** — CLIP image embeddings
- **[PyTorch](https://pytorch.org/)** — Deep learning backend

### Document Processing

- **[PyMuPDF](https://pymupdf.readthedocs.io/)** — PDF parsing
- **[python-docx](https://python-docx.readthedocs.io/)** — Word documents
- **[Pillow](https://pillow.readthedocs.io/)** — Image processing

### Utilities

- **[LangChain](https://python.langchain.com/)** — Text splitting
- **[Groq](https://groq.com/)** — Fast LLM inference
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Environment variables

---

## 🎓 Learning Resources

### Concepts

- **RAG**: [LangChain RAG Guide](https://python.langchain.com/docs/use_cases/question_answering/)
- **CLIP**: [OpenAI CLIP Paper](https://arxiv.org/abs/2103.00020)
- **Vector Databases**: [ChromaDB Documentation](https://docs.trychroma.com/)
- **Embeddings**: [Sentence Transformers Guide](https://www.sbert.net/examples/applications/semantic-search/README.html)

### Tutorials

- [Building RAG Systems](https://python.langchain.com/docs/tutorials/rag/)
- [Semantic Search with CLIP](https://huggingface.co/blog/clip-zero-shot-image-classification)
- [Streamlit Documentation](https://docs.streamlit.io/)

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Write/update tests
5. Ensure all tests pass (`pytest tests/ -v`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Development Guidelines

- Follow existing code style (type hints, docstrings)
- Add tests for new functionality
- Update documentation as needed
- Use centralized logger (`utils.logger`)

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Hammad Asher**

- GitHub: [@hammadAsher100](https://github.com/hammadAsher100)
- Email: hammadasher06@gmail.com

---

## 🙏 Acknowledgments

Built with cutting-edge open-source tools:

- OpenAI for CLIP architecture
- Hugging Face for model hosting
- Groq for blazing-fast LLM inference
- The amazing Python ML/AI community

---

## 📈 Roadmap

Future enhancements:

- [ ] **Hybrid Search**: Combine semantic + keyword (BM25) ranking
- [ ] **Streaming Responses**: Real-time LLM output
- [ ] **Chat History**: Multi-turn conversations
- [ ] **Document Management**: Delete specific documents from UI
- [ ] **Advanced Filters**: Query by date, document type, source
- [ ] **API Endpoint**: REST API for programmatic access
- [ ] **Multi-language Support**: Non-English document processing

---

## ⭐ Star This Repo

If you find this project useful, please consider giving it a star on GitHub! It helps others discover the project.

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/hammadAsher100/Multimodel_RAG_application/issues)
- **Discussions**: [GitHub Discussions](https://github.com/hammadAsher100/Multimodel_RAG_application/discussions)
- **Email**: hammadasher06@gmail.com

---

**Ready to get started? Follow the [Quick Start](#-quick-start) guide above! 🚀**
