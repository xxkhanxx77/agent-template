from lib.rag.document_store import DocumentStore



store = DocumentStore()

# Test chunk_text method
def test_chunk_basic():
    text = "A" * 1000
    print(f"Text preview = {text[:100]}")

    chunks = store.chunk_text(text,chunk_size = 500, overlap = 50)
    print(f"Chunks count = {len(chunks)}")
    assert len(chunks)==3



def test_chunk_small():
    chunks = store.chunk_text("Hello World")
    print(f"small chunks should return 1 :{len(chunks)}")
    assert len(chunks) == 1

def test_chunk_overlap():
    text = "0123456789" * 100  # 1000 chars
    chunks = store.chunk_text(text, chunk_size=500, overlap=50)
    print(f"Test 4 - Chunk 1 ends with: ...{chunks[0][-10:]}")
    print(f"Test 4 - Chunk 2 starts with: {chunks[1][:10]}...")
    # last 50 chars of chunk 1 should match first 50 chars of chunk 2
    assert chunks[0][-50:] == chunks[1][:50]
