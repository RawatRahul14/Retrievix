# === Modules ===
import asyncio
from pathlib import Path
import sys

from retrievix.ingestion.pipeline import ingest_document
from retrievix.database.repository import store_document
from retrievix.core.database import connect_database, disconnect_database


# === PDF Configuration ===
PDF_PATH = Path("data/unit-III TRANSACTION.pdf")

# === Main Execution ===
async def main():
    await connect_database()

    try:
        # === Ingestion ===
        records = ingest_document(PDF_PATH)

        print(f"Generated chunks: {len(records)}")

        if not records:
            print("No chunks generated.")
            return

        # === Database Storage ===
        document_id = await store_document(PDF_PATH, records)

        print(f"Document stored successfully. ID: {document_id}")

    finally:
        await disconnect_database()

# === Entry Point ===
if __name__ == "__main__":

    # === Windows Event Loop Configuration ===
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(
            asyncio.WindowsSelectorEventLoopPolicy()
        )

    asyncio.run(main())