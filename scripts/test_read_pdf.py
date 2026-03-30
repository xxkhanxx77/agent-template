from pypdf import PdfReader
import sys
sys.path.insert(0, "")
from lib.rag.document_store import DocumentStore

# reader = PdfReader("data/Brochure-2025_EN-Original_R01.pdf")

document_stroe = DocumentStore()
# document_stroe.load_pdf("data/Brochure-2025_EN-Original_R01.pdf")
chunks = document_stroe.load_pdf("data/Brochure-2025_EN-Original_R01.pdf")
vector = document_stroe.embed_text(chunks[0])
print(f"Vector length: {len(vector)}")
print(f"First 5 values: {vector[:5]}")
# for i, page in enumerate(reader.pages):
#     text = page.extract_text()
#     print(f"\n--- Page {i+1} ---")
#     print(text[:500] if text else "No text found")
