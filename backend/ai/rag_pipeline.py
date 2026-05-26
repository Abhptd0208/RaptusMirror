import requests
from sentence_transformers import SentenceTransformer
import chromadb
import os

# Load embedding model (already cached from previous step, loads instantly)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to ChromaDB
client = chromadb.PersistentClient(path="./chroma_store")
collection = client.get_collection("books")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


def retrieve_books(query_text: str, n_results: int = 3) -> list:
    """
    Convert query text into a vector and find the most similar books.
    This is the RETRIEVAL step of RAG.
    """
    query_vector = embedder.encode(query_text).tolist()

    results = collection.query(
        query_embeddings=[query_vector],
        n_results=n_results
    )

    books = []
    for i in range(len(results["ids"][0])):
        books.append({
            "id": results["ids"][0][i],
            **results["metadatas"][0][i],
            "similarity": round(1 - results["distances"][0][i], 3)
        })

    return books


def call_ollama(prompt: str) -> str:
    """
    Call the local Ollama LLM.
    """
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 200
                }
            },
            timeout=60
        )
        return response.json()["response"]
    except Exception as e:
        return f"LLM unavailable: {str(e)}"


def generate_recommendation(personality_text: str, book: dict) -> str:
    """
    Give the retrieved book + user personality to the LLM.
    Ask it to explain why this book suits this person.
    This is the GENERATION step of RAG.
    """
    prompt = f"""You are a thoughtful book recommendation assistant.

User personality:
{personality_text}

Book:
Title: {book['title']}
Author: {book['author']}
Description: {book['description']}

In 2 sentences, explain specifically why this book suits this person.
Be personal and specific. Do not recommend other books."""

    return call_ollama(prompt)
