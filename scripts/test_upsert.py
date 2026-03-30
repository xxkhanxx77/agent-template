import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore
document_store = DocumentStore()
test_chunks = [
      "The Isuzu D-Max V-Cross 3.0 starts at 1,169,000 THB.",
      "The D-Max engine is a 3.0L Ddi Blue Power with 190 HP."
]

embeddings = document_store.embed_chunks(test_chunks)
print(f"Got {len(embeddings)} embeddings, dim = {len(embeddings[0])}")

document_store.upsert_pinecone(test_chunks, embeddings)
print("Upsert done!")

# Verify — check Pinecone index stats
stats = document_store.index.describe_index_stats()
print(f"Vectors in Pinecone: {stats.total_vector_count}")
