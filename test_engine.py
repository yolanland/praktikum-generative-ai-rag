import os
import shutil
from dotenv import load_dotenv

load_dotenv()
DB_DIR = "./chroma_db"
if os.path.exists(DB_DIR):
    shutil.rmtree(DB_DIR)

print("Imports Engine...")
from src.engine import get_embeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI

print("1. Testing Google Embeddings")
emb = get_embeddings()
res = emb.embed_query("Hello Gemini")
print("Dimensi:", len(res))

print("2. Testing ChromaDB")
vectorstore = Chroma.from_documents(documents=[Document(page_content="Data referensi RAG")], embedding=emb, persist_directory=DB_DIR)
retv = vectorstore.as_retriever(search_kwargs={"k": 1})
print("Retrieved docs:", len(retv.invoke("Referensi")))

print("ALL_VERIFIED")
