# Multimodal RAG with ChromaDB & Streamlit

A modular Retrieval-Augmented Generation system for text documents and images.

## Architecture

```
User Upload → Ingestion → Chunking → Embedding → ChromaDB
                                                      ↑
User Query ─────────────── Embed Query ───── Retrieval
                                                      ↓
                                           LLM Generation → Answer
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Add your OPENAI_API_KEY
```

## Run

```bash
streamlit run app/streamlit_app.py
```

## Supported Input Formats

| Format | Extension |
|---|---|
| PDF | .pdf |
| Word Document | .docx |
| Plain Text | .txt |
| Images | .png .jpg .jpeg .webp |

## Configuration

All parameters are in `config/config.yaml`. No code changes needed to tune chunk size, model choice, top-k, or LLM provider.

## Switching LLM Provider

In `config/config.yaml`, change:

```yaml
llm:
  provider: "huggingface"
  model_name: "mistralai/Mistral-7B-Instruct-v0.2"
```
