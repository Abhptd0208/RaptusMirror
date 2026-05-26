# ai/memory.py
# Concept: the agent needs to remember past interactions.
# We use a simple JSON file as a key-value store.
# In production you'd swap this for Redis or a database.

import json
import os

MEMORY_FILE = "memory_store.json"

def load_memory() -> dict:
    """Load all stored user sessions from disk."""
    if not os.path.exists(MEMORY_FILE):
        return {}
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(data: dict) -> None:
    """Persist memory to disk."""
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

def remember(session_id: str, key: str, value) -> None:
    """Store a single value for a session."""
    memory = load_memory()
    if session_id not in memory:
        memory[session_id] = {}
    memory[session_id][key] = value
    save_memory(memory)

def recall(session_id: str, key: str, default=None):
    """Retrieve a value for a session."""
    memory = load_memory()
    return memory.get(session_id, {}).get(key, default)
