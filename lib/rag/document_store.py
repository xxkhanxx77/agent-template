from pinecone import Pinecone
from openai import OpenAI
from pypdf import PdfReader
from lib.common.config import config
from lib.common.logger import logger

class DocumentStore:
    def __init__(self):
        self.pinecone = Pinecone(api_key=config['pinecone']['api_key'])
        self.index = self.pinecone.Index(config['pinecone']['index_name'])
        self.openai = OpenAI(api_key=config['openai']['api_key'])

    def embed_text(self,text:str) -> list[float]:
        response =  self.openai.embeddings.create(model="text-embedding-3-small", input=text)
        return response.data[0].embedding

    def chunk_text(self,text:str,chunk_size: int = 500, overlap: int = 50)-> list[str]:
        chunks =[]
        for i in range(0, len(text), chunk_size - overlap):
            chunks.append(text[i:i+ chunk_size])
        return chunks

    def load_pdf(self , pdf_path :str):
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        chunks = self.chunk_text(text)
        print(f"chunks: {chunks}")
        return chunks

    def load_text(self, text_path: str) -> list[str]:
        with open(text_path, "r", encoding="utf-8") as f:
            text = f.read()
        chunks = self.chunk_text(text)
        print(f"chunks: {len(chunks)}")
        return chunks

    def embed_chunks(self, chunks: list[str]) -> list[list[float]]:
        return [self.embed_text(chunk) for chunk in chunks]

    def upsert_pinecone(self, chunks: list[str], embeddings: list[list[float]]) -> None:
        vectors =[]
        for i , (chunk, embedding ) in enumerate(zip(chunks,embeddings)):
            vectors.append((
                        f"chunk-{i}",
                        embedding,
                        {"text": chunk, "chunk_index": i}
                    ))
        self.index.upsert(vectors=vectors)

    def clear_index(self) -> None:
        self.index.delete(delete_all=True)
        print("Pinecone index cleared.")

    def search(self , query:str , top_k: int=3)-> list[str]:
        query_embedding = self.embed_text(query)
        results = self.index.query(vector=query_embedding,top_k=top_k , include_metadata=True)
        logger.info(f"Results: {results}")
        return [result['metadata']['text'] for result in results['matches']]
