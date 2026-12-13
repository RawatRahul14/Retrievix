# === Modules ===
from pathlib import Path
from sentence_transformers import CrossEncoder
from functools import lru_cache
from huggingface_hub import snapshot_download

from retrievix.core.logging import get_logger
from retrievix.retrieval.schemas import RetrievalResult


# === Logging setup ===
logger = get_logger(__name__)

# === Model Config ===
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "models" / "reranker" / "bge-reranker-base"
MODEL_ID = "BAAI/bge-reranker-base"

# === Model ===
@lru_cache(maxsize = 1)
def get_reranker_model() -> CrossEncoder:
    """
    Load the reranker model from the local project directory.
    Download it if it doesn't exist.
    """
    ## === If model doesn't exists ===
    if not MODEL_PATH.exists():

        logger.info(f"Reranker Model not found. Downloading {MODEL_ID}...")

        MODEL_PATH.parent.mkdir(
            parents = True,
            exist_ok = True
        )

        snapshot_download(
            repo_id = MODEL_ID,
            local_dir = MODEL_PATH
        )

        logger.info("Reranker model downloaded successfully.")

    else:

        logger.info(f"Loading existing reranker model from {MODEL_PATH}.")

    ## === Loading Model ===
    model = CrossEncoder(
        str(MODEL_PATH),
        local_files_only = True,
        max_length = 512
    )

    return model

# === Reranking Chunks ===
def rerank_chunks(
        search_query: str,
        chunks: list[RetrievalResult],
        batch_size: int = 4
) -> list[RetrievalResult]:
    """
    Scores the retrieved chunks for re-ranking
    """
    ## === Validaion ===
    if not search_query.strip():
        raise ValueError("Query can not be empty.")

    for chunk in chunks:
        if not chunk.text.strip():
            raise ValueError("Chunk can not be empty.")

    ## === Empty Chunks ===
    if not chunks:
        return []

    if not 0 < batch_size:
        raise ValueError("Batch size can not be less than or equal to 0.")

    ## === Model ===
    model = get_reranker_model()

    query_chunk = [
        [search_query, chunk.text] for chunk in chunks
    ]

    ## === Predicting Scores ===
    scores = model.predict(
        inputs = query_chunk,
        batch_size = batch_size
    )

    ## === Updating the Results ===
    for chunk, score in zip(chunks, scores):
        chunk.reranker_score = float(score)

    chunks.sort(
        key = lambda chunk: chunk.reranker_score,
        reverse = True
    )

    return chunks