# === Modules ===
from pathlib import Path

from functools import lru_cache

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import DoclingDocument

from retrievix.core.logging import get_logger


# === Logger ===
logger = get_logger(__name__)

# === Doument Convertor ===
@lru_cache(maxsize = 1)
def get_document_converter() -> DocumentConverter:
    """
    Create and reuse a DocumentConverter instance
    """
    ## === Resolve the project path ===
    project_root = Path(__file__).resolve().parents[3]

    artifacts_path = project_root / "models" / "docling"

    ## === Configure the pdf pipeline ===
    pipeline_options = PdfPipelineOptions(
        artifacts_path = artifacts_path
    )

    return DocumentConverter(
        format_options = {
            InputFormat.PDF: PdfFormatOption(
                pipeline_options = pipeline_options
            )
        }
    )

# === Document Parsing ===
def parse_document(file_path: Path) -> DoclingDocument:
    """
    Convert a PDF document into Markdown.
    """

    ## === Validate the document path. ===
    if not file_path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    if not file_path.is_file():
        raise ValueError(f"Expected a file, received: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(f"Unsupported document format: {file_path.suffix}")

    logger.info("Starting document conversion: %s", file_path.name)

    ## === Convert the document. ===
    converter = get_document_converter()
    conversion_result = converter.convert(file_path)

    return conversion_result.document