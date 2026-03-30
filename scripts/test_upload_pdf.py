import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore
document_store = DocumentStore()
try :
    chunks = document_store.load_pdf('data/Brochure-2025_EN-Original_R01.pdf')
    print(f'chunk: {len(chunks)}')

    embeddings = document_store.embed_chunks(chunks)
    print(f'embeddings: {len(embeddings)}')


    document_store.upsert_pinecone(chunks,embeddings)
    print(f'upserted: Done')

    stats = document_store.index.describe_index_stats()
    print(f"Vectors in Pinecone: {stats.total_vector_count}")
except Exception as e:
    print(f'error: {e}')
