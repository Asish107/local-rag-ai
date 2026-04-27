import sys
import uuid
import requests

# Database and AI Tools
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# --- Configuration ---
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "rag_collection"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

print("Starting Local AI: Loading Database and Math Models into memory... please wait!")

# OPTIMIZATION 1: Start ChromaDB locally ONCE when the script starts
chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

# OPTIMIZATION 2: Load the heavy embedding math model ONCE into RAM
embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
print("Startup Complete!\n")

def ingest():
    """Reads files, chunks them, converts to vectors, and saves them."""
    print("1. Loading documents from data/ folders...")
    txt_loader = DirectoryLoader("data/text_files", glob="**/*.txt", loader_cls=TextLoader)
    pdf_loader = DirectoryLoader("data/pdfs", glob="**/*.pdf", loader_cls=PyMuPDFLoader)
    
    docs = []
    try: docs.extend(txt_loader.load())
    except: pass
    try: docs.extend(pdf_loader.load())
    except: pass
        
    if not docs:
        print("Error: No documents found in data folders!")
        sys.exit(1)
        
    print("2. Chunking documents into smaller paragraphs...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    
    print("3. Converting chunks into math vectors using SentenceTransformer...")
    texts = [chunk.page_content for chunk in chunks]
    embeddings = embedding_model.encode(texts)
    
    print("4. Saving chunks to local ChromaDB database...")
    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [{k: str(v) for k, v in (chunk.metadata or {}).items()} for chunk in chunks]
    
    collection.add(ids=ids, documents=texts, embeddings=embeddings.tolist(), metadatas=metadatas)
    print(f"Success! Saved {len(chunks)} text chunks to the database! You can now query them.")

def query(question):
    """Searches the database and asks your local Ollama AI to write an answer."""
    print(f"User Question: {question}")
    
    # 1. Convert question to vector instantly
    query_embedding = embedding_model.encode([question])[0].tolist()
    
    # 2. Search Database safely
    db_size = collection.count()
    retrieved_texts = []
    
    if db_size > 0:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(3, db_size),
            include=["documents", "metadatas", "distances"]
        )
        if results.get("documents") and results["documents"]:
            retrieved_texts = results["documents"][0]
        
    # Combine all retrieved chunks into one big context string
    context_str = "\n\n---\n\n".join(retrieved_texts) if retrieved_texts else "No documents provided in the database."
    
    # 3. Write a conversational prompt for the AI
    prompt = f"""You are Nexus, a friendly Local AI assistant.
    
    If the user's question is a simple greeting (like 'hi', 'hello', 'who are you'), reply conversationally in a friendly tone.
    Otherwise, answer the user's question using ONLY the provided Source Context. If the Source Context doesn't contain the answer, politely say you don't know based on the provided documents.
    
    Source Context:
    {context_str}
    
    Question: {question}"""
    
    # 4. Generate Answer using your LOCAL Ollama (100% Free, No Limits)
    print("Asking Nexus (phi3 model via Ollama)...")
    ollama_url = "http://localhost:11434/api/generate"
    ollama_data = {
        "model": "phi3",
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(ollama_url, json=ollama_data)
        ai_answer = response.json().get("response", "Error: Unexpected response from Ollama")
    except requests.exceptions.ConnectionError:
        ai_answer = "Error connecting to Ollama! Make sure the Ollama app is open and running on your Mac."
    except Exception as e:
        ai_answer = f"Error: {str(e)}"
    
    print("\n================= AI RESPONSE =================")
    print(ai_answer)
    print("===============================================\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Welcome to Nexus Local RAG!")
        print("Usage:")
        print("  python main.py ingest     <-- Saves your documents")
        print("  python main.py query \"Your question here\"  <-- Asks the AI a question")
        sys.exit(1)
        
    command = sys.argv[1].lower()
    
    if command == "ingest":
        ingest()
    elif command == "query":
        if len(sys.argv) < 3:
            print("Please provide a question!")
            print("Example: python main.py query \"What is Python covered used for?\"")
        else:
            query(sys.argv[2])
    else:
        print(f"Unknown command: {command}")
