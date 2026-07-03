# 🤖 Pro AI Research Assistant - Praktikum RAG (Google Gemini)

Aplikasi Chatbot PDF cerdas berbasis **RAG (Retrieval-Augmented Generation)** yang dimodifikasi khusus untuk memenuhi penugasan praktikum AI Generatif menggunakan keseluruhan Infrastruktur Google.

## 🌟 Fitur Utama
- **Multi-PDF Support**: Mampu mengunggah dan menganalisis banyak dokumen sekaligus secara simultan.
- **Two AI Modes**: Komparasi secara langsung antara metode **Baseline (Gemini Murni)** dan metode **RAG (Gemini + ChromaDB)** dalam satu interface.
- **Dynamic Parameters**: Pengaturan eksperimen *Chunk Size*, *Chunk Overlap*, dan *Top-K* Retriever langsung dijalankan secara statis melalui UI sidebar.
- **Experiment Tracking**: Setiap obrolan dan respons diekstrak bersama metrik model (Timestamp, Hyperparameters) dan dikirim secara otomatis ke dasbor analitik **Weights & Biases (W&B)**.
- **Cloud Google Engines**: Proses *embedding* dan konversi vektor 100% menggunakan API Generative AI milik Google, membuang beban komputasi lokal sebelumnya.

## 🛠️ Tech Stack Modifikasi Praktikum
- **Framework**: LangChain v1.3.x (Ecosystem Modern).
- **Vector Store**: `langchain-chroma`.
- **Embedding Model**: `GoogleGenerativeAIEmbeddings` (`models/gemini-embedding-2`).
- **LLM**: Google Gemini (`gemini-3.5-flash`).
- **Monitoring**: Weights & Biases (`wandb`).
- **Interface**: Streamlit.

## 🚀 Instalasi & Penggunaan

1. **Persiapan Virtual Environment & Dependency**
   ```bash
   pip install -r requirements.txt
   ```

2. **Konfigurasi API Key**
   Buat file `.env` di direktori utama, lalu masukkan _secred credentials_ Anda:
   ```env
   GOOGLE_API_KEY=AIzaSy_Ganti_Kunci_Ini
   WANDB_API_KEY=Kunci_Wandb_Anda_Disini
   ```

3. **Jalankan Aplikasi Streamlit**
   Pastikan folder `./chroma_db` telah dibersihkan di setiap awal sesi eksperimen.
   ```bash
   streamlit run app.py
   ```

4. **Metodologi Pengujian di Dasbor W&B**
   Tabel hasil yang ada di `rag-praktikum-minggu11` akan menjadi data referensi perbandingan `hasil_baseline.md` vs `hasil_rag.md` pada laporan Anda.