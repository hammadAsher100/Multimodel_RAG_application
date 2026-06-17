"""
Streamlit UI for the Multimodal RAG application.

Layout:
  ├── Sidebar: file upload, indexing controls, DB stats
  └── Main:    query input, answer display, retrieved chunks panel
"""

import sys
from pathlib import Path

# Add parent directory to path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

import tempfile
import streamlit as st

from ingestion.data_pipeline import ingest_files
from chunking.text_chunker import chunk_documents
from chunking.image_chunker import chunk_images
from embeddings.embedder_factory import batch_embed_chunks
from vectorstore.chroma_store import ChromaStore
from retriever.retriever import MultimodalRetriever
from generator.response_generator import generate_response
from utils.image_utils import pil_to_base64
from config.settings import TOP_K

st.set_page_config(
    page_title="🧠 Multimodal RAG",
    page_icon="🧠",
    layout="wide",
)

# ------------------------------------------------------------------ #
#  Session state initialization                                        #
# ------------------------------------------------------------------ #
if "store" not in st.session_state:
    st.session_state.store = None
if "retriever" not in st.session_state:
    st.session_state.retriever = None
if "indexed" not in st.session_state:
    st.session_state.indexed = False


@st.cache_resource(show_spinner="Loading ChromaDB...")
def get_store() -> ChromaStore:
    return ChromaStore()


# ------------------------------------------------------------------ #
#  Sidebar                                                            #
# ------------------------------------------------------------------ #
with st.sidebar:
    st.title("📂 Data Ingestion")
    uploaded_files = st.file_uploader(
        "Upload documents or images",
        type=["pdf", "txt", "docx", "png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
    )

    
    include_images = st.toggle("Search image collection", value=True)
    top_k = st.slider("Results per modality (top-k)", min_value=1, max_value=20, value=TOP_K)
    
    if st.button("⚡ Process & Index", disabled=not uploaded_files, use_container_width=True):
        store = get_store()
        with st.status("Indexing your files...", expanded=True) as status:
            # Save uploads to temp dir
            tmp_paths = []
            for uf in uploaded_files:
                tmp = tempfile.NamedTemporaryFile(
                    delete=False, suffix=Path(uf.name).suffix
                )
                tmp.write(uf.read())
                tmp.flush()
                tmp.close()  # Close the file before renaming
                tmp_paths.append((tmp.name, uf.name))
            
            # Rename temp files to preserve original extension context
            renamed = []
            for tmp_path, orig_name in tmp_paths:
                dst = Path(tmp_path).parent / orig_name
                # Remove destination if it exists
                if dst.exists():
                    dst.unlink()
                Path(tmp_path).rename(dst)
                renamed.append(str(dst))
            
            st.write("📥 Ingesting files...")
            text_docs, image_docs = ingest_files(renamed)
            
            st.write("✂️ Chunking...")
            text_chunks = chunk_documents(text_docs)
            image_chunks = chunk_images(image_docs)
            
            st.write("🔢 Generating embeddings...")
            all_chunks = batch_embed_chunks(text_chunks + image_chunks)
            
            text_embedded = [c for c in all_chunks if c["type"] == "text"]
            image_embedded = [c for c in all_chunks if c["type"] == "image"]
            
            st.write("💾 Storing in ChromaDB...")
            store.add_text_chunks(text_embedded)
            store.add_image_chunks(image_embedded)
            
            st.session_state.store = store
            st.session_state.retriever = MultimodalRetriever(store)
            st.session_state.indexed = True
            status.update(label="✅ Indexing complete!", state="complete")
    
    st.divider()
    if st.session_state.indexed and st.session_state.store:
        stats = st.session_state.store.stats()
        st.metric("Text chunks indexed", stats["text_chunks"])
        st.metric("Image chunks indexed", stats["image_chunks"])
        if st.button("🗑️ Reset index", use_container_width=True):
            st.session_state.store.reset_collections()
            st.session_state.indexed = False
            st.rerun()
    else:
        st.info("No index loaded. Upload files and click **Process & Index**.")


# ------------------------------------------------------------------ #
#  Main panel                                                         #
# ------------------------------------------------------------------ #
st.title("🧠 Multimodal RAG — Ask Your Documents")
st.caption("Upload PDFs, Word docs, text files, or images. Then ask questions about them.")

query = st.text_input(
    "Your question",
    placeholder="e.g. What are the key findings in the report?",
    disabled=not st.session_state.indexed,
)

if st.button("🔍 Search & Answer", disabled=not query or not st.session_state.indexed):
    retriever: MultimodalRetriever = st.session_state.retriever
    
    with st.spinner("Retrieving relevant context..."):
        results = retriever.retrieve(query, top_k=top_k, include_images=include_images)
    
    with st.spinner("Generating answer..."):
        output = generate_response(query, results)
    
    # Answer
    st.subheader("💬 Answer")
    st.info(output["answer"])
    
    # Sources
    if output["sources"]:
        st.caption(f"**Sources used:** {', '.join(output['sources'])}")
    
    st.divider()
    
    # Retrieved chunks
    with st.expander(f"📎 Retrieved Context ({len(results)} chunks)", expanded=False):
        for i, chunk in enumerate(results, 1):
            cols = st.columns([1, 10])
            with cols[0]:
                st.markdown(f"**#{i}**")
                score_pct = f"{chunk.similarity_score:.0%}"
                st.markdown(f"`{score_pct}`")
            with cols[1]:
                if chunk.chunk_type == "text":
                    st.markdown(
                        f"**📄 {chunk.source}** | Page {chunk.page}\n\n{chunk.text}"
                    )
                elif chunk.chunk_type == "image":
                    st.markdown(f"**🖼️ {chunk.source}** | {chunk.caption}")
            st.divider()
