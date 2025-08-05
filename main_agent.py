"""
main_agent.py
Entry point for the document-to-sheet agent. Handles user input, extraction, validation, and writing output.
Supports both basic and enhanced extraction modes.
"""
import os
import sys
from pathlib import Path
from typing import Optional

from components.extractor import extract_from_docx
from components.enhanced_extractor import extract_from_docx_enhanced
from components.validator import validate_and_parse_json
from components.writer import write_to_csv

# Constants
SUPPORTED_FORMATS = {'.docx', '.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp'}
DEFAULT_PROMPT_PATH = "prompts/generic_extraction.txt"

def validate_file_path(file_path: str) -> bool:
    """
    Validate that the file exists and is a supported format.
    
    Args:
        file_path (str): Path to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not file_path or not file_path.strip():
        return False
    
    path = Path(file_path)
    if not path.exists():
        return False
    
    return path.suffix.lower() in SUPPORTED_FORMATS

def get_extraction_mode() -> str:
    """
    Get user preference for extraction mode.
    
    Returns:
        str: 'basic' or 'enhanced'
    """
    print("\n🔧 Choose extraction mode:")
    print("1. Basic (LLM only) - Faster, good for clean documents")
    print("2. Enhanced (OCR + Regex + spaCy + LLM) - More accurate, handles various formats")
    
    while True:
        choice = input("\nEnter choice (1 or 2): ").strip()
        if choice == "1":
            return "basic"
        elif choice == "2":
            return "enhanced"
        else:
            print("⚠️ Please enter 1 or 2")

def process_basic_extraction(file_path: str) -> Optional[str]:
    """
    Process document using basic extraction mode.
    
    Args:
        file_path (str): Path to the document
        
    Returns:
        Optional[str]: LLM output or None if failed
    """
    if not os.path.exists(DEFAULT_PROMPT_PATH):
        print(f"⚠️ Prompt template not found: {DEFAULT_PROMPT_PATH}")
        return None
    
    return extract_from_docx(file_path, DEFAULT_PROMPT_PATH)

def process_enhanced_extraction(file_path: str) -> tuple[Optional[str], dict]:
    """
    Process document using enhanced extraction mode.
    
    Args:
        file_path (str): Path to the document
        
    Returns:
        tuple: (LLM output, metadata) or (None, {}) if failed
    """
    return extract_from_docx_enhanced(file_path)

def display_extraction_summary(metadata: dict) -> None:
    """
    Display extraction summary information.
    
    Args:
        metadata (dict): Extraction metadata
    """
    if metadata:
        print(f"\n📊 Extraction Summary:")
        print(f"   Text length: {metadata.get('text_length', 0)} characters")
        print(f"   Regex entities: {metadata.get('total_regex_entities', 0)}")
        print(f"   spaCy entities: {metadata.get('total_spacy_entities', 0)}")

def main() -> None:
    """Main function to run the document extraction agent."""
    try:
        print("🚀 Document-to-Sheet Agent")
        print("=" * 40)
        
        # Get and validate file path
        while True:
            file_path = input("\U0001F4C4 Enter the full path to the document file: ").strip()
            if validate_file_path(file_path):
                break
            print("⚠️ Invalid file path or unsupported format.")
            print(f"Supported formats: {', '.join(sorted(SUPPORTED_FORMATS))}")
        
        # Get extraction mode
        mode = get_extraction_mode()
        
        print(f"\n\U0001F916 Processing: {os.path.basename(file_path)}")
        print(f"Mode: {'Enhanced' if mode == 'enhanced' else 'Basic'}")
        
        # Extract data based on mode
        if mode == "enhanced":
            raw_output, metadata = process_enhanced_extraction(file_path)
            display_extraction_summary(metadata)
        else:
            raw_output = process_basic_extraction(file_path)
            metadata = {}
        
        if not raw_output:
            print("⚠️ No output received from extraction.")
            return
            
        print(f"\n\U0001F9E0 LLM raw output:\n{raw_output}")
        
        # Parse and validate
        parsed = validate_and_parse_json(raw_output)
        print(f"\n\u2705 Parsed output: {parsed}")
        
        if parsed:
            # Add metadata to output if available
            if metadata:
                parsed['_extraction_metadata'] = {
                    'mode': mode,
                    'text_length': metadata.get('text_length'),
                    'total_entities': metadata.get('total_regex_entities', 0) + metadata.get('total_spacy_entities', 0)
                }
            
            output_path = write_to_csv(parsed)
            if output_path:
                print(f"\n\U0001F4DD Output saved to: {output_path}")
            else:
                print("\n⚠️ Failed to save output.")
        else:
            print("\n⚠️ No valid data extracted.")
            
    except KeyboardInterrupt:
        print("\n\n⚠️ Operation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n⚠️ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
