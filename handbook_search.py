"""The handbook search (Module 2), shared by the desk and, from Module 3, the MCP server.

Given: open_collection() and embed_question(). Yours to fill: search() and found_rule_ids().
Nothing here is traced: handler.py traces the search as one step of the message's trace.
"""

import ctypes
import logging
import os
import platform
import re
from pathlib import Path
from typing import List

import chromadb
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

PROJECT_FOLDER = Path(__file__).parent.absolute()
CHROMA_DATA_DIR = PROJECT_FOLDER / "chroma_data"
COLLECTION_NAME = "finance_handbook"
TOP_K = 5  # how many passages a search returns, best first
RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")  # a rule ID such as FIN-001 or AUTO-001


def _fix_windows_stream_limit():
    """Raise the Windows C runtime's open-file limit, which Chroma can exceed."""
    if platform.system() != "Windows":
        return
    try:
        if ctypes.cdll.msvcrt._getmaxstdio() < 2048:
            ctypes.cdll.msvcrt._setmaxstdio(2048)
    except Exception:
        pass


def open_collection():
    """Given: the Chroma collection that build_index.py filled (one passage per rule, cosine distance)."""
    _fix_windows_stream_limit()
    if not CHROMA_DATA_DIR.exists():
        raise FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")
    client = chromadb.PersistentClient(path=str(CHROMA_DATA_DIR),
                                       settings=chromadb.Settings(anonymized_telemetry=False))
    return client.get_collection(name=COLLECTION_NAME)


def embed_question(question: str) -> List[float]:
    """Given: the question as a vector, made by the same embedding model as the passages.

    One types.Content per text, and the task type RETRIEVAL_QUERY (the passages used RETRIEVAL_DOCUMENT).
    """
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    result = client.models.embed_content(
        model="gemini-embedding-2",
        contents=types.Content(parts=[types.Part(text=question)]),
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return result.embeddings[0].values


def search(question: str) -> List[dict]:
    """Return the TOP_K handbook passages closest to the question, best first.

    Use embed_question() and open_collection(), then the collection's query(). Each passage is a dict
    with rule_id, title, text and source (from the passage's metadata), and score: how close it is,
    from 0 to 1, which is 1 minus the cosine distance Chroma returns.
    """
    # Step 7: Embed the question as a vector
    query_embedding = embed_question(question)
    
    # Step 8: Open the ChromaDB collection (let errors propagate)
    collection = open_collection()
    
    # Step 9: Query for the nearest passages
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=TOP_K
    )
    
    # Step 10-12: Build passage dicts with scores
    passages = []
    for i in range(len(results["ids"][0])):
        # Extract data for this result
        rule_id = results["ids"][0][i]
        distance = results["distances"][0][i]
        metadata = results["metadatas"][0][i]
        
        # Step 11: Calculate score from distance (1 - distance, clamped to [0, 1])
        score = 1 - distance
        score = max(0, min(1, score))
        
        # Step 12: Create passage dict with all fields
        passage = {
            "rule_id": rule_id,
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        }
        passages.append(passage)
    
    # Step 13: Return the passages (already in best-first order)
    return passages


def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """The rule IDs the reply mentions that the search actually found, in the order the reply first names them.

    A rule ID the search didn't find (for example a made-up FIN-099) is never in the list, so the desk
    never shows it as a source.
    """
    # Step 14: Find all rule IDs mentioned in the reply
    mentioned_ids = RULE_ID.findall(reply)
    
    # Step 15: Create a set of valid rule IDs from passages
    valid_ids = {p["rule_id"] for p in passages}
    
    # Step 16: Filter and deduplicate the mentioned IDs
    found = []
    seen = set()
    for rule_id in mentioned_ids:
        if rule_id in valid_ids and rule_id not in seen:
            found.append(rule_id)
            seen.add(rule_id)
    
    # Step 17: Return the filtered list
    return found
