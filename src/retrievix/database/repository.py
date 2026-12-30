# === Modules ===
from pathlib import Path

from retrievix.core.database import pool
from retrievix.ingestion.schemas import ChunkRecord


# === Document Storage ===
async def store_document(
    file_path: Path,
    records: list[ChunkRecord],
    filename: str | None = None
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
                    filename or file_path.name,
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

async def get_documents_by_ids(document_ids: list[int]) -> list[dict]:
    if not document_ids:
        return []

    async with pool.connection() as connection:
        result = await connection.execute(
            """
            SELECT d.id, d.filename, d.file_type, d.created_at, COUNT(c.id)
            FROM documents d LEFT JOIN chunks c ON c.document_id = d.id
            WHERE d.id = ANY(%s::bigint[])
            GROUP BY d.id, d.filename, d.file_type, d.created_at
            ORDER BY d.created_at DESC, d.id DESC
            """,
            (document_ids,)
        )
        rows = await result.fetchall()

    return [
        dict(
            document_id = row[0],
            filename = row[1],
            file_type = row[2],
            created_at = row[3],
            chunk_count = row[4]
        )
        for row in rows
    ]

async def delete_document(document_id: int) -> None:
    async with pool.connection() as connection:
        await connection.execute("DELETE FROM documents WHERE id = %s", (document_id,))