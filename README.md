# Local RAG Intelligence

A completely free, fully local Retrieval-Augmented Generation (RAG) Terminal application. This fast and lightweight script allows you to chat with your private documents using a locally running language model (Ollama).

## Features
- Complete Privacy: All document processing and AI generation happens entirely on your local machine.
- Lightning Fast: Embeddings & Vector Databases are loaded into memory for instant queries.
- No Limits: Completely bypasses rate limits associated with cloud API providers.

## Setup Instructions

### 1. Prerequisites
You must have the following installed on your machine:
- Python 3
- The `uv` package manager (or standard `pip` inside a virtual environment).
- [Ollama](https://ollama.com/) installed and running locally.
- The `llama3` model downloaded via Ollama (`ollama pull llama3`).

### 2. Installation
Run these commands in your terminal to set up the environment:

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 3. Usage
Place your documents inside the designated folders:
- Text files: `data/text_files/`
- PDF files: `data/pdfs/`

To ingest your files and build the RAG Database, run:
```bash
python main.py ingest
```

Once the files are saved, you can chat with the AI directly from the terminal:
```bash
python main.py query "Who are you?"
```

---

## How to push this code to GitHub

If you want to back this code up to your GitHub account, follow these steps:

### Step 1: Initialize Git
First, make sure your terminal is inside the project folder, then prepare it for git:
```bash
git init
git add .
git commit -m "Initial commit of Local RAG Terminal App"
```

### Step 2: Create a GitHub Repository
1. Go to Github.com and log in.
2. Click the "+" button in the top right and select "New repository".
3. Name your repository (for example: `local-rag-app`).
4. Leave it as Public or Private. Do NOT initialize it with a README (leave the checkboxes empty).
5. Click "Create repository".

### Step 3: Link and Push
GitHub will show you a page with instructions. Copy the block of code under "push an existing repository from the command line" and paste it into your terminal. It will look like this:

```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/local-rag-app.git
git push -u origin main
```

That is it! Your code is now securely backed up on GitHub. Because we configured the `.gitignore` file earlier, your private databases and secret notes were automatically skipped and remain safe on your laptop.
