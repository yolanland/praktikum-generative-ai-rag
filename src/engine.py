import os
from .processor import load_and_split_pdfs
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

DB_DIR = "./chroma_db"

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2")

def get_retriever(top_k=4):
    if os.path.exists(DB_DIR) and os.listdir(DB_DIR):
        vectorstore = Chroma(
            persist_directory=DB_DIR,
            embedding_function=get_embeddings()
        )
        return vectorstore.as_retriever(search_kwargs={"k": top_k})
    return None

def process_pdfs(pdf_paths, chunk_size=1000, chunk_overlap=200, top_k=4):
    splits = load_and_split_pdfs(pdf_paths, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    
    if os.path.exists(DB_DIR) and os.listdir(DB_DIR):
        vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=get_embeddings())
        vectorstore.add_documents(splits)
    else:
        vectorstore = Chroma.from_documents(
            documents=splits, 
            embedding=get_embeddings(),
            persist_directory=DB_DIR
        )
    
    return vectorstore.as_retriever(search_kwargs={"k": top_k})