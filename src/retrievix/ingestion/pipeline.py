# === Modules ===
from pathlib import Path

from retrievix.ingestion.parser import parse_document
from retrievix.ingestion.chunker import chunk_document
from retrievix.ingestion.embedder import embed_texts
from retrievix.ingestion.schemas import ChunkRecord

from retrievix.core.logging import get_logger


# === Logging Setup ===
logger = get_logger(__name__)

# === Ingest Document ===
def ingest_document(
        file_path: str | Path
) -> list[ChunkRecord]:
    """
    Parse, chunk, embed, and validate a document.
    """
    try:

        if isinstance(file_path, str):
            file_path = Path(file_path)

        ## === Parse the Document ===
        documents = parse_document(file_path = file_path)

        ## === Chunk the document ===
        chunks = chunk_document(document = documents)

        if not chunks:
            logger.warning(f"No chunks generated for {file_path}")
            return []

        ## === Generate Embeddings ===
        texts = [chunk.text for chunk in chunks]
        embeddings = embed_texts(texts = texts)

        ## === Validated Records ===
        records = []

        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict = True)):
            page_numbers = sorted({
                provenance.page_no
                for item in chunk.meta.doc_items
                for provenance in item.prov
            })

            record = ChunkRecord(
                chunk_index = index,
                text = chunk.text,
                embedding = embedding,
                page_numbers = page_numbers,
                source = chunk.meta.origin.filename
            )

            records.append(record)

        logger.info(f"Ingestion completed: {len(records)} records generated from {file_path}.")

        return records

    except Exception as e:
        logger.exception("Error Running the Pipeline: `ingest_document`.")
        raise