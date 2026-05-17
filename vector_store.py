import os
import chromadb
from google import genai
from ipc_data import IPC_SECTIONS
from dotenv import load_dotenv

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
client = None
if gemini_api_key and gemini_api_key != "your_gemini_api_key_here":
    client = genai.Client(api_key=gemini_api_key)


class GeminiEmbeddingFunction:
    """Custom embedding function using the latest Gemini embedding model."""

    def name(self):
        return "gemini-embedding-001"

    def build_name(self):
        return self.name()

    def _embed(self, texts):
        """Embed a list of texts."""
        embeddings = []
        for text in texts:
            if client is None:
                raise ValueError("Gemini API key is missing or invalid.")
            result = client.models.embed_content(
                model="models/gemini-embedding-001",
                contents=text
            )
            embeddings.append(result.embeddings[0].values)
        return embeddings

    def __call__(self, input):
        return self._embed(input)

    def embed_documents(self, documents):
        return self._embed(documents)

    def embed_query(self, input):
        return self._embed(input)


class IPCVectorStore:
    def __init__(self):
        self._initialized = False
        self._collection = None

    def _ensure_initialized(self):
        if self._initialized:
            return
        
        print("Initializing ChromaDB vector store...")
        client = chromadb.PersistentClient(path="./chroma_db")
        self._embedding_fn = GeminiEmbeddingFunction()
        
        self._collection = client.get_or_create_collection(
            name="ipc_sections",
            embedding_function=self._embedding_fn
        )
        
        if self._collection.count() == 0:
            print("Populating ChromaDB with IPC sections (first run)...")
            ids = []
            documents = []
            metadatas = []
            
            for section in IPC_SECTIONS:
                ids.append(section["section"])
                doc_text = f"{section['title']}. {section['description']}"
                documents.append(doc_text)
                metadatas.append({
                    "section": section["section"],
                    "title": section["title"],
                    "description": section["description"][:500]
                })
            
            # Add in batches of 10 to avoid API rate limits
            batch_size = 10
            for i in range(0, len(ids), batch_size):
                end = min(i + batch_size, len(ids))
                self._collection.add(
                    documents=documents[i:end],
                    metadatas=metadatas[i:end],
                    ids=ids[i:end]
                )
                print(f"  Added sections {i+1}-{end} of {len(ids)}")
            
            print(f"Successfully added {len(IPC_SECTIONS)} sections to vector store.")
        else:
            print(f"ChromaDB already populated with {self._collection.count()} sections.")
        
        self._initialized = True

    def search_ipc_sections(self, query: str, top_k=5) -> list:
        self._ensure_initialized()
        
        results = self._collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        matched_sections = []
        if results and 'metadatas' in results and results['metadatas']:
            for metadata in results['metadatas'][0]:
                matched_sections.append(metadata)
                
        return matched_sections


# Singleton
_store = None

def search_ipc_sections(query: str, top_k=5) -> list:
    global _store
    if _store is None:
        _store = IPCVectorStore()
    return _store.search_ipc_sections(query, top_k)
