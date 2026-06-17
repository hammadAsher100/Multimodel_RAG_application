# Groq Configuration Guide

## ✅ Your System is Configured for Groq!

Your Multimodal RAG application is now set up to use **Groq** for lightning-fast LLM inference.

---

## 🚀 What is Groq?

Groq provides extremely fast LLM inference with models like:
- **Llama 3.3 70B** (default in your config)
- **Mixtral 8x7B**
- **Gemma 2 9B**

**Benefits:**
- ⚡ Ultra-fast inference (up to 10x faster than standard APIs)
- 🆓 Free tier available
- 🔄 OpenAI-compatible API
- 💰 Cost-effective for production

---

## 📋 Current Configuration

Your system is configured with:

**LLM Provider:** Groq  
**Model:** llama-3.3-70b-versatile  
**API Key:** ✅ Configured in `.env`

Location: `config/config.yaml`
```yaml
llm:
  provider: "groq"
  model_name: "llama-3.3-70b-versatile"
  temperature: 0.2
  max_tokens: 1024
```

---

## 🎯 Available Groq Models

You can switch models by editing `config/config.yaml`:

### Recommended Models

**1. Llama 3.3 70B (Current)**
```yaml
model_name: "llama-3.3-70b-versatile"
```
- Best for: Complex reasoning, detailed answers
- Speed: Very fast
- Context: 32K tokens

**2. Llama 3.1 8B**
```yaml
model_name: "llama-3.1-8b-instant"
```
- Best for: Simple queries, maximum speed
- Speed: Extremely fast
- Context: 128K tokens

**3. Mixtral 8x7B**
```yaml
model_name: "mixtral-8x7b-32768"
```
- Best for: Balanced performance
- Speed: Fast
- Context: 32K tokens

**4. Gemma 2 9B**
```yaml
model_name: "gemma2-9b-it"
```
- Best for: Efficiency
- Speed: Very fast
- Context: 8K tokens

---

## 🔄 Switching Between Providers

### Use Groq (Current)
```yaml
# config/config.yaml
llm:
  provider: "groq"
  model_name: "llama-3.3-70b-versatile"
```

### Use OpenAI
```yaml
# config/config.yaml
llm:
  provider: "openai"
  model_name: "gpt-4o"
```
Then add `OPENAI_API_KEY` to `.env`

### Use HuggingFace (Local)
```yaml
# config/config.yaml
llm:
  provider: "huggingface"
  model_name: "mistralai/Mistral-7B-Instruct-v0.2"
```

---

## 🧪 Testing Your Setup

### Quick Test
```python
# test_groq.py
from generator.response_generator import generate_response
from vectorstore.schema import ChunkMetadata

# Create test chunk
chunk = ChunkMetadata(
    chunk_id="test",
    source="test.txt",
    chunk_type="text",
    text="The Multimodal RAG system uses ChromaDB for vector storage.",
    similarity_score=0.95
)

# Test generation
result = generate_response(
    "What database does the system use?",
    [chunk]
)

print("Answer:", result["answer"])
print("Sources:", result["sources"])
```

Run:
```bash
python test_groq.py
```

Expected output:
```
Answer: The system uses ChromaDB for vector storage.
Sources: ['test.txt']
```

---

## 📊 Performance Comparison

| Provider | Model | Speed | Cost | Quality |
|----------|-------|-------|------|---------|
| **Groq** | Llama 3.3 70B | ⚡⚡⚡ | 💰 | ⭐⭐⭐⭐ |
| OpenAI | GPT-4o | ⚡⚡ | 💰💰💰 | ⭐⭐⭐⭐⭐ |
| HuggingFace | Mistral 7B | ⚡ | Free | ⭐⭐⭐ |

---

## ⚙️ Advanced Configuration

### Adjust Temperature (Creativity)
```yaml
temperature: 0.0   # Deterministic, factual
temperature: 0.2   # Default, balanced
temperature: 0.7   # More creative
temperature: 1.0   # Very creative
```

### Adjust Max Tokens (Response Length)
```yaml
max_tokens: 512    # Short answers
max_tokens: 1024   # Default, medium answers
max_tokens: 2048   # Long, detailed answers
```

### Custom System Prompt
```yaml
system_prompt: >
  You are a technical documentation expert. 
  Provide detailed, accurate answers with code examples when relevant.
  Always cite your sources.
```

---

## 🐛 Troubleshooting

### Error: "Invalid API Key"
**Solution:** Check that your Groq API key is correct in `.env`:
```bash
GROQ_API_KEY=gsk_...
```

### Error: "Model not found"
**Solution:** Verify model name in `config/config.yaml`. Check available models at: https://console.groq.com/docs/models

### Error: "Rate limit exceeded"
**Solution:** 
- Free tier has rate limits
- Upgrade to paid tier at https://console.groq.com/
- Or switch to smaller model (llama-3.1-8b-instant)

### Slow Response Times
**Solution:**
- Groq is typically very fast (<1s)
- Check network connection
- Try a different model
- Verify API status at https://status.groq.com/

---

## 📚 Additional Resources

- **Groq Console:** https://console.groq.com/
- **API Documentation:** https://console.groq.com/docs
- **Model Specs:** https://console.groq.com/docs/models
- **Rate Limits:** https://console.groq.com/docs/rate-limits
- **Support:** https://console.groq.com/support

---

## 🎉 You're All Set!

Your application is configured with Groq and ready to run:

```bash
streamlit run app/streamlit_app.py
```

**Features:**
- ⚡ Lightning-fast responses (thanks to Groq)
- 📄 PDF/DOCX/TXT/Image support
- 🔍 Semantic search with ChromaDB
- 🤖 Intelligent question answering
- 📊 Source citations

**Happy building!** 🚀
