import streamlit as st
import os
import tempfile
import wandb
import datetime
import atexit
from dotenv import load_dotenv
from src.engine import process_pdfs, get_retriever
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

@st.cache_resource
def setup_wandb():
    wandb.login(key=os.getenv("WANDB_API_KEY"))
    run = wandb.init(
        project="rag-praktikum-minggu11",
        name=f"Sesi-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    )
    atexit.register(wandb.finish)
    return run

wandb_run = setup_wandb()

st.set_page_config(page_title="Pro AI Research Assistant", layout="wide")
st.title("🤖 Pro AI Assistant (Gemini & Chroma Optimized)")

if "messages" not in st.session_state:
    st.session_state.messages = []

# === PENGATURAN UI SIDEBAR ===
with st.sidebar:
    st.header("⚙️ Konfigurasi Eksperimen")
    mode_ai = st.radio("Pilih Mode AI", ["Baseline (Gemini murni)", "RAG (Gemini + ChromaDB)"])
    
    st.markdown("---")
    chunk_size = st.slider("Chunk Size", min_value=100, max_value=2000, value=1000, step=100)
    chunk_overlap = st.slider("Chunk Overlap", min_value=0, max_value=500, value=200, step=50)
    top_k = st.slider("Top-K Retriever", min_value=1, max_value=10, value=4, step=1)
    
    st.markdown("---")
    st.header("📂 Document Center")
    if "retriever" in st.session_state:
        st.success("✅ Database Vektor Aktif")
    
    uploaded_files = st.file_uploader("Upload PDF baru", type="pdf", accept_multiple_files=True)
    if uploaded_files and st.button("🚀 Proses Dokumen"):
        temp_paths = []
        for uploaded_file in uploaded_files:
            temp_path = os.path.join(tempfile.gettempdir(), uploaded_file.name)
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            temp_paths.append(temp_path)
        
        with st.spinner("Memproses ulang database dengan parameter terbaru..."):
            st.session_state.retriever = process_pdfs(
                temp_paths,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                top_k=top_k
            )
            st.success("Berhasil diupdate!")
            st.rerun()

# Update retriever in session state dynamically if it exists (for top_k changes without upload)
if "retriever" not in st.session_state:
    existing_retriever = get_retriever(top_k=top_k)
    if existing_retriever:
        st.session_state.retriever = existing_retriever
else:
    # Selalu pastikan nilai top_k terakhir tersinkron pada antarmuka berjalan
    if hasattr(st.session_state.retriever, 'search_kwargs'):
        st.session_state.retriever.search_kwargs['k'] = top_k

# === RENDER HISTORI OBROLAN ===
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# === INTERAKSI OBROLAN ===
if prompt := st.chat_input("Tanyakan sesuatu..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Inisialisasi LLM model terbaru (gemini-3.5-flash sebagaimana list_models yang tersedia)
    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    
    # Fungsi helper untuk memparsing output list of dicts ke plain teks
    def parse_gemini_content(content):
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            text_blocks = []
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    text_blocks.append(block.get("text", ""))
                elif isinstance(block, str):
                    text_blocks.append(block)
            return "".join(text_blocks)
        return str(content)
        
    with st.chat_message("assistant"):
        if mode_ai == "Baseline (Gemini murni)":
            # MODE 1: BASELINE (Direct LLM Prompt)
            response = llm.invoke(prompt)
            full_response = parse_gemini_content(response.content)
        else:
            # MODE 2: RAG (Retriever QA)
            if "retriever" in st.session_state:
                docs = st.session_state.retriever.invoke(prompt)
                context_text = "\n\n".join([doc.page_content for doc in docs])
                augmented_prompt = f"Gunakan referensi berikut untuk menjawab secara akurat.\n\nReferensi:\n{context_text}\n\nPertanyaan: {prompt}"
                response = llm.invoke(augmented_prompt)
                base_ai_response = parse_gemini_content(response.content)
                
                # --- SOURCE CITATION ---
                unique_sources = []
                seen_sources = set()
                for doc in docs:
                    src_path = str(doc.metadata.get("source", "Unknown"))
                    src_file = src_path.split("/")[-1].split("\\")[-1]
                    page = doc.metadata.get("page", 0) + 1
                    citation = f"• {src_file} (Halaman {page})"
                    
                    if citation not in seen_sources:
                        seen_sources.add(citation)
                        unique_sources.append(citation)
                        
                citation_block = "\n\n---\n**📚 Sumber Referensi**\n\n" + "\n".join(unique_sources)
                full_response = base_ai_response + citation_block
            else:
                full_response = "⚠️ Harap upload dokumen terlebih dahulu untuk menggunakan Mode RAG."
                
        st.markdown(full_response)
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        
        # --- TAHAP 4: WEIGHTS & BIASES LOGGING ---
        try:
            # Kumpulkan nama file PDF 
            pdf_names = ""
            if "uploaded_files" in locals() and uploaded_files:
                pdf_names = ", ".join([f.name for f in uploaded_files])
            else:
                pdf_names = "None"
                
            wandb.log({
                "Mode": mode_ai,
                "Pertanyaan": prompt,
                "Jawaban AI": full_response,
                "Chunk Size": chunk_size,
                "Chunk Overlap": chunk_overlap,
                "Top-K": top_k,
                "Nama PDF": pdf_names,
                "Timestamp": datetime.datetime.now().isoformat()
            })
        except Exception as e:
            st.toast(f"Gagal mencatat logger ke W&B: {e}", icon="⚠️")