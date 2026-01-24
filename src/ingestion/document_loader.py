"""Document loader for various file formats."""

import logging
from pathlib import Path
from typing import Optional
import io

logger = logging.getLogger(__name__)


class DocumentLoader:
    """Loader for PDF, DOCX, HTML, and TXT documents."""
    
    @staticmethod
    def load_pdf(file_path: str) -> Optional[str]:
        """Load text from PDF file."""
        try:
            import PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except ImportError:
            logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
            return None
        except Exception as e:
            logger.error(f"Failed to load PDF: {str(e)}")
            return None
    
    @staticmethod
    def load_docx(file_path: str) -> Optional[str]:
        """Load text from DOCX file."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except ImportError:
            logger.error("python-docx not installed. Install with: pip install python-docx")
            return None
        except Exception as e:
            logger.error(f"Failed to load DOCX: {str(e)}")
            return None
    
    @staticmethod
    def load_html(file_path: str) -> Optional[str]:
        """Load text from HTML file."""
        try:
            from bs4 import BeautifulSoup
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                text = soup.get_text()
                # Clean up whitespace
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                return text.strip()
        except ImportError:
            logger.error("beautifulsoup4 not installed. Install with: pip install beautifulsoup4")
            return None
        except Exception as e:
            logger.error(f"Failed to load HTML: {str(e)}")
            return None
    
    @staticmethod
    def load_txt(file_path: str) -> Optional[str]:
        """Load text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            logger.error(f"Failed to load TXT: {str(e)}")
            return None
    
    @staticmethod
    def load_from_bytes(file_content: bytes, file_type: str) -> Optional[str]:
        """Load text from file content bytes."""
        try:
            file_obj = io.BytesIO(file_content)
            
            if file_type.lower() == 'pdf':
                import PyPDF2
                pdf_reader = PyPDF2.PdfReader(file_obj)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
            
            elif file_type.lower() == 'docx':
                from docx import Document
                doc = Document(file_obj)
                text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
                return text.strip()
            
            elif file_type.lower() in ['html', 'htm']:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(file_content.decode('utf-8'), 'html.parser')
                for script in soup(["script", "style"]):
                    script.decompose()
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                return text.strip()
            
            elif file_type.lower() == 'txt':
                return file_content.decode('utf-8').strip()
            
            else:
                logger.error(f"Unsupported file type: {file_type}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to load from bytes: {str(e)}")
            return None
    
    @classmethod
    def load_document(cls, file_path: str, file_type: str) -> Optional[str]:
        """
        Load document based on file type.
        
        Args:
            file_path: Path to document file
            file_type: File type (pdf, docx, html, txt)
        
        Returns:
            Extracted text or None if error
        """
        file_type_lower = file_type.lower().lstrip('.')
        
        if file_type_lower == 'pdf':
            return cls.load_pdf(file_path)
        elif file_type_lower == 'docx':
            return cls.load_docx(file_path)
        elif file_type_lower in ['html', 'htm']:
            return cls.load_html(file_path)
        elif file_type_lower == 'txt':
            return cls.load_txt(file_path)
        else:
            logger.error(f"Unsupported file type: {file_type}")
            return None

