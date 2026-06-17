"""
Generate a grounded answer using the LLM with retrieved context injected into the prompt.
Supports OpenAI (GPT-4o) and a HuggingFace text-generation fallback.
"""

from vectorstore.schema import ChunkMetadata
from config.settings import (
    LLM_PROVIDER, LLM_MODEL, LLM_TEMPERATURE,
    LLM_MAX_TOKENS, LLM_SYSTEM_PROMPT, OPENAI_API_KEY, GROQ_API_KEY
)
from utils.logger import get_logger

logger = get_logger(__name__)


def _build_prompt(query: str, chunks: list[ChunkMetadata]) -> str:
    """Assemble the context string from retrieved chunks."""
    text_contexts = [
        f"[Source: {c.source}, Page {c.page}]\n{c.text}"
        for c in chunks if c.chunk_type == "text" and c.text
    ]
    image_contexts = [
        f"[Image: {c.source} | {c.caption}]"
        for c in chunks if c.chunk_type == "image" and c.caption
    ]
    
    context_block = "\n\n---\n\n".join(text_contexts + image_contexts)
    
    return (
        f"{LLM_SYSTEM_PROMPT}\n\n"
        f"CONTEXT:\n{context_block}\n\n"
        f"QUESTION: {query}\n\n"
        f"ANSWER:"
    )


def generate_response(query: str, chunks: list[ChunkMetadata]) -> dict:
    """
    Call the LLM with the query and context.
    
    Returns:
        {
            "answer": str,
            "sources": list[str],
            "chunks_used": int
        }
    """
    prompt = _build_prompt(query, chunks)
    sources = list({c.source for c in chunks})
    
    if LLM_PROVIDER == "openai":
        return _openai_generate(prompt, sources, len(chunks))
    elif LLM_PROVIDER == "groq":
        return _groq_generate(prompt, sources, len(chunks))
    elif LLM_PROVIDER == "huggingface":
        return _hf_generate(prompt, sources, len(chunks))
    else:
        raise ValueError(f"Unknown LLM provider: {LLM_PROVIDER}")


def _openai_generate(prompt: str, sources: list[str], chunk_count: int) -> dict:
    """Call OpenAI ChatCompletion."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": LLM_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )
        answer = response.choices[0].message.content.strip()
        logger.info(f"OpenAI response generated ({len(answer)} chars)")
        return {"answer": answer, "sources": sources, "chunks_used": chunk_count}
    except Exception as e:
        logger.error(f"OpenAI generation failed: {e}")
        return {"answer": f"[Error generating response: {e}]", "sources": sources, "chunks_used": 0}


def _groq_generate(prompt: str, sources: list[str], chunk_count: int) -> dict:
    """Call Groq ChatCompletion (OpenAI-compatible API)."""
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1"
        )
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": LLM_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )
        answer = response.choices[0].message.content.strip()
        logger.info(f"Groq response generated ({len(answer)} chars)")
        return {"answer": answer, "sources": sources, "chunks_used": chunk_count}
    except Exception as e:
        logger.error(f"Groq generation failed: {e}")
        return {"answer": f"[Error generating response: {e}]", "sources": sources, "chunks_used": 0}


def _hf_generate(prompt: str, sources: list[str], chunk_count: int) -> dict:
    """Use a local HuggingFace text-generation pipeline."""
    try:
        from transformers import pipeline
        pipe = pipeline("text-generation", model=LLM_MODEL, max_new_tokens=LLM_MAX_TOKENS)
        result = pipe(prompt)[0]["generated_text"]
        answer = result[len(prompt):].strip()
        return {"answer": answer, "sources": sources, "chunks_used": chunk_count}
    except Exception as e:
        logger.error(f"HuggingFace generation failed: {e}")
        return {"answer": f"[Error generating response: {e}]", "sources": sources, "chunks_used": 0}
