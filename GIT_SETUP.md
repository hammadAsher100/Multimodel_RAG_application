# Git Setup Guide

## ✅ Git Configuration Complete

Your `.gitignore` file has been created with comprehensive rules for this project.

---

## 📋 What's Ignored (Won't be Committed)

### Sensitive Files
- ✅ `.env` - Your API keys (NEVER commit this!)
- ✅ `.env.local`, `.env.*.local`

### Virtual Environment
- ✅ `.venv/` - Python virtual environment
- ✅ `venv/`, `ENV/`, `env/`

### Python Cache Files
- ✅ `__pycache__/` - Compiled Python files
- ✅ `*.pyc`, `*.pyo` - Python bytecode
- ✅ `*.egg-info/`, `dist/`, `build/`

### Data Files
- ✅ `data/raw/*` - Your uploaded documents
- ✅ `data/processed/*` - Intermediate files
- ✅ `data/chroma_db/*` - Vector database
- ⚠️ **Exception**: `sample_document.txt` is tracked as demo

### Model Cache
- ✅ `.cache/` - HuggingFace model cache
- ✅ `*.pkl`, `*.h5` - Model files

### IDE Files
- ✅ `.vscode/`, `.idea/` - Editor settings
- ✅ `*.swp`, `*.swo` - Vim swap files

### Logs
- ✅ `*.log` - Log files
- ✅ `logs/` - Log directory

### OS Files
- ✅ `.DS_Store` (Mac), `Thumbs.db` (Windows)

---

## 📦 What's Tracked (Will be Committed)

### Source Code
- ✅ All `.py` files in `app/`, `ingestion/`, `chunking/`, etc.
- ✅ All `__init__.py` files

### Configuration
- ✅ `config/config.yaml` - Application settings
- ✅ `requirements.txt` - Python dependencies
- ✅ `.env.example` - Template for environment variables

### Documentation
- ✅ All `.md` files (README, guides, etc.)
- ✅ `QUICKSTART.md`, `PROJECT_SUMMARY.md`, etc.

### Tests
- ✅ All test files in `tests/`
- ✅ `test_*.py` files

### Scripts
- ✅ `verify_setup.py`
- ✅ `activate_venv.bat`

### Directory Structure
- ✅ `.gitkeep` files in `data/` subdirectories
- ✅ Preserves folder structure without data

---

## 🚀 Git Workflow

### First Time Setup

```bash
# Already initialized!
git init  # (done)

# Add all tracked files
git add .

# Create first commit
git commit -m "Initial commit: Multimodal RAG application"
```

### Adding Remote Repository (GitHub)

```bash
# Add remote
git remote add origin https://github.com/yourusername/multimodal-rag.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Regular Workflow

```bash
# Check status
git status

# Add changes
git add .

# Commit
git commit -m "Your commit message"

# Push
git push
```

---

## 🔒 Security Checklist

Before committing, ensure:

- [ ] `.env` file is NOT staged (contains API keys)
- [ ] No API keys in any code files
- [ ] No personal data in `data/` directories
- [ ] `.gitignore` is properly configured

### Check Before Pushing

```bash
# See what will be committed
git status

# Check if .env is ignored
git check-ignore .env
# Should output: .env

# View staged changes
git diff --cached
```

---

## 📂 Repository Structure

```
multimodal-rag/
├── app/                     ✅ Tracked
├── ingestion/              ✅ Tracked
├── chunking/               ✅ Tracked
├── embeddings/             ✅ Tracked
├── vectorstore/            ✅ Tracked
├── retriever/              ✅ Tracked
├── generator/              ✅ Tracked
├── utils/                  ✅ Tracked
├── config/                 ✅ Tracked
├── tests/                  ✅ Tracked
├── data/
│   ├── raw/.gitkeep        ✅ Tracked (preserves folder)
│   ├── processed/.gitkeep  ✅ Tracked (preserves folder)
│   └── chroma_db/.gitkeep  ✅ Tracked (preserves folder)
├── .venv/                  ❌ Ignored
├── .env                    ❌ Ignored (IMPORTANT!)
├── .env.example            ✅ Tracked (safe template)
├── .gitignore              ✅ Tracked
├── requirements.txt        ✅ Tracked
├── README.md               ✅ Tracked
└── [All documentation]     ✅ Tracked
```

---

## 📝 Commit Message Guidelines

### Format
```
<type>: <short description>

<optional detailed description>
```

### Types
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style (formatting)
- `refactor:` Code restructuring
- `test:` Adding tests
- `chore:` Maintenance tasks

### Examples
```bash
git commit -m "feat: add Groq LLM support"
git commit -m "fix: resolve file upload temp file issue"
git commit -m "docs: add comprehensive setup guides"
git commit -m "chore: update dependencies"
```

---

## 🔄 .gitignore Updates

If you need to add more patterns:

```bash
# Edit .gitignore
notepad .gitignore

# Check if pattern works
git check-ignore -v path/to/file

# Apply to already tracked files (if needed)
git rm --cached <file>
git commit -m "chore: update gitignore"
```

---

## 🌿 Branching Strategy

### Feature Development
```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "feat: implement new feature"

# Push feature branch
git push -u origin feature/new-feature

# Merge to main (after review)
git checkout main
git merge feature/new-feature
```

### Recommended Branches
- `main` - Production-ready code
- `develop` - Development branch
- `feature/*` - New features
- `fix/*` - Bug fixes
- `docs/*` - Documentation updates

---

## 🚫 Common Mistakes to Avoid

### ❌ DON'T Do This
```bash
# DON'T commit .env
git add .env  # NEVER!

# DON'T commit venv
git add .venv/  # Already ignored

# DON'T commit data files
git add data/raw/private_data.pdf  # Ignored

# DON'T commit cache
git add __pycache__/  # Ignored
```

### ✅ DO This
```bash
# DO use .env.example
git add .env.example  # Safe template

# DO commit source code
git add app/ ingestion/ embeddings/

# DO commit documentation
git add README.md QUICKSTART.md

# DO commit requirements
git add requirements.txt
```

---

## 📊 Check Repository Size

```bash
# See repository size
git count-objects -vH

# See largest files
git rev-list --objects --all | \
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | \
  sort -k3 -n | tail -20
```

---

## 🎯 Ready to Commit

Your repository is configured and ready!

```bash
# Add all files (respects .gitignore)
git add .

# Review what will be committed
git status

# Commit
git commit -m "Initial commit: Multimodal RAG application with Groq"

# (Optional) Push to GitHub
git remote add origin <your-repo-url>
git push -u origin main
```

---

## ✅ Summary

- ✅ `.gitignore` configured with 60+ patterns
- ✅ `.gitkeep` files preserve directory structure
- ✅ `.env` file protected (never commits secrets)
- ✅ Virtual environment ignored
- ✅ Data files ignored (privacy)
- ✅ Source code tracked
- ✅ Documentation tracked
- ✅ Ready for GitHub/GitLab

**Your repository is secure and properly configured!** 🔒
