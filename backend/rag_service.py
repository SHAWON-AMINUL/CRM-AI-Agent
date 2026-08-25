"""
rag_service.py — Simple, dependency-free RAG (Retrieval-Augmented Generation) module.
Loads company knowledge documents, chunks content, and retrieves relevant snippets based on user queries.
"""

import os
import re

# Base directory for knowledge base documents
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_BASE_DIR = os.path.join(BASE_DIR, "knowledge_base")


def load_knowledge_chunks():
    """Load all text files from knowledge_base directory and split into searchable chunks."""
    chunks = []
    if not os.path.exists(KNOWLEDGE_BASE_DIR):
        return chunks

    for filename in sorted(os.listdir(KNOWLEDGE_BASE_DIR)):
        if filename.endswith(".txt") or filename.endswith(".md"):
            filepath = os.path.join(KNOWLEDGE_BASE_DIR, filename)
            doc_title = os.path.splitext(filename)[0].replace("_", " ").title()

            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().strip()

                if content:
                    chunks.append({
                        "source": doc_title,
                        "filename": filename,
                        "content": content
                    })
            except Exception as e:
                print(f"[RAG WARNING] Failed to read {filename}: {e}")

    return chunks


def search_company_knowledge(query: str, top_k: int = 3) -> str:
    """
    Search company knowledge base for content relevant to the user's query.
    Returns formatted snippets or a fallback if no match is found.
    """
    if not query or not isinstance(query, str):
        return "No knowledge base documents found."

    chunks = load_knowledge_chunks()
    if not chunks:
        return "No knowledge base documents available."

    # Simple keyword & term frequency similarity scoring
    query_words = set(re.findall(r"\w+", query.lower()))
    # Remove common English stop words for better scoring accuracy
    stop_words = {"what", "is", "our", "are", "do", "we", "the", "a", "an", "for", "of", "in", "to", "and", "or", "how", "many", "can", "us", "about"}
    keywords = query_words - stop_words

    if not keywords:
        keywords = query_words

    scored_chunks = []
    for chunk in chunks:
        chunk_text = chunk["content"].lower()
        chunk_words = re.findall(r"\w+", chunk_text)
        
        # Calculate term overlap & frequency
        match_count = sum(1 for kw in keywords if kw in chunk_text)
        total_occurrences = sum(chunk_words.count(kw) for kw in keywords)
        score = match_count * 2 + total_occurrences

        if score > 0:
            scored_chunks.append((score, chunk))

    # Sort chunks by highest score
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    top_matches = scored_chunks[:top_k]

    if not top_matches:
        # Return all general sections if no specific keyword match
        top_matches = [(1, c) for c in chunks[:top_k]]

    # Format result snippets for AI agent context
    snippets = []
    for _, chunk in top_matches:
        snippets.append(f"[{chunk['source']}]\n{chunk['content']}")

    return "\n\n---\n\n".join(snippets)
