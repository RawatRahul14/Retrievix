# === Modules ===
from pathlib import Path
from functools import lru_cache

from huggingface_hub import snapshot_download
from sentence_transformers import SentenceTransformer

from retrievix.core.logging import get_logger


# === Logging Setup ===
logger = get_logger(__name__)

# === Model Configuration ===
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "models" / "embeddings" / "bge-small-en-v1.5"
MODEL_ID = "BAAI/bge-small-en-v1.5"

# === Query Instruction ===
QUERY_INSTRUCTION = ("Represent this sentence for searching relevant passages: ")

# === Model Initialization ===
@lru_cache(maxsize = 1)
def get_embedding_model() -> SentenceTransformer:
    """
    Load the embedding model from the local project directory.
    Download it if it doesn't exist.
    """
    ## === Check Model Availability ===
    if not MODEL_PATH.exists():

        logger.info(f"Embedding model not found. Downloading {MODEL_ID}...")

        MODEL_PATH.parent.mkdir(
            parents = True,
            exist_ok = True
        )

        snapshot_download(
            repo_id = MODEL_ID,
            local_dir = MODEL_PATH
        )

        logger.info("Embedding model downloaded successfully.")

    else:
        logger.info(f"Loading existing embedding model from {MODEL_PATH}...")

    ## === Loading the embedding model ===
    model = SentenceTransformer(
        str(MODEL_PATH),
        local_files_only = True
    )

    return model

# === Embedding Generation ===
def embed_texts(
        texts: list[str]
) -> list[list[float]]:
    ## === If there's no doc for query ===
    if not texts:
        raise ValueError("Texts list cannot be empty.")

    ## === If any chunk is empty ===
    if any(not text.strip() for text in texts):
        raise ValueError("Texts cannot contain empty strings.")

    ## === Loading the model ===
    model = get_embedding_model()

    ## === Apply the embeddings ===
    embeddings = model.encode(
        texts,
        batch_size = 32,
        show_progress_bar = False,
        normalize_embeddings = True
    )

    return embeddings.tolist()

# === Embedding Query ===
def embed_query(
        query: str
) -> list[float]:
    """
    Special instruction for query processing.
    """

    ## === If the string is empty ===
    if not query.strip():
        raise ValueError("Query is empty.")

    ## === Loading the model ===
    model = get_embedding_model()

    ## === Apply the embeddings ===
    embedding = model.encode(
        QUERY_INSTRUCTION + query.strip(),
        normalize_embeddings = True
    )

    return embedding.tolist()