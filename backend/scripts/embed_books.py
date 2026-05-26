import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentence_transformers import SentenceTransformer
import chromadb

print("Loading embedding model... (first run downloads ~90MB, be patient)")
embedder = SentenceTransformer("all-MiniLM-L6-v2")
print("Model loaded.")

client = chromadb.PersistentClient(path="./chroma_store")

try:
    client.delete_collection("books")
    print("Cleared existing collection.")
except:
    pass

collection = client.get_or_create_collection(
    name="books",
    metadata={"hnsw:space": "cosine"}
)

with open("data/books.json") as f:
    books = json.load(f)

print(f"Embedding {len(books)} books...")

for book in books:
    vector = embedder.encode(book["description"]).tolist()

    collection.add(
        ids=[book["id"]],
        embeddings=[vector],
        metadatas=[{
            "title": book["title"],
            "author": book["author"],
            "genre": book["genre"],
            "description": book["description"]
        }]
    )
    print(f"  Embedded: {book['title']}")

print(f"\nDone. {len(books)} books stored in ChromaDB.")
