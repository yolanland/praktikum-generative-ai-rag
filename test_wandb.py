import os
import wandb
import datetime
from dotenv import load_dotenv

load_dotenv()

def main():
    try:
        print("Mencoba login W&B menggunakan API key...")
        wandb.login(key=os.getenv("WANDB_API_KEY"))
        
        print("Menginisialisasi test run ke rag-praktikum-minggu11...")
        run = wandb.init(
            project="rag-praktikum-minggu11",
            name=f"Eksperimen-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
        )
        
        print("Mencatat log payload uji coba...")
        wandb.log({
            "Mode": "CLI Test Baseline",
            "Pertanyaan": "Tes dari server",
            "Jawaban AI": "Log diterima dengan baik.",
            "Chunk Size": 1000,
            "Chunk Overlap": 200,
            "Top-K": 4,
            "Nama PDF": "Testing",
            "Timestamp": datetime.datetime.now().isoformat()
        })
        run.finish()
        print("W&B Testing Selesai. Eksekusi sukses.")
    except Exception as e:
        print("W&B Error Terjadi:", e)

if __name__ == "__main__":
    main()
