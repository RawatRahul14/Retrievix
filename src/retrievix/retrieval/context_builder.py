# === Modules ===
from retrievix.retrieval.schemas import RetrievedContext, RetrievalResult


# === Context Builder ===
def build_context(
        query: str,
        chunks: list[RetrievalResult],
        top_n: int = 5
) -> RetrievedContext:
    """
    Builds the context text for the generation model
    """
    ## === Validation ===
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_n <= 0:
        raise ValueError("top_n must be greater than 0.")

    ## === Empty Chunks ===
    if not chunks:
        return RetrievedContext(
            query = query,
            sources = [],
            context_text = ""
        )

    query = query.strip()

    ## === Selecting top-n ===
    selected_chunks = chunks[:top_n]

    ## === Context Formatting ===
    context_text = []

    for i, chunk in enumerate(selected_chunks, start = 1):
        text =f"""
[SOURCE {i}]
Document: {chunk.filename}
Document ID: {chunk.document_id}
Chunk ID: {chunk.id}
Pages: {", ".join(map(str, chunk.page_numbers))}

Context:
{chunk.text}
        """
        context_text.append(text)

    return RetrievedContext(
        query = query.strip(),
        sources = selected_chunks,
        context_text = "\n\n".join(context_text)
    )