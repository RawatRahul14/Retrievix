# === Modules ===
from sqlalchemy import BigInteger, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from retrievix.database.base import Base

# === Document Model ===
class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key = True,
        autoincrement = True
    )

    filename: Mapped[str] = mapped_column(Text, nullable = False)
    file_type: Mapped[str] = mapped_column(Text, nullable = False)
    file_path: Mapped[str] = mapped_column(Text, nullable = False)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone = True),
        server_default = func.now(),
        nullable = False
    )