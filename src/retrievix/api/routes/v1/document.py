# === Modules ===
from uuid import UUID

from fastapi import APIRouter, File, HTTPException, Request, UploadFile, status

from retrievix.api.schemas.document import DocumentsResponse, DocumentUploadResponse
from retrievix.api.services.document import DocumentInputError, UserNotFoundError


# === Router ===
router = APIRouter(tags = ["Documents"])

# === List User Documents ===
@router.get("/users/{user_id}/documents", response_model=DocumentsResponse)
async def list_documents(
    user_id: UUID,
    request: Request
) -> DocumentsResponse:
    """
    Retrieves all documents associated with a user.
    """
    try:
        ## === Retrieve User Documents ===
        return await request.app.state.document_service.list_documents(user_id)

    ## === Handle Missing User ===
    except UserNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

# === Upload User Document ===
@router.post(
    "/users/{user_id}/documents",
    response_model = DocumentUploadResponse,
    status_code = status.HTTP_201_CREATED,
)
async def upload_document(
    user_id: UUID, request: Request, file: UploadFile = File(...)
) -> DocumentUploadResponse:
    """
    Uploads a document and associates it with a user.
    """
    try:
        ## === Process Document Upload ===
        return await request.app.state.document_service.upload_document(user_id, file)

    ## === Handle Missing User ===
    except UserNotFoundError as error:
        raise HTTPException(status_code = 404, detail = str(error)) from error

    ## === Handle Invalid Document Input ===
    except DocumentInputError as error:
        raise HTTPException(status_code = 422, detail = str(error)) from error

    ## === Close Uploaded File ===
    finally:
        await file.close()