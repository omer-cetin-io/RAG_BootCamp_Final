"""Document loaders for various file formats"""

import logging
from pathlib import Path

from docx import Document
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class DocumentLoader:
    """Load documents from various file formats"""

    @staticmethod
    def load(file_path: str | Path) -> str:
        """Load document content based on file extension"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()

        if extension == ".pdf":
            return DocumentLoader.load_pdf(file_path)
        elif extension == ".txt":
            return DocumentLoader.load_txt(file_path)
        elif extension in [".docx", ".doc"]:
            return DocumentLoader.load_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {extension}")

    @staticmethod
    def load_pdf(file_path: Path) -> str:
        """Load PDF document"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            logger.info(f"Loaded PDF: {file_path.name} ({len(reader.pages)} pages)")
            return text.strip()
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise

    @staticmethod
    def load_txt(file_path: Path) -> str:
        """Load text document"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
            logger.info(f"Loaded TXT: {file_path.name}")
            return text.strip()
        except Exception as e:
            logger.error(f"Error loading TXT {file_path}: {e}")
            raise

    @staticmethod
    def load_docx(file_path: Path) -> str:
        """Load DOCX document"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            logger.info(f"Loaded DOCX: {file_path.name} ({len(doc.paragraphs)} paragraphs)")
            return text.strip()
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise