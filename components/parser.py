"""
parser.py
Responsible for parsing .docx files and extracting text content.
"""
from docx import Document
from pathlib import Path
from typing import Optional, List

def extract_paragraph_text(doc: Document) -> List[str]:
    """
    Extract text from document paragraphs.
    
    Args:
        doc (Document): Document object
        
    Returns:
        List[str]: List of non-empty paragraph texts
    """
    paragraphs = []
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:  # Only include non-empty paragraphs
            paragraphs.append(text)
    return paragraphs

def extract_table_text(doc: Document) -> List[str]:
    """
    Extract text from document tables.
    
    Args:
        doc (Document): Document object
        
    Returns:
        List[str]: List of table row texts
    """
    table_texts = []
    
    for table in doc.tables:
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text:
                    row_text.append(cell_text)
            if row_text:
                table_texts.append(" | ".join(row_text))
    
    return table_texts

def parse_docx(file_path: str) -> Optional[str]:
    """
    Parses a .docx file and returns its text content as a single string.
    
    Args:
        file_path (str): Path to the .docx file.
    
    Returns:
        Optional[str]: Concatenated text from all non-empty paragraphs, or None if parsing fails.
    """
    try:
        # Validate file exists and is a .docx file
        path = Path(file_path)
        if not path.exists():
            print(f"⚠️ File not found: {file_path}")
            return None
        
        if path.suffix.lower() != '.docx':
            print(f"⚠️ File is not a .docx file: {file_path}")
            return None
        
        # Open and parse document
        doc = Document(file_path)
        
        # Extract text from paragraphs and tables
        paragraph_texts = extract_paragraph_text(doc)
        table_texts = extract_table_text(doc)
        
        # Combine all text
        all_texts = paragraph_texts + table_texts
        
        if not all_texts:
            print("⚠️ No text content found in document.")
            return None
        
        return "\n".join(all_texts)
        
    except Exception as e:
        print(f"⚠️ Error parsing document: {e}")
        return None