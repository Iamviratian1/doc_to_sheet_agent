"""
writer.py
Responsible for writing extracted data to a CSV file in the output directory.
"""
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

# Constants
DEFAULT_OUTPUT_DIR = "data/output/"
CSV_ENCODING = 'utf-8'
TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
OUTPUT_FILENAME_PREFIX = "output_"

def validate_data_dict(data_dict: Dict[str, Any]) -> bool:
    """
    Validate that the data dictionary is not empty and contains valid data.
    
    Args:
        data_dict (Dict[str, Any]): Data dictionary to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not data_dict:
        return False
    
    # Check if at least one value is not empty
    return any(str(value).strip() for value in data_dict.values())

def clean_data_values(data_dict: Dict[str, Any]) -> Dict[str, str]:
    """
    Clean and prepare data values for CSV writing.
    
    Args:
        data_dict (Dict[str, Any]): Raw data dictionary
        
    Returns:
        Dict[str, str]: Cleaned data dictionary
    """
    cleaned_data = {}
    
    for key, value in data_dict.items():
        # Convert all values to strings and clean them
        cleaned_value = str(value).strip() if value is not None else ""
        if cleaned_value:  # Only include non-empty values
            cleaned_data[key] = cleaned_value
    
    return cleaned_data

def create_output_filename() -> str:
    """
    Create a timestamped output filename.
    
    Returns:
        str: Formatted filename
    """
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    return f"{OUTPUT_FILENAME_PREFIX}{timestamp}.csv"

def write_to_csv(data_dict: Dict[str, Any], output_dir: str = DEFAULT_OUTPUT_DIR) -> Optional[str]:
    """
    Writes a dictionary of extracted data to a timestamped CSV file in the output directory.
    
    Args:
        data_dict (Dict[str, Any]): The data to write.
        output_dir (str): Directory to save the output CSV.
    
    Returns:
        Optional[str]: Path to the created file, or None if writing failed.
    """
    try:
        # Validate input data
        if not validate_data_dict(data_dict):
            print("⚠️ No valid data to write to CSV.")
            return None
        
        # Ensure output directory exists
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Create timestamped filename
        filename = create_output_filename()
        file_path = output_path / filename
        
        # Clean and prepare data
        cleaned_data = clean_data_values(data_dict)
        
        if not cleaned_data:
            print("⚠️ No non-empty data to write after cleaning.")
            return None
        
        # Create DataFrame and write to CSV
        df = pd.DataFrame([cleaned_data])
        
        # Write with better error handling
        df.to_csv(file_path, index=False, encoding=CSV_ENCODING)
        
        # Verify file was created and has content
        if file_path.exists() and file_path.stat().st_size > 0:
            print(f"\n📄 Output saved to {file_path}")
            return str(file_path)
        else:
            print("⚠️ File was created but appears to be empty.")
            return None
            
    except PermissionError:
        print(f"⚠️ Permission denied when writing to {output_dir}")
        return None
    except Exception as e:
        print(f"⚠️ Error writing CSV file: {e}")
        return None