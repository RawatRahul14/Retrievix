# === Modules ===
from pathlib import Path

from retrievix.core.database import pool
from retrievix.ingestion.schemas import ChunkRecord

# === Document Storage ===
async def store_document(
    file_path: Path,
    records: list[ChunkRecord]
) -> int:
    """
    Store a document and its chunks in PostgreSQL.
    """

    ## === If chunks arent present ===
    if not records:
        raise ValueError("Cannot store a document without chunks.")

    ## === Making Connection ===
    async with pool.connection() as connection:
        async with connection.transaction():

            ## === Document Query ===
            query = """
                INSERT INTO documents (
                    filename,
                    file_type,
                    file_path
                )
                VALUES (%s, %s, %s)
                RETURNING id;
            """

            result = await connection.execute(
                query,
                (
                    file_path.name,
                    file_path.suffix.lstrip(".").lower(),
                    str(file_path.resolve())
                )
            )

            document_id = (await result.fetchone())[0]

            ## === Chunks Query ===
            chunk_query = """
                INSERT INTO chunks (
                    document_id,
                    chunk_index,
                    text,
                    embedding,
                    page_numbers
                )
                VALUES (%s, %s, %s, %s, %s)
            """

            chunk_data = [
                (
                    document_id,
                    record.chunk_index,
                    record.text,
                    record.embedding,
                    record.page_numbers,
                )
                for record in records
            ]

            async with connection.cursor() as cursor:
                await cursor.executemany(chunk_query, chunk_data)

    return document_id