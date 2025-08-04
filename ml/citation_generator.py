import re
from typing import List, Dict
from datetime import datetime

class CitationGenerator:
    def __init__(self):
        self.apa_template = "{author}. ({year}). {title}. {publisher}."
        self.mla_template = "{author}. \"{title}.\" {publisher}, {year}."
    
    def generate_citations(self, relevant_chunks: List[Dict], style: str = "APA") -> List[Dict]:
        """Generate citations for relevant chunks"""
        citations = []
        
        for chunk_info in relevant_chunks:
            metadata = chunk_info.get('metadata', {})
            citation = self._generate_citation(metadata, style)
            
            citations.append({
                'chunk': chunk_info['chunk'],
                'citation': citation,
                'style': style,
                'metadata': metadata
            })
        
        return citations
    
    def _generate_citation(self, metadata: Dict, style: str) -> str:
        """Generate citation for a single source"""
        try:
            # Extract metadata fields
            author = metadata.get('author', 'Unknown Author')
            title = metadata.get('title', 'Unknown Title')
            year = self._extract_year(metadata)
            publisher = self._extract_publisher(metadata)
            
            # Clean and format fields
            author = self._clean_author(author)
            title = self._clean_title(title)
            
            if style.upper() == "APA":
                return self._format_apa_citation(author, title, year, publisher)
            elif style.upper() == "MLA":
                return self._format_mla_citation(author, title, year, publisher)
            else:
                return self._format_apa_citation(author, title, year, publisher)  # Default to APA
        
        except Exception as e:
            return f"Citation unavailable: {str(e)}"
    
    def _extract_year(self, metadata: Dict) -> str:
        """Extract year from metadata"""
        # Try different date fields
        creation_date = metadata.get('creation_date', '')
        modification_date = metadata.get('modification_date', '')
        
        # Extract year from date strings
        year_pattern = r'(\d{4})'
        
        # Try creation date first
        if creation_date:
            match = re.search(year_pattern, creation_date)
            if match:
                return match.group(1)
        
        # Try modification date
        if modification_date:
            match = re.search(year_pattern, modification_date)
            if match:
                return match.group(1)
        
        # Default to current year
        return str(datetime.now().year)
    
    def _extract_publisher(self, metadata: Dict) -> str:
        """Extract publisher information"""
        publisher = metadata.get('producer', '')
        creator = metadata.get('creator', '')
        
        if publisher:
            return publisher
        elif creator:
            return creator
        else:
            return 'Unknown Publisher'
    
    def _clean_author(self, author: str) -> str:
        """Clean and format author name"""
        if not author or author == 'Unknown Author':
            return 'Unknown Author'
        
        # Remove extra whitespace
        author = re.sub(r'\s+', ' ', author.strip())
        
        # Handle multiple authors
        if ';' in author:
            authors = [a.strip() for a in author.split(';')]
            if len(authors) <= 3:
                return '; '.join(authors)
            else:
                return f"{authors[0]} et al."
        
        return author
    
    def _clean_title(self, title: str) -> str:
        """Clean and format title"""
        if not title or title == 'Unknown Title':
            return 'Unknown Title'
        
        # Remove extra whitespace
        title = re.sub(r'\s+', ' ', title.strip())
        
        # Capitalize first letter of each word (title case)
        title = title.title()
        
        return title
    
    def _format_apa_citation(self, author: str, title: str, year: str, publisher: str) -> str:
        """Format citation in APA style"""
        return f"{author}. ({year}). {title}. {publisher}."
    
    def _format_mla_citation(self, author: str, title: str, year: str, publisher: str) -> str:
        """Format citation in MLA style"""
        return f"{author}. \"{title}.\" {publisher}, {year}."
    
    def generate_bibliography(self, citations: List[Dict], style: str = "APA") -> str:
        """Generate a complete bibliography"""
        if not citations:
            return "No sources available for bibliography."
        
        # Remove duplicates based on metadata
        unique_citations = []
        seen_metadata = set()
        
        for citation in citations:
            metadata_key = f"{citation['metadata'].get('title', '')}_{citation['metadata'].get('author', '')}"
            if metadata_key not in seen_metadata:
                unique_citations.append(citation)
                seen_metadata.add(metadata_key)
        
        # Sort by author name
        unique_citations.sort(key=lambda x: x['metadata'].get('author', ''))
        
        # Format bibliography
        bibliography_lines = [f"Bibliography ({style.upper()} Style):", ""]
        
        for i, citation in enumerate(unique_citations, 1):
            bibliography_lines.append(f"{i}. {citation['citation']}")
        
        return "\n".join(bibliography_lines)
    
    def generate_in_text_citation(self, chunk_info: Dict, style: str = "APA") -> str:
        """Generate in-text citation for a specific chunk"""
        metadata = chunk_info.get('metadata', {})
        author = metadata.get('author', 'Unknown Author')
        year = self._extract_year(metadata)
        
        author = self._clean_author(author)
        
        if style.upper() == "APA":
            return f"({author}, {year})"
        elif style.upper() == "MLA":
            return f"({author} {year})"
        else:
            return f"({author}, {year})"  # Default to APA
    
    def generate_footnote_citation(self, chunk_info: Dict, footnote_number: int) -> str:
        """Generate footnote citation"""
        metadata = chunk_info.get('metadata', {})
        author = metadata.get('author', 'Unknown Author')
        title = metadata.get('title', 'Unknown Title')
        year = self._extract_year(metadata)
        
        author = self._clean_author(author)
        title = self._clean_title(title)
        
        return f"{footnote_number}. {author}, \"{title}\" ({year})."
    
    def validate_citation(self, citation: str) -> Dict:
        """Validate a citation for completeness"""
        validation = {
            'is_valid': True,
            'missing_fields': [],
            'suggestions': []
        }
        
        # Check for required fields
        if 'Unknown Author' in citation:
            validation['missing_fields'].append('author')
            validation['suggestions'].append('Add author information')
        
        if 'Unknown Title' in citation:
            validation['missing_fields'].append('title')
            validation['suggestions'].append('Add title information')
        
        if 'Unknown Publisher' in citation:
            validation['missing_fields'].append('publisher')
            validation['suggestions'].append('Add publisher information')
        
        if validation['missing_fields']:
            validation['is_valid'] = False
        
        return validation 