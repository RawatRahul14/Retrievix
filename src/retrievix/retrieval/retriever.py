# === Modules ===
from retrievix.retrieval.schemas import RetrievalResult
from retrievix.ingestion.embedder import embed_query
from retrievix.core.logging import get_logger
from retrievix.core.database import pool

import asyncio


# === Logging Setup ===
logger = get_logger(__name__)

# === Retriever ===
async def retrieve_chunks(
        search_query: str,
        top_k: int = 5,
        document_id: int | None = None,
        document_ids: list[int] | None = None,
        similarity_threshold: float = 0.60
) -> list[RetrievalResult]:
    """
    Retrieves the top-k similar chunks compared to the search_query
    """
    ## === Validations ===
    if not search_query or not search_query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("`top_k` must be greater than 0.")

    if document_id is not None and document_id <= 0:
        raise ValueError("`document_id` must be greater than 0.")

    if not -1.0 <= similarity_threshold <= 1.0:
        raise ValueError("`similarity_threshold` must be between -1.0 and 1.0")

    if document_ids is not None:
        if any(value <= 0 for value in document_ids):
            raise ValueError("Document IDs must be positive.")
        if not document_ids:
            return []

    ## === Query Embedding ===
    query_embedding = await asyncio.to_thread(
        embed_query,
        query = search_query.strip()
    )

    ## === Query ===
    query = """
        SELECT 
            c.id,
            c.document_id,
            d.filename,
            c.chunk_index,
            c.text,
            c.page_numbers,
            1 - (c.embedding <=> %s::vector) AS similarity
        FROM chunks AS c
        JOIN documents AS d
            ON c.document_id = d.id
        WHERE (%s::BIGINT IS NULL OR c.document_id = %s)
            AND (%s::bigint[] IS NULL OR c.document_id = ANY(%s::bigint[]))
            AND 1 - (c.embedding <=> %s::vector) >= %s
        ORDER BY c.embedding <=> %s::vector ASC
        LIMIT %s;
    """

    ## === Mkaing the connection ===
    async with pool.connection() as connection:
        result = await connection.execute(
            query,
            (
                query_embedding,
                document_id,
                document_id,
                document_ids,
                document_ids,
                query_embedding,
                similarity_threshold,
                query_embedding,
                top_k
            )
        )

        ## === Fetching the results ===
        rows = await result.fetchall()

    ## === Storing the results ===
    retrieved_chunks = []

    for row in rows:
        retrieved_chunks.append(
            RetrievalResult(
                id = row[0],
                document_id = row[1],
                filename = row[2],
                chunk_index = row[3],
                text = row[4],
                page_numbers = row[5],
                similarity = row[6]
            )
        )

    return retrieved_chunks