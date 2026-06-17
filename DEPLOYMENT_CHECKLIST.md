# Deployment Checklist

## Pre-Deployment Verification

### ✅ Environment Setup
- [ ] Python 3.10+ installed
- [ ] Virtual environment created: `python -m venv .venv`
- [ ] Virtual environment activated
- [ ] All dependencies installed: `pip install -r requirements.txt`
- [ ] `.env` file created from `.env.example`
- [ ] `OPENAI_API_KEY` added to `.env`

### ✅ Configuration
- [ ] Review `config/config.yaml` for appropriate settings
- [ ] Verify chunk sizes match your document types
- [ ] Confirm embedding models are appropriate for your use case
- [ ] Check `top_k` setting for retrieval count
- [ ] Validate LLM provider and model name

### ✅ Directory Structure
- [ ] `data/raw/` exists
- [ ] `data/processed/` exists
- [ ] `data/chroma_db/` exists and is writable
- [ ] All module `__init__.py` files present

### ✅ Testing
- [ ] Run unit tests: `pytest tests/ -v`
- [ ] All tests pass or expected failures documented
- [ ] Test with sample PDF document
- [ ] Test with sample image
- [ ] Test with mixed document types
- [ ] Verify ChromaDB persistence across restarts

### ✅ Security
- [ ] `.env` is in `.gitignore`
- [ ] No API keys committed to repository
- [ ] `data/` directory is in `.gitignore`
- [ ] File upload size limits configured in Streamlit

---

## Local Deployment

### Step 1: Initial Setup
```bash
# Clone or navigate to project
cd rag_multimodal

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/Mac)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configuration
```bash
# Copy environment template
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env and add:
# OPENAI_API_KEY=sk-your-actual-key-here
```

### Step 3: First Run
```bash
# Start Streamlit
streamlit run app/streamlit_app.py

# Browser should auto-open to http://localhost:8501
```

### Step 4: Verify Installation
- [ ] Upload a test PDF
- [ ] Click "Process & Index"
- [ ] Confirm indexing completes without errors
- [ ] Ask a test question
- [ ] Verify answer and sources display correctly

---

## Production Deployment

### Option 1: Streamlit Cloud (Easiest)

**Requirements:**
- GitHub repository (public or private)
- Streamlit Cloud account (free)

**Steps:**
1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click "New app"
4. Select your repository and branch
5. Set main file: `app/streamlit_app.py`
6. Add secrets in Streamlit Cloud dashboard:
   ```toml
   OPENAI_API_KEY = "sk-..."
   ```
7. Click "Deploy"

**Limitations:**
- 1GB RAM limit
- CPU only (no GPU)
- Public URL (unless private repo with paid plan)

---

### Option 2: Docker Container

**Create Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create data directories
RUN mkdir -p data/raw data/processed data/chroma_db

# Expose Streamlit port
EXPOSE 8501

# Run Streamlit
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Create docker-compose.yml:**
```yaml
version: '3.8'

services:
  rag-app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

**Deploy:**
```bash
# Build image
docker build -t multimodal-rag .

# Run container
docker-compose up -d

# View logs
docker-compose logs -f
```

---

### Option 3: Cloud VM (AWS EC2, GCP, Azure)

**Requirements:**
- VM with 4GB+ RAM
- Python 3.10+
- Open port 8501

**Steps:**
1. SSH into VM
2. Clone repository
3. Install dependencies
4. Configure environment variables
5. Run with systemd service (persistent)

**Create systemd service:**
```ini
# /etc/systemd/system/rag-app.service
[Unit]
Description=Multimodal RAG Application
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/rag_multimodal
Environment="PATH=/home/ubuntu/rag_multimodal/.venv/bin"
ExecStart=/home/ubuntu/rag_multimodal/.venv/bin/streamlit run app/streamlit_app.py --server.port=8501
Restart=always

[Install]
WantedBy=multi-user.target
```

**Enable service:**
```bash
sudo systemctl enable rag-app.service
sudo systemctl start rag-app.service
sudo systemctl status rag-app.service
```

---

## Performance Optimization

### For Large Document Collections

**1. Increase Batch Size (if sufficient RAM)**
```python
# embeddings/embedder_factory.py
BATCH_SIZE = 64  # Default is 32
```

**2. Use GPU for Embeddings**
```python
# embeddings/image_embedder.py
# Ensure CUDA is available
device = "cuda" if torch.cuda.is_available() else "cpu"
_model = CLIPModel.from_pretrained(IMAGE_MODEL).to(device)
```

**3. Enable ChromaDB HNSW Tuning**
```yaml
# config/config.yaml
chromadb:
  hnsw_m: 16              # Higher = better recall, more memory
  hnsw_ef_construction: 200  # Higher = better quality, slower indexing
```

### For High Query Volume

**1. Cache Embeddings**
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def embed_query(query: str) -> np.ndarray:
    return embed_texts([query])[0]
```

**2. Use Async/Await for LLM Calls**
```python
import asyncio
from openai import AsyncOpenAI

async def generate_async(prompt: str):
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    response = await client.chat.completions.create(...)
    return response.choices[0].message.content
```

---

## Monitoring & Maintenance

### Logging
```python
# Enable file logging
import logging
logging.basicConfig(
    filename='data/app.log',
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s — %(message)s'
)
```

### Health Checks
Create `health_check.py`:
```python
from vectorstore.chroma_store import ChromaStore

def health_check():
    try:
        store = ChromaStore()
        stats = store.stats()
        assert stats['text_chunks'] >= 0
        assert stats['image_chunks'] >= 0
        print("✅ System healthy")
        return True
    except Exception as e:
        print(f"❌ System unhealthy: {e}")
        return False

if __name__ == "__main__":
    health_check()
```

### Backup Strategy
```bash
# Backup ChromaDB
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz data/chroma_db/

# Restore ChromaDB
tar -xzf chroma_backup_20260617.tar.gz
```

---

## Troubleshooting Production Issues

### Issue: High Memory Usage
**Symptoms:** App crashes, OOM errors
**Solutions:**
- Reduce `BATCH_SIZE` in `embedder_factory.py`
- Lower `top_k` in retrieval
- Implement pagination for large uploads
- Add file size limits

### Issue: Slow Query Performance
**Symptoms:** >10s response time
**Solutions:**
- Check ChromaDB index size
- Reduce `top_k` value
- Use smaller embedding models
- Enable HNSW indexing
- Cache frequent queries

### Issue: ChromaDB Corruption
**Symptoms:** sqlite errors, missing data
**Solutions:**
```python
# Reset and rebuild
store = ChromaStore()
store.reset_collections()
# Re-index all documents
```

### Issue: API Rate Limits (OpenAI)
**Symptoms:** 429 errors
**Solutions:**
- Implement exponential backoff
- Switch to HuggingFace local models
- Use OpenAI tier with higher limits
- Add request queuing

---

## Security Hardening

### Production Checklist
- [ ] Use HTTPS (not HTTP)
- [ ] Add authentication (Streamlit doesn't include this by default)
- [ ] Rate limit file uploads
- [ ] Validate file types and sizes
- [ ] Sanitize user queries
- [ ] Use secrets management (AWS Secrets Manager, Azure Key Vault)
- [ ] Enable CORS restrictions
- [ ] Regular dependency updates: `pip list --outdated`

### Example: Add Basic Auth
```python
# app/streamlit_app.py (add at top)
import streamlit as st

def check_password():
    """Returns True if user entered correct password."""
    def password_entered():
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 Password incorrect")
        return False
    else:
        return True

if not check_password():
    st.stop()
```

---

## Post-Deployment Verification

- [ ] Access app via public URL
- [ ] Upload test document
- [ ] Verify indexing works
- [ ] Test query retrieval
- [ ] Check response quality
- [ ] Monitor logs for errors
- [ ] Test across different browsers
- [ ] Verify mobile responsiveness
- [ ] Load test with multiple concurrent users

---

## Maintenance Schedule

### Daily
- Monitor error logs
- Check disk usage
- Verify app uptime

### Weekly
- Review query performance
- Check ChromaDB size growth
- Update documentation

### Monthly
- Dependency security updates: `pip install -U <package>`
- Backup ChromaDB
- Review and rotate API keys

### Quarterly
- Model evaluation and updates
- Performance benchmarking
- User feedback review

---

## Rollback Plan

If deployment fails:

```bash
# Stop service
sudo systemctl stop rag-app.service  # Linux
docker-compose down  # Docker

# Restore previous version
git checkout <previous-tag>
pip install -r requirements.txt

# Restore ChromaDB backup
rm -rf data/chroma_db
tar -xzf chroma_backup_<date>.tar.gz

# Restart service
sudo systemctl start rag-app.service
```

---

## Support & Resources

- **Documentation**: See README.md, QUICKSTART.md, DEVELOPMENT.md
- **Tests**: Run `pytest tests/ -v`
- **Logs**: Check `data/app.log` or Streamlit terminal output
- **Health Check**: Run `python health_check.py`

**🎉 Ready to deploy!**
