import fitz  # PyMuPDF
import re
import os
from typing import List, Dict, Tuple

class PDFParser:
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def parse_pdf(self, filepath: str) -> Tuple[List[str], Dict]:
        """Parse PDF and return chunks and metadata"""
        try:
            doc = fitz.open(filepath)
            text_chunks = []
            metadata = self._extract_metadata(doc)
            
            # Extract text from all pages
            full_text = ""
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                full_text += text + "\n"
            
            # Clean and chunk text
            cleaned_text = self._clean_text(full_text)
            chunks = self._create_chunks(cleaned_text)
            
            doc.close()
            return chunks, metadata
        
        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")
    
    def _extract_metadata(self, doc) -> Dict:
        """Extract metadata from PDF"""
        metadata = {}
        
        try:
            # Get document info
            info = doc.metadata
            metadata['title'] = info.get('title', 'Unknown Title')
            metadata['author'] = info.get('author', 'Unknown Author')
            metadata['subject'] = info.get('subject', '')
            metadata['creator'] = info.get('creator', '')
            metadata['producer'] = info.get('producer', '')
            metadata['creation_date'] = info.get('creationDate', '')
            metadata['modification_date'] = info.get('modDate', '')
            metadata['page_count'] = len(doc)
            
            # Try to extract abstract from first few pages
            abstract = self._extract_abstract(doc)
            metadata['abstract'] = abstract
            
        except Exception as e:
            metadata['error'] = f"Error extracting metadata: {str(e)}"
        
        return metadata
    
    def _extract_abstract(self, doc) -> str:
        """Extract abstract from first few pages"""
        abstract = ""
        try:
            # Look for abstract in first 3 pages
            for page_num in range(min(3, len(doc))):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Look for common abstract patterns
                abstract_patterns = [
                    r'abstract[:\s]*([^.]*\.)',
                    r'Abstract[:\s]*([^.]*\.)',
                    r'ABSTRACT[:\s]*([^.]*\.)'
                ]
                
                for pattern in abstract_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        abstract = match.group(1).strip()
                        break
                
                if abstract:
                    break
                    
        except Exception:
            pass
        
        return abstract
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers and headers/footers
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\{\}]', '', text)
        
        # Normalize spacing around punctuation
        text = re.sub(r'\s+([\.\,\;\:\!\?])', r'\1', text)
        
        return text.strip()
    
    def _create_chunks(self, text: str) -> List[str]:
        """Create overlapping chunks from text"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence ending within the last 100 characters
                search_start = max(start + self.chunk_size - 100, start)
                sentence_end = text.find('.', search_start, end)
                
                if sentence_end != -1:
                    end = sentence_end + 1
                else:
                    # Look for word boundary
                    word_end = text.rfind(' ', start, end)
                    if word_end > start:
                        end = word_end
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.overlap
            if start >= len(text):
                break
        
        return chunks
    
    def get_document_summary(self, filepath: str) -> Dict:
        """Get a quick summary of the PDF document"""
        try:
            doc = fitz.open(filepath)
            metadata = self._extract_metadata(doc)
            
            # Get first page for preview
            first_page = doc.load_page(0)
            preview_text = first_page.get_text()[:500] + "..."
            
            doc.close()
            
            return {
                'metadata': metadata,
                'preview': preview_text,
                'file_size': os.path.getsize(filepath)
            }
        
        except Exception as e:
            raise Exception(f"Error getting document summary: {str(e)}") 