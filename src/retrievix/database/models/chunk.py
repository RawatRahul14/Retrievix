# === Modules ===
from sqlalchemy import BigInteger, Text, Integer, ForeignKey, ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import Vector

from retrievix.database.base import Base


# === Chunks Model ===
class Chunk(Base):
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key = True,
        autoincrement = True
    )

    document_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("documents.id", ondelete = "CASCADE"),
        nullable = False
    )

    chunk_index: Mapped[int] = mapped_column(Integer, nullable = False)
    text: Mapped[str] = mapped_column(Text, nullable = False)
    embedding: Mapped[list[float]] = mapped_column(Vector(384), nullable = False)
    page_numbers: Mapped[list[int]] = mapped_column(ARRAY(Integer), nullable = False)