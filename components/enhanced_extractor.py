"""
enhanced_extractor.py
Enhanced extraction pipeline combining OCR, regex, spaCy NER, and LLM parsing.
"""
import re
import subprocess
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

# Third-party imports with error handling
try:
    import spacy
    import pytesseract
    import cv2
    import numpy as np
    import PyPDF2
    import docx2txt
except ImportError as e:
    print(f"⚠️ Missing required dependency: {e}")
    print("Please run: python setup_enhanced.py")

from components.parser import parse_docx
from llm_wrapper import run_phi3_prompt

# Constants
SUPPORTED_IMAGE_FORMATS = {'.png', '.jpg', '.jpeg', '.tiff', '.bmp'}
SUPPORTED_DOCUMENT_FORMATS = {'.docx', '.pdf'}
MAX_TEXT_LENGTH = 3000
MAX_ENTITIES_DISPLAY = 5

# Load spaCy model for NER
def load_spacy_model() -> Optional[Any]:
    """Load spaCy model with error handling and auto-installation."""
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        print("⚠️ spaCy model not found. Installing...")
        try:
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], 
                         check=True, capture_output=True)
            return spacy.load("en_core_web_sm")
        except (subprocess.CalledProcessError, OSError) as e:
            print(f"❌ Failed to install spaCy model: {e}")
            return None

nlp = load_spacy_model()

class EnhancedExtractor:
    """Enhanced extraction pipeline combining multiple techniques."""
    
    def __init__(self):
        """Initialize the enhanced extractor with regex patterns."""
        # Pre-compiled regex patterns for common entities
        self.patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'),
            'date': re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b'),
            'url': re.compile(r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?'),
            'currency': re.compile(r'\$\d+(?:,\d{3})*(?:\.\d{2})?'),
            'percentage': re.compile(r'\d+(?:\.\d+)?%'),
        }
    
    def extract_with_ocr(self, file_path: str) -> Optional[str]:
        """
        Extract text using OCR for images and scanned documents.
        
        Args:
            file_path (str): Path to the image file
            
        Returns:
            Optional[str]: Extracted text or None if failed
        """
        try:
            # Read image
            image = cv2.imread(file_path)
            if image is None:
                print(f"⚠️ Could not read image: {file_path}")
                return None
            
            # Preprocess image for better OCR
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            # Apply thresholding to get binary image
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(binary)
            return text.strip() if text else None
            
        except Exception as e:
            print(f"⚠️ OCR extraction failed: {e}")
            return None
    
    def extract_from_pdf(self, file_path: str) -> Optional[str]:
        """
        Extract text from PDF files.
        
        Args:
            file_path (str): Path to the PDF file
            
        Returns:
            Optional[str]: Extracted text or None if failed
        """
        try:
            text_parts = []
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            
            return "\n".join(text_parts).strip() if text_parts else None
            
        except Exception as e:
            print(f"⚠️ PDF extraction failed: {e}")
            return None
    
    def extract_with_regex(self, text: str) -> Dict[str, List[str]]:
        """
        Extract structured information using regex patterns.
        
        Args:
            text (str): Text to analyze
            
        Returns:
            Dict[str, List[str]]: Dictionary of entity types and their values
        """
        extracted = {}
        
        for entity_type, pattern in self.patterns.items():
            matches = pattern.findall(text)
            if matches:
                # Remove duplicates while preserving order
                unique_matches = list(dict.fromkeys(matches))
                extracted[entity_type] = unique_matches
        
        return extracted
    
    def extract_with_spacy(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities using spaCy NER.
        
        Args:
            text (str): Text to analyze
            
        Returns:
            Dict[str, List[str]]: Dictionary of entity types and their values
        """
        if nlp is None:
            print("⚠️ spaCy model not available, skipping NER extraction")
            return {}
        
        doc = nlp(text)
        entities = {}
        
        for ent in doc.ents:
            entity_type = ent.label_.lower()
            if entity_type not in entities:
                entities[entity_type] = []
            
            # Clean and add entity
            clean_entity = ent.text.strip()
            if clean_entity and clean_entity not in entities[entity_type]:
                entities[entity_type].append(clean_entity)
        
        return entities
    
    def extract_text_from_file(self, file_path: str) -> Optional[str]:
        """
        Extract text from various file formats.
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            Optional[str]: Extracted text or None if failed
        """
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        if suffix == '.docx':
            # Try enhanced docx extraction first
            try:
                text = docx2txt.process(file_path)
                if text.strip():
                    return text.strip()
            except Exception as e:
                print(f"⚠️ Enhanced docx extraction failed: {e}")
            
            # Fallback to original parser
            return parse_docx(file_path)
        
        elif suffix == '.pdf':
            return self.extract_from_pdf(file_path)
        
        elif suffix in SUPPORTED_IMAGE_FORMATS:
            return self.extract_with_ocr(file_path)
        
        else:
            print(f"⚠️ Unsupported file format: {suffix}")
            print(f"Supported formats: {SUPPORTED_DOCUMENT_FORMATS | SUPPORTED_IMAGE_FORMATS}")
            return None
    
    def _format_entity_summary(self, entities: Dict[str, List[str]]) -> str:
        """Format entity data for prompt summary."""
        summary = ""
        for entity_type, values in entities.items():
            if values:
                display_values = values[:MAX_ENTITIES_DISPLAY]
                summary += f"- {entity_type}: {', '.join(display_values)}\n"
        return summary
    
    def create_enhanced_prompt(self, text: str, regex_data: Dict, spacy_data: Dict) -> str:
        """
        Create an enhanced prompt combining extracted data.
        
        Args:
            text (str): Document text
            regex_data (Dict): Regex extraction results
            spacy_data (Dict): spaCy NER results
            
        Returns:
            str: Formatted prompt for LLM
        """
        prompt_template = """
You are an advanced document analysis agent. Analyze the document and extract structured information.

DOCUMENT TEXT:
{text}

PRE-EXTRACTED ENTITIES:
Regex Extractions:
{regex_summary}

Named Entities (spaCy):
{spacy_summary}

TASK:
1. Review the pre-extracted entities above
2. Extract any additional structured fields from the document text
3. Combine and validate all extracted information
4. Return a clean JSON object with all identified fields

IMPORTANT:
- Use the pre-extracted entities as a starting point
- Add any missing fields you find in the text
- Ensure all values are properly cleaned and formatted
- Return only valid JSON with no additional text

JSON OUTPUT:
"""
        
        # Format entity summaries
        regex_summary = self._format_entity_summary(regex_data)
        spacy_summary = self._format_entity_summary(spacy_data)
        
        return prompt_template.format(
            text=text[:MAX_TEXT_LENGTH],  # Limit text length
            regex_summary=regex_summary,
            spacy_summary=spacy_summary
        )
    
    def extract_enhanced(self, file_path: str) -> Tuple[Optional[str], Dict[str, Any]]:
        """
        Enhanced extraction pipeline combining OCR, regex, spaCy, and LLM.
        
        Args:
            file_path (str): Path to the document file
            
        Returns:
            Tuple of (LLM output, extraction metadata)
        """
        try:
            # Step 1: Extract text from file
            text = self.extract_text_from_file(file_path)
            if not text:
                return None, {}
            
            print(f"📄 Extracted {len(text)} characters from document")
            
            # Step 2: Extract with regex
            regex_data = self.extract_with_regex(text)
            regex_count = sum(len(v) for v in regex_data.values())
            print(f"🔍 Regex extracted: {regex_count} entities")
            
            # Step 3: Extract with spaCy
            spacy_data = self.extract_with_spacy(text)
            spacy_count = sum(len(v) for v in spacy_data.values())
            print(f"🧠 spaCy extracted: {spacy_count} entities")
            
            # Step 4: Create enhanced prompt
            enhanced_prompt = self.create_enhanced_prompt(text, regex_data, spacy_data)
            
            # Step 5: Run LLM with enhanced prompt
            llm_output = run_phi3_prompt(enhanced_prompt)
            
            # Step 6: Prepare metadata
            metadata = {
                'text_length': len(text),
                'regex_entities': regex_data,
                'spacy_entities': spacy_data,
                'total_regex_entities': regex_count,
                'total_spacy_entities': spacy_count
            }
            
            return llm_output, metadata
            
        except Exception as e:
            print(f"⚠️ Enhanced extraction failed: {e}")
            return None, {}

def extract_from_docx_enhanced(file_path: str, prompt_template_path: str = None) -> Tuple[Optional[str], Dict[str, Any]]:
    """
    Enhanced extraction function that combines multiple techniques.
    
    Args:
        file_path (str): Path to the document file
        prompt_template_path (str): Optional custom prompt template (not used in enhanced mode)
    
    Returns:
        Tuple of (LLM output, extraction metadata)
    """
    extractor = EnhancedExtractor()
    return extractor.extract_enhanced(file_path) 