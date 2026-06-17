"""
Setup Verification Script
Run this after installation to verify everything is configured correctly.

Usage: python verify_setup.py
"""

import sys
from pathlib import Path
from typing import Tuple

def check_python_version() -> Tuple[bool, str]:
    """Verify Python version is 3.10+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        return True, f"✅ Python {version.major}.{version.minor}.{version.micro}"
    return False, f"❌ Python {version.major}.{version.minor} (need 3.10+)"

def check_directories() -> Tuple[bool, str]:
    """Verify required directories exist"""
    required_dirs = [
        "app", "ingestion", "chunking", "embeddings", "vectorstore",
        "retriever", "generator", "utils", "config", "tests",
        "data", "data/raw", "data/processed", "data/chroma_db"
    ]
    missing = [d for d in required_dirs if not Path(d).exists()]
    if not missing:
        return True, f"✅ All {len(required_dirs)} directories present"
    return False, f"❌ Missing directories: {', '.join(missing)}"

def check_core_modules() -> Tuple[bool, str]:
    """Verify core Python modules can be imported"""
    modules = [
        ("config.settings", "Configuration"),
        ("utils.logger", "Logging"),
        ("ingestion.data_pipeline", "Ingestion"),
        ("embeddings.text_embedder", "Text Embeddings"),
        ("embeddings.image_embedder", "Image Embeddings"),
        ("vectorstore.chroma_store", "Vector Store"),
        ("retriever.retriever", "Retriever"),
        ("generator.response_generator", "Generator"),
    ]
    
    failed = []
    for module_name, desc in modules:
        try:
            __import__(module_name)
        except Exception as e:
            failed.append(f"{desc} ({module_name}): {str(e)[:50]}")
    
    if not failed:
        return True, f"✅ All {len(modules)} core modules import successfully"
    return False, f"❌ Import failures:\n  " + "\n  ".join(failed)

def check_dependencies() -> Tuple[bool, str]:
    """Verify key dependencies are installed"""
    deps = [
        ("streamlit", "Streamlit"),
        ("chromadb", "ChromaDB"),
        ("sentence_transformers", "Sentence Transformers"),
        ("transformers", "HuggingFace Transformers"),
        ("torch", "PyTorch"),
        ("PIL", "Pillow"),
        ("fitz", "PyMuPDF"),
        ("docx", "python-docx"),
        ("openai", "OpenAI"),
        ("numpy", "NumPy"),
        ("yaml", "PyYAML"),
    ]
    
    missing = []
    for module_name, desc in deps:
        try:
            __import__(module_name)
        except ImportError:
            missing.append(f"{desc} ({module_name})")
    
    if not missing:
        return True, f"✅ All {len(deps)} dependencies installed"
    return False, f"❌ Missing dependencies:\n  " + "\n  ".join(missing)

def check_config_files() -> Tuple[bool, str]:
    """Verify configuration files exist"""
    required = ["config/config.yaml", "requirements.txt", "README.md"]
    missing = [f for f in required if not Path(f).exists()]
    if not missing:
        return True, f"✅ All configuration files present"
    return False, f"❌ Missing files: {', '.join(missing)}"

def check_env_file() -> Tuple[bool, str]:
    """Check .env file status"""
    env_path = Path(".env")
    example_path = Path(".env.example")
    
    if not example_path.exists():
        return False, "❌ .env.example template missing"
    
    if not env_path.exists():
        return False, "⚠️  .env file not found (copy from .env.example)"
    
    content = env_path.read_text()
    if "gsk_" in content or "sk-" in content or "hf_" in content:
        return True, "✅ .env file configured with API key"
    
    return False, "⚠️  .env exists but no API keys detected"

def check_syntax() -> Tuple[bool, str]:
    """Basic Python syntax check on core files"""
    import ast
    
    core_files = [
        "config/settings.py",
        "embeddings/text_embedder.py",
        "vectorstore/chroma_store.py",
        "app/streamlit_app.py"
    ]
    
    errors = []
    for filepath in core_files:
        try:
            with open(filepath, encoding='utf-8') as f:
                ast.parse(f.read())
        except SyntaxError as e:
            errors.append(f"{filepath}: {e}")
    
    if not errors:
        return True, f"✅ All {len(core_files)} core files have valid syntax"
    return False, f"❌ Syntax errors:\n  " + "\n  ".join(errors)

def main():
    """Run all verification checks"""
    print("=" * 70)
    print("MULTIMODAL RAG APPLICATION — SETUP VERIFICATION")
    print("=" * 70)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Directory Structure", check_directories),
        ("Configuration Files", check_config_files),
        ("Python Syntax", check_syntax),
        ("Dependencies", check_dependencies),
        ("Core Modules", check_core_modules),
        ("Environment File", check_env_file),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"Checking {name}...", end=" ")
        success, message = check_func()
        results.append(success)
        print(message)
    
    print()
    print("=" * 70)
    
    if all(results):
        print("✅ ALL CHECKS PASSED!")
        print()
        print("You're ready to run the application:")
        print("  streamlit run app/streamlit_app.py")
        print()
        print("If this is your first time, see QUICKSTART.md for next steps.")
        return 0
    else:
        print("❌ SOME CHECKS FAILED")
        print()
        print("Please address the issues above, then run this script again.")
        print("See QUICKSTART.md for installation instructions.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
