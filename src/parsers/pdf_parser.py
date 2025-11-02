import re
from pathlib import Path
from typing import Optional

import pdfplumber
import PyPDF2


class PDFParser:
    
    def __init__(self):
        pass
    
    def extract_text(self, pdf_path: str) -> str:
        pdf_file = Path(pdf_path)
        
        if not pdf_file.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        try:
            text = self._extract_with_pdfplumber(pdf_file)
            if text and len(text.strip()) > 50:
                return text
        except Exception as e:
            print(f"pdfplumber failed: {e}")
        
        try:
            text = self._extract_with_pypdf2(pdf_file)
            if text and len(text.strip()) > 50:
                return text
        except Exception as e:
            print(f"PyPDF2 failed: {e}")
        
        raise ValueError(f"Could not extract text from PDF: {pdf_path}")
    
    def _extract_with_pdfplumber(self, pdf_path: Path) -> str:
        text_parts = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        full_text = "\n\n".join(text_parts)
        return self._clean_text(full_text)
    
    def _extract_with_pypdf2(self, pdf_path: Path) -> str:
        text_parts = []
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        full_text = "\n\n".join(text_parts)
        return self._clean_text(full_text)
    
    def _clean_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
        
        text = text.replace('ﬁ', 'fi')
        text = text.replace('ﬂ', 'fl')
        text = text.replace('\u200b', '')
        
        return text.strip()


def parse_pdf(pdf_path: str) -> str:
    parser = PDFParser()
    return parser.extract_text(pdf_path)
