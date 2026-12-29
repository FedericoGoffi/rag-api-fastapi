from pathlib import Path

from fastapi import HTTPException
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from pypdf import PdfReader

from app.config import settings

class PDFProcessor:

    def extract_text(self, file_path: Path) -> dict:
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Archivo no encontrado: {file_path.name}",
            )

        try:
            reader = PdfReader(str(file_path))
        except Exception as e:
            raise HTTPException(
                status_code=422,
                detail=f"No se pudo leer el archivo PDF '{file_path.name}': {str(e)}",
            )

        pages_content = []

        for page_num, page in enumerate(reader.pages, start=1):
            raw_text = page.extract_text()
            text = raw_text.strip() if raw_text else ""

            pages_content.append(
                {
                    "page_number": page_num,
                    "content": text,
                    "character_count": len(text),
                }
            )

        extracted_pages = [p for p in pages_content if p["content"]]
        full_text = "\n\n".join(p["content"] for p in extracted_pages)
        total_characters = sum(p["character_count"] for p in pages_content)
        preview = full_text[:500] + "..." if len(full_text) > 500 else full_text

        return {
            "total_pages": len(reader.pages),
            "extracted_pages": len(extracted_pages),
            "total_characters": total_characters,
            "preview": preview,
            "full_text": full_text,
            "pages": pages_content,
        }

    def split_text(self, text: str, filename: str) -> list[Document]:
        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail=f"El texto extraído de '{filename}' está vacío. "
                       f"El PDF puede contener solo imágenes.",
            )

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ".", " ", ""],
        )

        chunks = splitter.create_documents(
            texts=[text],
            metadatas=[{"source": filename}],
        )

        for index, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = index

        return chunks

pdf_processor = PDFProcessor()