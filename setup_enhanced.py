"""
setup_enhanced.py
Setup script for enhanced extraction dependencies.
"""
import subprocess
import sys
import os
from pathlib import Path
from typing import Optional

# Constants
SPACY_MODEL = "en_core_web_sm"
TESSERACT_COMMANDS = {
    'win': None,  # Manual installation required
    'darwin': "brew install tesseract",  # macOS
    'linux': "sudo apt-get install -y tesseract-ocr"  # Linux
}

def run_command(command: str, description: str) -> bool:
    """
    Run a command and handle errors.
    
    Args:
        command (str): Command to run
        description (str): Description of what the command does
        
    Returns:
        bool: True if successful, False otherwise
    """
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False

def check_tesseract() -> bool:
    """
    Check if Tesseract is installed.
    
    Returns:
        bool: True if Tesseract is available, False otherwise
    """
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_tesseract() -> bool:
    """
    Install Tesseract OCR based on the operating system.
    
    Returns:
        bool: True if installation successful or not needed, False otherwise
    """
    system = sys.platform.lower()
    
    if system.startswith('win'):
        print("⚠️ Please install Tesseract manually on Windows:")
        print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Install and add to PATH")
        return False
    elif system.startswith('darwin'):  # macOS
        return run_command(TESSERACT_COMMANDS['darwin'], "Installing Tesseract via Homebrew")
    else:  # Linux
        return run_command(TESSERACT_COMMANDS['linux'], "Installing Tesseract via apt")

def test_spacy_installation() -> bool:
    """
    Test spaCy installation and model loading.
    
    Returns:
        bool: True if spaCy works correctly, False otherwise
    """
    try:
        import spacy
        nlp = spacy.load(SPACY_MODEL)
        test_doc = nlp("Hello world")
        print("✅ spaCy is working correctly")
        return True
    except Exception as e:
        print(f"❌ spaCy test failed: {e}")
        return False

def test_other_imports() -> bool:
    """
    Test other required package imports.
    
    Returns:
        bool: True if all imports work, False otherwise
    """
    try:
        import pytesseract
        import cv2
        import PyPDF2
        import docx2txt
        print("✅ All Python packages imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import test failed: {e}")
        return False

def setup_enhanced_dependencies() -> bool:
    """
    Setup all enhanced extraction dependencies.
    
    Returns:
        bool: True if setup successful, False otherwise
    """
    print("🚀 Setting up Enhanced Document-to-Sheet Agent")
    print("=" * 50)
    
    # Step 1: Install Python dependencies
    print("\n📦 Installing Python dependencies...")
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        print("❌ Failed to install Python dependencies")
        return False
    
    # Step 2: Install spaCy model
    print("\n🧠 Installing spaCy language model...")
    spacy_command = f"python -m spacy download {SPACY_MODEL}"
    if not run_command(spacy_command, "Installing spaCy English model"):
        print("❌ Failed to install spaCy model")
        return False
    
    # Step 3: Check and install Tesseract
    print("\n👁️ Checking Tesseract OCR...")
    if not check_tesseract():
        print("⚠️ Tesseract not found. Attempting to install...")
        if not install_tesseract():
            print("⚠️ Tesseract installation failed. OCR features will not work.")
            print("   You can still use the enhanced mode for .docx and .pdf files.")
    else:
        print("✅ Tesseract is already installed")
    
    # Step 4: Test installations
    print("\n🧪 Testing installations...")
    
    if not test_spacy_installation():
        return False
    
    if not test_other_imports():
        return False
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run: python main_agent.py")
    print("2. Choose 'Enhanced' mode for best results")
    print("3. Test with various file formats (.docx, .pdf, images)")
    
    return True

if __name__ == "__main__":
    success = setup_enhanced_dependencies()
    sys.exit(0 if success else 1) 