import os
from pypdf import PdfReader
from docx import Document

class DocumentTextExtractor:
    @staticmethod
    def extract_text(file_path: str) -> dict:
        """
        Extracts raw textual content and structural metadata from PDF, DOCX, and TXT files.
        """
        ext = file_path.rsplit('.', 1)[-1].lower() if '.' in file_path else ''
        extracted_text = ""
        page_count = 1
        
        try:
            if ext == 'pdf':
                reader = PdfReader(file_path)
                page_count = len(reader.pages)
                text_parts = []
                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                extracted_text = "\n".join(text_parts).strip()
                
            elif ext in ('docx', 'doc'):
                doc = Document(file_path)
                text_parts = [p.text for p in doc.paragraphs if p.text.strip()]
                for table in doc.tables:
                    for row in table.rows:
                        text_parts.append(" | ".join([cell.text.strip() for cell in row.cells]))
                extracted_text = "\n".join(text_parts).strip()
                page_count = max(1, len(doc.paragraphs) // 25)
                
            elif ext in ('txt', 'rtf'):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    extracted_text = f.read().strip()
                page_count = max(1, len(extracted_text.splitlines()) // 40)
                
            else:
                extracted_text = "Binary or image-based legal record."

            word_count = len(extracted_text.split())
            
            return {
                "text_extracted": bool(extracted_text),
                "content": extracted_text,
                "word_count": word_count,
                "page_count": page_count,
                "character_count": len(extracted_text)
            }
        except Exception as e:
            return {
                "text_extracted": False,
                "content": "",
                "word_count": 0,
                "page_count": 1,
                "error": f"Text extraction error: {str(e)}"
            }
