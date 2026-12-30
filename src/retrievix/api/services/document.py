# === Modules ===
import asyncio
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import UploadFile

from retrievix.agent.memory.repository import MemoryRepository
from retrievix.api.schemas.document import DocumentResponse, DocumentsResponse, DocumentUploadResponse
from retrievix.core.config import get_settings
from retrievix.core.logging import get_logger
from retrievix.database import repository as documents
from retrievix.ingestion.pipeline import ingest_document


# === Constants and Logger ===
logger = get_logger(__name__)
MAX_PDF_BYTES = 50 * 1024 * 1024

# === Service Exceptions ===
class UserNotFoundError(Exception):
    pass

class DocumentInputError(Exception):
    pass

# === Document Service ===
class DocumentService:
    def __init__(
            self,
            memory: MemoryRepository,
            storage_path: Path | None = None
    ):
        """
        Initializes the document service and its storage configuration.
        """
        self.memory = memory
        self.storage_path = storage_path or get_settings().document_storage_path

    # === User Validation ===
    async def _require_user(self, user_id: UUID) -> None:
        """
        Ensures that the specified user exists.
        """
        ## === Check User Existence ===
        if not await self.memory.user_exists(user_id):
            raise UserNotFoundError("User not found.")

    # === Document Retrieval ===
    async def list_documents(self, user_id: UUID) -> DocumentsResponse:
        """
        Retrieves all documents associated with a user.
        """
        ## === Validate User ===
        await self._require_user(user_id)

        ## === Retrieve Associated Document IDs ===
        ids = await self.memory.get_user_document_ids(user_id)

        ## === Retrieve Document Records ===
        rows = await documents.get_documents_by_ids(ids)

        ## === Construct Documents Response ===
        return DocumentsResponse(documents=[DocumentResponse(user_id=user_id, **row) for row in rows])

    # === Document Upload ===
    async def upload_document(self, user_id: UUID, file: UploadFile) -> DocumentUploadResponse:
        """
        Validates, processes, stores, and associates an uploaded PDF with a user.
        """
        ## === Validate User ===
        await self._require_user(user_id)

        ## === Sanitize Filename ===
        filename = (file.filename or "").replace("\\", "/").split("/")[-1]

        ## === Validate File Type ===
        if not filename.lower().endswith(".pdf"):
            raise DocumentInputError("Only PDF files are supported.")

        ## === Prepare Storage Path ===
        self.storage_path.mkdir(
            parents = True,
            exist_ok = True
        )
        path = self.storage_path / f"{uuid4().hex}.pdf"

        ## === Initialize Upload State ===
        stored_id = None
        keep_file = False

        try:
            ## === Stream and Validate PDF ===
            size = 0
            with path.open("xb") as output:
                while block := await file.read(1024 * 1024):
                    if size == 0 and not block.startswith(b"%PDF-"):
                        raise DocumentInputError("The file is not a valid PDF.")

                    size += len(block)

                    if size > MAX_PDF_BYTES:
                        raise DocumentInputError("PDF exceeds the 50 MB limit.")

                    output.write(block)

            ## === Validate Non-Empty PDF ===
            if not size:
                raise DocumentInputError("The PDF is empty.")

            ## === Extract Document Chunks ===
            records = await asyncio.to_thread(ingest_document, path)

            if not records:
                raise DocumentInputError("No text chunks could be extracted from the PDF.")

            # A database commit may succeed even if its acknowledgement is lost.
            ## === Preserve File During Database Storage ===
            keep_file = True

            try:
                ## === Store Document Records ===
                stored_id = await documents.store_document(path, records, filename = filename)

            except Exception:
                logger.exception("Document storage needs reconciliation: path = %s", path)
                raise

            try:
                ## === Associate Document With User ===
                await self.memory.link_document(user_id, stored_id)

            except Exception:
                # Confirm the link state before compensating for the PostgreSQL write.
                try:
                    ## === Verify Document Association ===
                    linked = stored_id in await self.memory.get_user_document_ids(user_id)

                    ## === Compensate for Failed Association ===
                    if not linked:
                        await documents.delete_document(stored_id)
                        keep_file = False

                except Exception:
                    logger.exception("Document mapping needs reconciliation: document_id = %s", stored_id)
                    raise

                if not linked:
                    raise

            ## === Retrieve Stored Document ===
            rows = await documents.get_documents_by_ids([stored_id])

            if not rows:
                raise RuntimeError("Stored document could not be loaded.")

            ## === Construct Upload Response ===
            return DocumentUploadResponse(document = DocumentResponse(user_id = user_id, **rows[0]))

        finally:
            ## === Clean Up Temporary File ===
            if not keep_file:
                path.unlink(missing_ok = True)