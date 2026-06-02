import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore

document_store = DocumentStore()

stats_before = document_store.index.describe_index_stats()
print(f"Vectors before: {stats_before.total_vector_count}")

document_store.clear_index()

stats_after = document_store.index.describe_index_stats()
print(f"Vectors after: {stats_after.total_vector_count}")
