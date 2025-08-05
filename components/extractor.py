"""
extractor.py
Responsible for extracting structured data from a .docx file using an LLM prompt.
"""
import os
from typing import Optional
from components.parser import parse_docx
from llm_wrapper import run_phi3_prompt

# Constants
DEFAULT_MAX_CHARS = 4000
WORD_BOUNDARY_THRESHOLD = 0.8

# Cache for prompt template to avoid repeated file reads
_prompt_cache = {}

def load_prompt_template(prompt_template_path: str) -> Optional[str]:
    """
    Load and cache prompt template from file.
    
    Args:
        prompt_template_path (str): Path to the prompt template file
        
    Returns:
        Optional[str]: Template content or None if failed
    """
    if prompt_template_path not in _prompt_cache:
        if not os.path.exists(prompt_template_path):
            print(f"⚠️ Prompt template not found: {prompt_template_path}")
            return None
        
        try:
            with open(prompt_template_path, "r", encoding="utf-8") as f:
                _prompt_cache[prompt_template_path] = f.read()
        except Exception as e:
            print(f"⚠️ Error reading prompt template: {e}")
            return None
    
    return _prompt_cache[prompt_template_path]

def truncate_text_at_word_boundary(text: str, max_chars: int) -> str:
    """
    Truncate text at word boundary to avoid cutting words.
    
    Args:
        text (str): Text to truncate
        max_chars (int): Maximum characters
        
    Returns:
        str: Truncated text
    """
    if len(text) <= max_chars:
        return text
    
    # Try to truncate at word boundary
    truncated_text = text[:max_chars]
    last_space = truncated_text.rfind(' ')
    
    # Only use word boundary if it's not too far back
    if last_space > max_chars * WORD_BOUNDARY_THRESHOLD:
        truncated_text = truncated_text[:last_space]
    
    print(f"⚠️ Document truncated from {len(text)} to {len(truncated_text)} characters.")
    return truncated_text

def extract_from_docx(file_path: str, prompt_template_path: str, 
                     max_chars: int = DEFAULT_MAX_CHARS) -> Optional[str]:
    """
    Extracts structured data from a .docx file using a prompt template and LLM.
    
    Args:
        file_path (str): Path to the .docx file.
        prompt_template_path (str): Path to the prompt template file.
        max_chars (int): Maximum characters to include in the prompt.
    
    Returns:
        Optional[str]: Raw output from the LLM, or None if extraction fails.
    """
    try:
        # Parse document
        doc_text = parse_docx(file_path)
        if not doc_text or not doc_text.strip():
            print("⚠️ Document appears to be empty.")
            return None
        
        # Load and cache prompt template
        template = load_prompt_template(prompt_template_path)
        if template is None:
            return None
        
        # Optimize text truncation
        truncated_text = truncate_text_at_word_boundary(doc_text, max_chars)
        
        # Create prompt
        prompt = template.replace("{doc_text}", truncated_text)
        
        # Run LLM
        return run_phi3_prompt(prompt)
        
    except Exception as e:
        print(f"⚠️ Error during extraction: {e}")
        return None