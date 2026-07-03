import sys
import os
import shutil
import inspect

print("==================================================")
print("1, 2, 4. Python Cache Audit & Imports")
print("==================================================")
cache_dir = os.path.join(os.path.dirname(__file__), "src", "__pycache__")
if os.path.exists(cache_dir):
    print(f"[CACHE] Ditemukan direktori cache lama di: {cache_dir}")
    shutil.rmtree(cache_dir)
    print("[CACHE] direktori __pycache__ berhasil dihapus!")
else:
    print("[CACHE] Tidak ada cache di src/.")

try:
    import src.engine as engine_module
    print(f"[IMPORT] Engine diimpor dari file fisik: {engine_module.__file__}")
except Exception as e:
    print(f"[IMPORT ERROR] {e}")

print("\n==================================================")
print("3, 6. Function Signatures & Parameter Console")
print("==================================================")
try:
    sig1 = inspect.signature(engine_module.get_retriever)
    print(f"Function: engine.py -> get_retriever{sig1}")
    print(f"Top_k parameter exists: {'top_k' in sig1.parameters}")
except Exception as e:
    print(e)
    
try:
    sig2 = inspect.signature(engine_module.process_pdfs)
    print(f"Function: engine.py -> process_pdfs{sig2}")
    print(f"Required parameters exists: {all(k in sig2.parameters for k in ['pdf_paths', 'chunk_size', 'chunk_overlap', 'top_k'])}")
except Exception as e:
    print(e)

print("\n==================================================")
print("6. app.py Sync Audit")
print("==================================================")
with open("app.py", "r", encoding="utf-8") as f:
    app_content = f.read()
    process_check = "process_pdfs(" in app_content and "top_k=top_k" in app_content
    retriever_check = "get_retriever(" in app_content and "top_k=top_k" in app_content
    print(f"app.py memanggil process_pdfs dengan mapping yang benar: {process_check}")
    print(f"app.py memanggil get_retriever dengan mapping yang benar: {retriever_check}")
    
print("\nAUDIT FINISHED")
