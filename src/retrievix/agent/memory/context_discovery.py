# === Modules ===
import re
from uuid import UUID

from retrievix.agent.schemas import ContextNode


# === Constants ===
STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "what", "how", "why", "when", "where",
    "about", "for", "from", "with", "and", "or",
    "it", "its", "this", "that", "these", "those",
    "can", "could", "would", "should", "do", "does"
}

# === Text Processing Helper Function ===
def extract_keywords(text: str) -> set[str]:
    """
    Extracts the keywords from the text.
    """
    ## === Using re to extract ===
    tokens = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    return {
        token
        for token in tokens
        if token not in STOPWORDS and len(token) > 1
    }

# === Context Discovery ===
def discover_candidate_contexts(
        query: str,
        contexts: list[ContextNode],
        active_context_id: None | UUID = None,
        recent_context_ids: None | list[UUID] = None,
        recent_limit: int = 2,
        match_limit: int = 2,
        max_candidates: int = 4
):
    """
    Discovers potentially relevant conversation contexts.

    Excludes the active context, prioritizes recent contexts, and supplements them with contexts selected through keyword overlap between the query,
    context topics, and summaries.

    Args:
        query: Latest user query used to discover relevant contexts.
        contexts: Available conversation contexts to search.
        active_context_id: ID of the currently active context to exclude.
        recent_context_ids: Context IDs ordered from most recent to oldest.
        recent_limit: Maximum number of recent contexts to include.
        match_limit: Maximum number of additional keyword-matched contexts.
        max_candidates: Maximum number of candidates to return.
    """
    ## === Vaidation ===
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if recent_limit < 0 or match_limit < 0 or max_candidates <= 0:
        raise ValueError("Invalide Candidate limits.")

    recent_context_ids = recent_context_ids or []

    ## === Exclude the active context ===
    available_context: list[ContextNode] | None = [
        context
        for context in contexts
        if context.context_id != active_context_id
    ]

    context_lookup = {
        context.context_id: context
        for context in available_context
    }

    candidates = []
    selected_ids: set = set()

    ## === Recent Context ===
    for context_id in recent_context_ids[:recent_limit]:

        context = context_lookup.get(context_id)

        if context is None or context_id in selected_ids:
            continue

        candidates.append(context)
        selected_ids.add(context_id)

    ## === Keyword matching ===
    query_keywords = extract_keywords(query)

    scored_contexts = []

    for context in available_context:

        if context.context_id in selected_ids:
            continue

        context_text = f"{context.topic} {context.summary}"
        context_keywords = extract_keywords(context_text)

        overlap = query_keywords.intersection(context_keywords)

        if overlap:
            score = len(overlap) / len(query_keywords)
            scored_contexts.append((score, context))

    scored_contexts.sort(
        key = lambda x: x[0],
        reverse = True
    )

    ## === Add Keyword Matches ===
    for _, context in scored_contexts[:match_limit]:

        if context.context_id in selected_ids:
            continue

        candidates.append(context)
        selected_ids.add(context.context_id)

    return candidates[:max_candidates]