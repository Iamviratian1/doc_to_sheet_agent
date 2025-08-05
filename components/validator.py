"""
validator.py
Responsible for validating and parsing LLM output as JSON.
"""
import json
import re
from typing import Dict, Any, Optional

# Pre-compiled regex patterns for better performance
JSON_PATTERN = re.compile(r'\{[\s\S]*\}')
CODE_BLOCK_PATTERN = re.compile(r'```(?:json)?\s*([\s\S]*?)\s*```')
TRAILING_COMMA_PATTERN = re.compile(r',(\s*[}\]])')
SINGLE_QUOTE_PATTERN = re.compile(r"'([^']*)':")
UNQUOTED_KEY_PATTERN = re.compile(r'(\w+):')

# Key-value extraction patterns
KEY_VALUE_PATTERNS = [
    re.compile(r'(\w+)\s*[:=]\s*([^\n,}]+)'),
    re.compile(r'"([^"]+)"\s*:\s*"([^"]*)"'),
    re.compile(r"'([^']+)'\s*:\s*'([^']*)'")
]

def clean_json_string(text: str) -> str:
    """
    Clean and prepare text for JSON parsing.
    
    Args:
        text (str): Raw text to clean
        
    Returns:
        str: Cleaned text
    """
    # Remove code block markers
    text = CODE_BLOCK_PATTERN.sub(r'\1', text)
    # Remove any leading/trailing whitespace
    return text.strip()

def fix_common_json_issues(json_str: str) -> str:
    """
    Fix common JSON formatting issues.
    
    Args:
        json_str (str): JSON string to fix
        
    Returns:
        str: Fixed JSON string
    """
    # Remove trailing commas before closing braces/brackets
    json_str = TRAILING_COMMA_PATTERN.sub(r'\1', json_str)
    # Fix single quotes to double quotes (common LLM mistake)
    json_str = SINGLE_QUOTE_PATTERN.sub(r'"\1":', json_str)
    # Fix unquoted keys
    json_str = UNQUOTED_KEY_PATTERN.sub(r'"\1":', json_str)
    return json_str

def extract_key_value_pairs(text: str) -> Optional[Dict[str, Any]]:
    """
    Fallback method to extract key-value pairs from text when JSON parsing fails.
    Looks for patterns like "key: value" or "key = value".
    
    Args:
        text (str): Text to extract from
        
    Returns:
        Optional[Dict[str, Any]]: Extracted key-value pairs or None
    """
    result = {}
    
    for pattern in KEY_VALUE_PATTERNS:
        matches = pattern.findall(text, re.IGNORECASE)
        for key, value in matches:
            key = key.strip()
            value = value.strip()
            if key and value:
                result[key] = value
    
    return result if result else None

def validate_and_parse_json(llm_output: str) -> Dict[str, Any]:
    """
    Attempts to extract and parse a JSON object from the LLM output string.
    Uses multiple strategies to handle various LLM output formats.
    
    Args:
        llm_output (str): The raw output from the LLM.
    
    Returns:
        Dict[str, Any]: Parsed JSON object, or empty dict if parsing fails.
    """
    if not llm_output or not llm_output.strip():
        print("⚠️ Empty LLM output received.")
        return {}
    
    try:
        # Strategy 1: Try to parse the entire output as JSON
        try:
            return json.loads(llm_output.strip())
        except json.JSONDecodeError:
            pass
        
        # Strategy 2: Clean and try again
        cleaned = clean_json_string(llm_output)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
        
        # Strategy 3: Find JSON objects in the text
        json_candidates = JSON_PATTERN.findall(cleaned)
        
        for candidate in json_candidates:
            # Try original candidate
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                pass
            
            # Try with common fixes
            try:
                fixed = fix_common_json_issues(candidate)
                return json.loads(fixed)
            except json.JSONDecodeError:
                continue
        
        # Strategy 4: Try to extract key-value pairs manually
        manual_extraction = extract_key_value_pairs(llm_output)
        if manual_extraction:
            return manual_extraction
        
        print("⚠️ No valid JSON object could be parsed from LLM output.")
        return {}
        
    except Exception as e:
        print(f"⚠️ Unexpected error during validation: {e}")
        return {}