import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore

document_store = DocumentStore()

try:
    chunks = document_store.load_text("data/menscape_knowledge_base.txt")
    print(f"Loaded {len(chunks)} chunks")

    embeddings = document_store.embed_chunks(chunks)
    print(f"Created {len(embeddings)} embeddings")

    document_store.upsert_pinecone(chunks, embeddings)
    print("Upserted to Pinecone: Done")

    stats = document_store.index.describe_index_stats()
    print(f"Total vectors in Pinecone: {stats.total_vector_count}")
except Exception as e:
    print(f"Error: {e}")
