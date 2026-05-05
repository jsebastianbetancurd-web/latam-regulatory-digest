import pdfplumber
from loguru import logger
from typing import Optional

def extract_text_from_pdf(pdf_path: str) -> Optional[str]:
    """
    Extracts structured text from a PDF file using pdfplumber.
    This preserves the layout and tabular data better than basic extractors.
    
    Args:
        pdf_path: Path to the local PDF file.
        
    Returns:
        The extracted text as a single string, or None if extraction fails.
    """
    try:
        logger.debug(f"Extracting text from PDF: {pdf_path}")
        text_content = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(f"--- Page {i+1} ---\n{page_text}")
        
        full_text = "\n\n".join(text_content)
        
        if not full_text:
            logger.warning(f"No text extracted from {pdf_path}. It might be scanned/image-only.")
        
        return full_text
        
    except Exception as e:
        logger.error(f"Failed to parse PDF {pdf_path}: {e}")
        return None
