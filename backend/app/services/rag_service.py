# ============================================================
# FILE:
# backend/app/services/rag_service.py
# ============================================================

import json
import os
from pathlib import Path
from typing import Any

import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATA_DIR = BASE_DIR / "data"

VECTOR_STORE_DIR = DATA_DIR / "vector_store"

VECTOR_STORE_FILE = VECTOR_STORE_DIR / "vectors.npy"

DOCUMENTS_FILE = VECTOR_STORE_DIR / "documents.json"


# Create directory if it doesn't exist
VECTOR_STORE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# EMBEDDING MODEL
# ============================================================

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model = None


def get_embedding_model():
    """
    Load the embedding model only when needed.
    """

    global _model

    if _model is None:

        _model = SentenceTransformer(
            MODEL_NAME
        )

    return _model


# ============================================================
# TEXT CHUNKING
# ============================================================

def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50
) -> list[str]:
    """
    Split text into smaller chunks for RAG.
    """

    if not text:
        return []

    text = text.strip()

    if not text:
        return []

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# ============================================================
# BUILD VECTOR STORE
# ============================================================

def build_vector_store(
    documents: list[Any]
):
    """
    Build a local vector store.

    `documents` can contain:
        - strings
        - dictionaries containing text/content/extracted_text
    """

    if not documents:

        raise ValueError(
            "No documents were provided to build the vector store."
        )

    processed_documents = []

    # --------------------------------------------------------
    # Convert documents into text
    # --------------------------------------------------------

    for document in documents:

        if isinstance(document, str):

            text = document

        elif isinstance(document, dict):

            text = (
                document.get("text")
                or document.get("content")
                or document.get("extracted_text")
                or ""
            )

        else:

            text = str(document)

        if text and text.strip():

            processed_documents.append(
                text.strip()
            )

    if not processed_documents:

        raise ValueError(
            "No valid text was found in the supplied documents."
        )

    # --------------------------------------------------------
    # Chunk documents
    # --------------------------------------------------------

    chunks = []

    for document in processed_documents:

        document_chunks = chunk_text(
            document
        )

        chunks.extend(
            document_chunks
        )

    if not chunks:

        raise ValueError(
            "Could not create text chunks."
        )

    # --------------------------------------------------------
    # Generate embeddings
    # --------------------------------------------------------

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # --------------------------------------------------------
    # Save vectors
    # --------------------------------------------------------

    np.save(
        VECTOR_STORE_FILE,
        embeddings
    )

    # --------------------------------------------------------
    # Save documents
    # --------------------------------------------------------

    with open(
        DOCUMENTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    return {
        "message": "Vector store built successfully.",
        "documents": len(processed_documents),
        "chunks": len(chunks),
        "vector_dimensions": int(
            embeddings.shape[1]
        )
    }


# ============================================================
# CHECK VECTOR STORE
# ============================================================

def vector_store_exists() -> bool:
    """
    Check whether the local vector store exists.
    """

    return (
        VECTOR_STORE_FILE.exists()
        and DOCUMENTS_FILE.exists()
    )


# ============================================================
# LOAD VECTOR STORE
# ============================================================

def load_vector_store():
    """
    Load vectors and documents from disk.
    """

    if not vector_store_exists():

        raise FileNotFoundError(
            "Vector store does not exist. "
            "Build it first."
        )

    vectors = np.load(
        VECTOR_STORE_FILE
    )

    with open(
        DOCUMENTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        documents = json.load(file)

    return vectors, documents


# ============================================================
# SEARCH DOCUMENTS
# ============================================================

def search_documents(
    query: str,
    top_k: int = 5
):
    """
    Search the vector store using semantic similarity.

    This is the function your `rag.py` was previously
    trying to import.
    """

    if not query or not query.strip():

        raise ValueError(
            "Search query cannot be empty."
        )

    # --------------------------------------------------------
    # Load vector store
    # --------------------------------------------------------

    vectors, documents = load_vector_store()

    if len(documents) == 0:

        return []

    # --------------------------------------------------------
    # Generate query embedding
    # --------------------------------------------------------

    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    # --------------------------------------------------------
    # Calculate cosine similarity
    #
    # Because both vectors are normalized,
    # dot product = cosine similarity.
    # --------------------------------------------------------

    scores = np.dot(
        vectors,
        query_embedding
    )

    # --------------------------------------------------------
    # Get top results
    # --------------------------------------------------------

    top_k = max(
        1,
        min(
            top_k,
            len(documents)
        )
    )

    top_indices = np.argsort(
        scores
    )[::-1][:top_k]

    results = []

    for index in top_indices:

        results.append(
            {
                "text": documents[index],
                "score": float(
                    scores[index]
                )
            }
        )

    return results


# ============================================================
# GET CONTEXT
# ============================================================

def get_relevant_context(
    query: str,
    top_k: int = 5
) -> str:
    """
    Return the most relevant documents as one context string.
    """

    results = search_documents(
        query=query,
        top_k=top_k
    )

    if not results:

        return ""

    context_parts = []

    for result in results:

        context_parts.append(
            result["text"]
        )

    return "\n\n".join(
        context_parts
    )


# ============================================================
# SIMPLE RAG SEARCH
# ============================================================

def search(
    query: str,
    top_k: int = 5
):
    """
    Alias for search_documents().
    """

    return search_documents(
        query=query,
        top_k=top_k
    )


# ============================================================
# EXPORTS

# ============================================================
# GENERATE ANSWER
# ============================================================

def generate_answer(
    question: str,
    top_k: int = 5
) -> str:
    """
    Retrieve relevant medical-report context and generate
    an answer using Gemini.
    """

    if not question or not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    # --------------------------------------------------------
    # Retrieve relevant information
    # --------------------------------------------------------

    context = get_relevant_context(
        query=question,
        top_k=top_k
    )

    if not context:

        return (
            "I could not find relevant information "
            "in the uploaded medical reports."
        )

    # --------------------------------------------------------
    # Gemini
    # --------------------------------------------------------

    from google import genai
    from google.genai import types

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:

        raise RuntimeError(
            "GEMINI_API_KEY is not configured."
        )

    client = genai.Client(
        api_key=api_key
    )

    # --------------------------------------------------------
    # Prompt
    # --------------------------------------------------------

    system_prompt = """
You are a medical-report assistant.

Answer the user's question using ONLY the
information retrieved from the uploaded medical reports.

Rules:

1. Do not invent medical information.
2. Do not make a diagnosis.
3. Do not prescribe medicines.
4. If the answer is not present in the provided
   report context, clearly say that it was not found.
5. Explain the information clearly and simply.
6. When discussing medicines, use the exact medicine
   information available in the report.
7. Do not confuse patient information with general
   medical knowledge.
"""

    user_prompt = f"""
MEDICAL REPORT CONTEXT:

{context}

-----------------------------------

USER QUESTION:

{question}

-----------------------------------

Answer the question using the medical report context.
"""

    # --------------------------------------------------------
    # Generate response
    # --------------------------------------------------------

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt
        )
    )

    if not response.text:

        return (
            "The AI model did not return an answer."
        )

    return response.text

__all__ = [
    "build_vector_store",
    "vector_store_exists",
    "load_vector_store",
    "search_documents",
    "get_relevant_context",
    "generate_answer",
    "search"
]