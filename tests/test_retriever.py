"""
Tests for retrieval module.
"""

import pytest
import numpy as np
from vectorstore.chroma_store import ChromaStore
from retriever.retriever import MultimodalRetriever


def test_retriever_initialization():
    """Test that retriever can be initialized with ChromaStore."""
    store = ChromaStore()
    retriever = MultimodalRetriever(store)
    assert retriever._store is store


def test_retrieve_empty_db():
    """Test retrieval from empty database returns empty results."""
    store = ChromaStore()
    store.reset_collections()
    retriever = MultimodalRetriever(store)
    
    results = retriever.retrieve("test query", top_k=5)
    assert len(results) == 0
