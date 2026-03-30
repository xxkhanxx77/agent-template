import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore
document_store = DocumentStore()

results = document_store.search("what engine does the D-max use?")
for i , text in enumerate(results):
    print(f"\n--- result  {i+1} ---")
    print(text)
