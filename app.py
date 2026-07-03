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

st.set_page_config(page_title="AI Academic Assistant", layout="centered", initial_sidebar_state="expanded")

st.markdown("""
<style>
/* Global Background - ChatGPT/Perplexity Style */
.stApp {
    background-color: #F8FAFC !important;
}

/* Base structural limits */
.main .block-container {
    padding-top: 1.5rem !important;
    max-width: 800px !important;
}

/* Titles */
h1 {
    font-weight: 800 !important;
    color: #1E293B !important;
    font-size: 2.2rem !important;
    margin-bottom: 5px !important;
}
.app-subtitle {
    font-size: 1.05rem;
    color: #475569;
    margin-bottom: 25px;
    line-height: 1.5;
}

/* Dynamic Badges */
.badge-baseline {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 20px;
    background-color: #FEF3C7;
    color: #D97706;
    font-weight: 600;
    font-size: 0.85rem;
    margin-bottom: 15px;
    border: 1px solid #FDE68A;
}
.badge-rag {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 20px;
    background-color: #D1FAE5;
    color: #059669;
    font-weight: 600;
    font-size: 0.85rem;
    margin-bottom: 15px;
    border: 1px solid #A7F3D0;
}

/* Response AI Card Styles */
.response-card {
    background-color: #FFFFFF;
    border-radius: 12px;
    padding: 15px 20px;
    font-size: 0.85rem;
    color: #475569;
    box-shadow: 0px 4px 6px -1px rgba(0, 0, 0, 0.05);
    margin-top: 15px;
    border: 1px solid #E2E8F0;
}
.response-card-title {
    font-weight: 700;
    color: #10B981;
    margin-bottom: 5px;
    font-size: 0.95rem;
}

/* Fix chat elements to be transparent and modern */
div[data-testid="stChatMessage"] {
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 10px 0px !important;
}

/* User Messages get blue background mimicking modern apps */
div[data-testid="stChatMessage"]:has(div[data-testid="stIconMaterial"]:contains("person")) {
    background-color: #EFF6FF !important;
    border-radius: 12px;
    padding: 15px !important;
}

/* Remove default sidebar colors for cleaner look */
div[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E2E8F0;
}

/* Footer Section */
.custom-footer {
    text-align: center;
    color: #94A3B8;
    font-size: 0.85rem;
    padding-top: 50px;
    padding-bottom: 20px;
    border-top: 1px solid #E2E8F0;
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)

# --- 1. TITLE & SUBTITLE ---
st.markdown("<h1>🎓 AI Academic Assistant</h1>", unsafe_allow_html=True)
st.markdown("""
<div class="app-subtitle">
    <strong>Retrieval-Augmented Generation (RAG) with Google Gemini</strong><br>
    Asisten AI untuk menjawab pertanyaan berdasarkan dokumen PDF secara cepat, akurat, dan kontekstual.
</div>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

# === 3. PENGATURAN UI SIDEBAR ===
with st.sidebar:
    st.header("📂 Document")
    uploaded_files = st.file_uploader("Upload PDF", type="pdf", accept_multiple_files=True, label_visibility="collapsed")
    
    if uploaded_files and st.button("🚀 Proses Dokumen", type="primary", use_container_width=True):
        temp_paths = []
        for uploaded_file in uploaded_files:
            temp_path = os.path.join(tempfile.gettempdir(), uploaded_file.name)
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            temp_paths.append(temp_path)
        
        # 6. LOADING STAGED PROCESSING PDF
        with st.status("⚙️ Menyiapkan dokumen...", expanded=True) as status:
            st.write("📚 Membaca dokumen...")
            st.write("✂️ Membagi dokumen...")
            st.write("🧠 Membuat embedding...")
            st.write("💾 Menyimpan ke ChromaDB...")
            
            st.session_state.retriever = process_pdfs(
                temp_paths,
                chunk_size=st.session_state.get("cfg_chunk_size", 1000),
                chunk_overlap=st.session_state.get("cfg_chunk_overlap", 200),
                top_k=st.session_state.get("cfg_top_k", 4)
            )
            status.update(label="Proses Selesai!", state="complete", expanded=False)
        st.rerun()

    if "retriever" in st.session_state:
        num_docs = len(uploaded_files) if uploaded_files else 1
        st.info(f"✅ {num_docs} Dokumen siap digunakan", icon="📄")

    st.markdown("---")
    st.header("⚙️ Pengaturan RAG")
    mode_ai = st.radio("Mode", ["Baseline", "RAG"], horizontal=True, label_visibility="collapsed")
    
    st.slider("Chunk Size", 100, 2000, 1000, 100, key="cfg_chunk_size")
    st.slider("Chunk Overlap", 0, 500, 200, 50, key="cfg_chunk_overlap")
    st.slider("Top-K Retriever", 1, 10, 4, 1, key="cfg_top_k")

# --- 4. STATUS MODE ---
if mode_ai == "Baseline":
    st.markdown('<div class="badge-baseline">🟡 Baseline Mode</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="badge-rag">🟢 RAG Active</div>', unsafe_allow_html=True)

# Sync engine variables quietly
if "retriever" not in st.session_state:
    existing_retriever = get_retriever(top_k=st.session_state.get("cfg_top_k", 4))
    if existing_retriever:
        st.session_state.retriever = existing_retriever
else:
    if hasattr(st.session_state.retriever, 'search_kwargs'):
        st.session_state.retriever.search_kwargs['k'] = st.session_state.get("cfg_top_k", 4)


# === 5. RENDER HISTORI OBROLAN ===
for message in st.session_state.messages:
    avatar = "👤" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"], unsafe_allow_html=True)
        if "card" in message:
            st.markdown(message["card"], unsafe_allow_html=True)

# === INTERAKSI OBROLAN ===
if prompt := st.chat_input("Tanyakan sesuatu ke Asisten AI..."):
    st.chat_message("user", avatar="👤").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash")
    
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
        
    with st.chat_message("assistant", avatar="🤖"):
        c_chunk = st.session_state.get("cfg_chunk_size", 1000)
        c_overlap = st.session_state.get("cfg_chunk_overlap", 200)
        c_topk = st.session_state.get("cfg_top_k", 4)
        c_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        card_html = ""

        if mode_ai == "Baseline":
            with st.status("🧠 Gemini sedang menyusun jawaban...", expanded=True) as status:
                response = llm.invoke(prompt)
                full_response = parse_gemini_content(response.content)
                status.update(label="Selesai", state="complete", expanded=False)
            
            st.markdown(full_response)
            
            # --- 7. RESPONSE CARD ---
            card_html = f"""
            <div class="response-card">
                <div class="response-card-title">ℹ️ Response Information</div>
                <strong>Mode:</strong> Baseline<br>
                <strong>Timestamp:</strong> {c_time}
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)
            st.session_state.messages.append({"role": "assistant", "content": full_response, "card": card_html})
            
        else:
            if "retriever" in st.session_state:
                # --- 6. LOADING STAGED GENERATION ---
                with st.status("🔎 Mencari informasi...", expanded=True) as status:
                    st.write("📄 Mengambil referensi...")
                    docs = st.session_state.retriever.invoke(prompt)
                    context_text = "\n\n".join([doc.page_content for doc in docs])
                    augmented_prompt = f"Gunakan referensi berikut untuk menjawab secara akurat.\n\nReferensi:\n{context_text}\n\nPertanyaan: {prompt}"
                    
                    st.write("🧠 Gemini sedang menyusun jawaban...")
                    response = llm.invoke(augmented_prompt)
                    base_ai_response = parse_gemini_content(response.content)
                    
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
                    status.update(label="Selesai", state="complete", expanded=False)
                
                st.markdown(full_response)
                
                card_html = f"""
                <div class="response-card">
                    <div class="response-card-title">ℹ️ Response Information</div>
                    <strong>Mode:</strong> RAG Active<br>
                    <strong>Chunk Size:</strong> {c_chunk} &nbsp;|&nbsp; <strong>Overlap:</strong> {c_overlap} &nbsp;|&nbsp; <strong>Top-K:</strong> {c_topk}<br>
                    <strong>Timestamp:</strong> {c_time}
                </div>
                """
                st.markdown(card_html, unsafe_allow_html=True)
                st.session_state.messages.append({"role": "assistant", "content": full_response, "card": card_html})
                
            else:
                full_response = "⚠️ Harap upload dokumen terlebih dahulu untuk menggunakan Mode RAG."
                st.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                
        # --- LOGGING ---
        try:
            pdf_names = "None"
            if "uploaded_files" in locals() and uploaded_files:
                pdf_names = ", ".join([f.name for f in uploaded_files])
                
            if "card" in st.session_state.messages[-1]:
                wandb.log({
                    "Mode": mode_ai,
                    "Pertanyaan": prompt,
                    "Jawaban AI": full_response,
                    "Chunk Size": c_chunk,
                    "Chunk Overlap": c_overlap,
                    "Top-K": c_topk,
                    "Nama PDF": pdf_names,
                    "Timestamp": datetime.datetime.now().isoformat()
                })
        except Exception as e:
            st.toast(f"Gagal mencatat logger ke W&B: {e}", icon="⚠️")

# --- 9. FOOTER ---
st.markdown("""
<div class="custom-footer">
    <strong>AI Academic Assistant</strong><br>
    Powered by Google Gemini • LangChain • ChromaDB • Streamlit • Weights & Biases
</div>
""", unsafe_allow_html=True)
