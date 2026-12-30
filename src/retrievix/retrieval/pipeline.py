# === Modules ===
import asyncio

from retrievix.core.logging import get_logger
from retrievix.retrieval.retriever import retrieve_chunks
from retrievix.retrieval.reranker import rerank_chunks
from retrievix.retrieval.context_builder import build_context
from retrievix.retrieval.schemas import RetrievedContext


# === Logging Setup ===
logger = get_logger(__name__)

# === Retrieval Pipeline ===
async def retrieve_context(
        search_query: str,
        top_k:int = 20,
        top_n: int = 5,
        document_id: int | None = None,
        document_ids: list[int] | None = None,
        similarity_threshold: float = 0.6,
        batch_size: int = 4
) -> RetrievedContext:
    """
    Executes the complete retrieval pipeline.
    Performs 3 tasks:
        - Retrieve Chunks based on similarity score.
        - Rerank Chunks based on rank scores.
        - Build a context text for the LLM
    """
    try:

        ## === Validation ===
        if not search_query or not search_query.strip():
            raise ValueError("Search query cannot be empty.")

        ## === Normalising the query ===
        search_query = search_query.strip()

        ## === Retrieving the Chunks based on similarity score ===
        chunks = await retrieve_chunks(
            search_query = search_query,
            top_k = top_k,
            document_id = document_id,
            document_ids = document_ids,
            similarity_threshold = similarity_threshold
        )

        if not chunks:
            logger.warning(f"No relevant chunks found for query: {search_query}")

            return build_context(
                query = search_query,
                chunks = []
            )

        ## === Reranking the chunks ===
        chunks = await asyncio.to_thread(
            rerank_chunks,
            search_query = search_query,
            chunks = chunks,
            batch_size = batch_size
        )

        ## === Builds Context Text for LLM ===
        context = build_context(
                query = search_query,
                chunks = chunks,
                top_n = top_n
            )

        return context

    except Exception as e:
        logger.exception("Error runnning the `retrieve_context` pipeline.")
        raise
