# === Modules ===
from docling.chunking import HybridChunker
from docling_core.types.doc import DoclingDocument

from retrievix.core.logging import get_logger


# === Logging Setup ===
logger = get_logger(__name__)

# === Document Chunking ===
def chunk_document(document: DoclingDocument) -> list:
    """
    Split a structured document into context-aware chunks.
    """

    ## === Initialize the hybrid chunker. ===
    chunker = HybridChunker()

    ## === Generate chunks from the structured document. ===
    chunks = list(chunker.chunk(document))

    logger.info("Generated %d document chunks.", len(chunks))

    return chunks