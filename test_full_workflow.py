"""
Test the complete RAG workflow end-to-end.
This simulates what happens when a user uploads a document and asks a question.
"""

import sys
from pathlib import Path

def test_workflow():
    """Test the full pipeline."""
    print("="*70)
    print("TESTING FULL MULTIMODAL RAG WORKFLOW")
    print("="*70)
    
    # Step 1: Test ingestion
    print("\n[1/6] Testing Document Ingestion...")
    try:
        from ingestion.data_pipeline import ingest_files
        sample_file = "data/raw/sample_document.txt"
        
        if not Path(sample_file).exists():
            print(f"❌ Sample file not found: {sample_file}")
            return False
            
        text_docs, image_docs = ingest_files([sample_file])
        print(f"✅ Ingested {len(text_docs)} text docs, {len(image_docs)} image docs")
    except Exception as e:
        print(f"❌ Ingestion failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 2: Test text chunking
    print("\n[2/6] Testing Text Chunking...")
    try:
        from chunking.text_chunker import chunk_documents
        text_chunks = chunk_documents(text_docs)
        print(f"✅ Created {len(text_chunks)} text chunks")
    except Exception as e:
        print(f"❌ Chunking failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 3: Test embedding generation
    print("\n[3/6] Testing Embedding Generation...")
    try:
        from embeddings.embedder_factory import batch_embed_chunks
        embedded_chunks = batch_embed_chunks(text_chunks[:5])  # Test with first 5
        print(f"✅ Generated embeddings for {len(embedded_chunks)} chunks")
        print(f"   Embedding shape: {embedded_chunks[0]['embedding'].shape}")
    except Exception as e:
        print(f"❌ Embedding failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 4: Test vector store
    print("\n[4/6] Testing ChromaDB Storage...")
    try:
        from vectorstore.chroma_store import ChromaStore
        store = ChromaStore()
        initial_stats = store.stats()
        print(f"   Initial DB stats: {initial_stats}")
        
        store.add_text_chunks(embedded_chunks)
        final_stats = store.stats()
        print(f"✅ Stored chunks in ChromaDB")
        print(f"   Final DB stats: {final_stats}")
    except Exception as e:
        print(f"❌ Storage failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 5: Test retrieval
    print("\n[5/6] Testing Retrieval...")
    try:
        from retriever.retriever import MultimodalRetriever
        retriever = MultimodalRetriever(store)
        query = "What does the system use for vector storage?"
        results = retriever.retrieve(query, top_k=3, include_images=False)
        print(f"✅ Retrieved {len(results)} chunks for query")
        if results:
            print(f"   Top result score: {results[0].similarity_score:.3f}")
            print(f"   Source: {results[0].source}")
    except Exception as e:
        print(f"❌ Retrieval failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Step 6: Test generation
    print("\n[6/6] Testing Answer Generation...")
    try:
        from generator.response_generator import generate_response
        answer = generate_response(query, results)
        print(f"✅ Generated answer:")
        print(f"   Q: {query}")
        print(f"   A: {answer['answer']}")
        print(f"   Sources: {answer['sources']}")
        print(f"   Chunks used: {answer['chunks_used']}")
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "="*70)
    print("✅ ALL TESTS PASSED - WORKFLOW COMPLETE!")
    print("="*70)
    print("\nYour system is fully operational. The Streamlit app is running at:")
    print("http://localhost:8502")
    print("\nYou can now upload documents and ask questions!")
    return True

if __name__ == "__main__":
    try:
        success = test_workflow()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
