# pyright: reportMissingImports=false

import os
import uuid
import requests
from langchain_community.embeddings import HuggingFaceEmbeddings  
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document  

class MockLLM:
    def generate(self, prompt):
        return "This is a simulated response. Set GROQ_API_KEY for real LLaMA responses. Context: " + prompt[:200]

class GroqLLM:
    def __init__(self, api_key):
        self.api_key = api_key
        self.url = "https://api.groq.com/openai/v1/chat/completions"
        
    def generate(self, prompt):
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "llama-3.1-8b-instant",
            "messages": [{"role": "user", "content": prompt}]
        }
        res = requests.post(self.url, headers=headers, json=data, timeout=10)
        if res.status_code == 200:
            return res.json()['choices'][0]['message']['content']
        return f"API Error: {res.status_code} - {res.text}"

VECTOR_STORE_PATH = "faiss_index"

def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def process_document(text, filename=""):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len
    )
    chunks = text_splitter.split_text(text)
    docs = [Document(page_content=chunk, metadata={"source": filename}) for chunk in chunks]
    embeddings = get_embeddings()
    
    if os.path.exists(VECTOR_STORE_PATH):
        db = FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)
        db.add_documents(docs)
    else:
        db = FAISS.from_documents(docs, embeddings)
        
    db.save_local(VECTOR_STORE_PATH)
    return str(uuid.uuid4())

def answer_query(query):
    if not os.path.exists(VECTOR_STORE_PATH):
        return {"error": "No documents ingested"}
        
    embeddings = get_embeddings()
    db = FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)
    docs = db.similarity_search(query, k=3)
    context = "\n---\n".join([doc.page_content for doc in docs])
    
    prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"
    
    api_key = os.environ.get("GROQ_API_KEY")
    llm = GroqLLM(api_key) if api_key else MockLLM()
    
    return {
        "llm_response": llm.generate(prompt),
        "retrieved_context": [doc.page_content for doc in docs],
        "sources": [doc.metadata.get("source", "unknown") for doc in docs]
    }
