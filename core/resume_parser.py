import logging
import pdfplumber

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_file) -> str:
    """
    Extracts raw text from an uploaded PDF file stream or file path using pdfplumber.
    Returns the extracted text. Raises ValueError or general Exception on failure.
    """
    text_content = []
    
    try:
        # pdfplumber can open a file-like stream (such as Flask's FileStorage) or a file path
        with pdfplumber.open(pdf_file) as pdf:
            if not pdf.pages:
                raise ValueError("The uploaded PDF has no pages.")
                
            for page_num, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
                else:
                    logger.warning(f"Could not extract text from page {page_num}.")
        
        full_text = "\n".join(text_content).strip()
        if not full_text:
            raise ValueError("No text could be extracted from the PDF. It might be scanned or image-only.")
            
        return full_text
        
    except Exception as e:
        logger.error(f"Error parsing PDF resume: {str(e)}")
        raise e
