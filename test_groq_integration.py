"""
Quick test to verify Groq integration is working.
Run this to test the LLM connection before starting the full app.
"""

import sys
from generator.response_generator import generate_response
from vectorstore.schema import ChunkMetadata

def test_groq_connection():
    """Test that Groq API is working correctly."""
    print("Testing Groq API connection...\n")
    
    # Create a simple test chunk
    test_chunk = ChunkMetadata(
        chunk_id="test-001",
        source="test_document.txt",
        chunk_type="text",
        text="The Multimodal RAG system uses ChromaDB for vector storage and Groq for fast LLM inference.",
        similarity_score=0.95
    )
    
    # Test question
    question = "What does the system use for vector storage?"
    
    print(f"Question: {question}\n")
    print("Calling Groq API...")
    
    try:
        # Generate response
        result = generate_response(question, [test_chunk])
        
        # Display results
        print("\n" + "="*60)
        print("✅ SUCCESS - Groq API is working!")
        print("="*60)
        print(f"\nAnswer: {result['answer']}")
        print(f"\nSources: {result['sources']}")
        print(f"Chunks used: {result['chunks_used']}")
        print("\n" + "="*60)
        print("\n✅ Your system is ready to run!")
        print("Start the app with: streamlit run app/streamlit_app.py\n")
        return True
        
    except Exception as e:
        print("\n" + "="*60)
        print("❌ ERROR - Groq API test failed")
        print("="*60)
        print(f"\nError: {e}")
        print("\nTroubleshooting:")
        print("1. Check your Groq API key in .env file")
        print("2. Verify config/config.yaml has provider: 'groq'")
        print("3. Check internet connection")
        print("4. See GROQ_SETUP.md for more help\n")
        return False

if __name__ == "__main__":
    success = test_groq_connection()
    sys.exit(0 if success else 1)
