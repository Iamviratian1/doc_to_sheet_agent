"""
test_document.py
Creates a sample .docx file for testing the document-to-sheet agent.
"""
from docx import Document
from docx.shared import Inches
from pathlib import Path
from typing import List, Tuple

# Constants
DEFAULT_FILENAME = "sample.docx"
TEAM_DATA = [
    ('Alice Johnson', 'Lead Developer', 'alice.johnson@techcorp.com', '+1-555-111-2222'),
    ('Bob Wilson', 'UI/UX Designer', 'bob.wilson@techcorp.com', '+1-555-333-4444'),
    ('Carol Davis', 'QA Engineer', 'carol.davis@techcorp.com', '+1-555-555-6666')
]

def create_document_structure(doc: Document) -> None:
    """
    Create the basic document structure with headings and content.
    
    Args:
        doc (Document): Document object to populate
    """
    # Add title
    doc.add_heading('Sample Business Document', 0)
    
    # Add company information
    doc.add_heading('Company Information', level=1)
    doc.add_paragraph('Company Name: TechCorp Solutions Inc.')
    doc.add_paragraph('Address: 123 Innovation Drive, Silicon Valley, CA 94025')
    doc.add_paragraph('Phone: +1-555-123-4567')
    doc.add_paragraph('Email: contact@techcorp.com')
    doc.add_paragraph('Website: www.techcorp.com')
    
    # Add contact person
    doc.add_heading('Primary Contact', level=1)
    doc.add_paragraph('Name: John Smith')
    doc.add_paragraph('Title: Senior Project Manager')
    doc.add_paragraph('Email: john.smith@techcorp.com')
    doc.add_paragraph('Phone: +1-555-987-6543')
    
    # Add project details
    doc.add_heading('Project Details', level=1)
    doc.add_paragraph('Project Name: AI Integration Platform')
    doc.add_paragraph('Start Date: 2024-01-15')
    doc.add_paragraph('End Date: 2024-06-30')
    doc.add_paragraph('Budget: $500,000')
    doc.add_paragraph('Status: In Progress')

def create_team_table(doc: Document) -> None:
    """
    Create a table with team member information.
    
    Args:
        doc (Document): Document object to add table to
    """
    doc.add_heading('Team Members', level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    
    # Add header row
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Name'
    hdr_cells[1].text = 'Role'
    hdr_cells[2].text = 'Email'
    hdr_cells[3].text = 'Phone'
    
    # Add data rows
    for name, role, email, phone in TEAM_DATA:
        row_cells = table.add_row().cells
        row_cells[0].text = name
        row_cells[1].text = role
        row_cells[2].text = email
        row_cells[3].text = phone

def create_test_document(filename: str = DEFAULT_FILENAME) -> bool:
    """
    Creates a comprehensive test document with various types of content.
    
    Args:
        filename (str): Name of the file to create.
    
    Returns:
        bool: True if document was created successfully, False otherwise.
    """
    try:
        # Create document
        doc = Document()
        
        # Add document structure
        create_document_structure(doc)
        
        # Add team table
        create_team_table(doc)
        
        # Save the document
        doc.save(filename)
        
        # Verify file was created
        file_path = Path(filename)
        if file_path.exists():
            file_size = file_path.stat().st_size
            print(f"📄 Test document created successfully: {filename}")
            print(f"📄 File size: {file_size} bytes")
            return True
        else:
            print(f"⚠️ Failed to create test document: {filename}")
            return False
            
    except Exception as e:
        print(f"⚠️ Error creating test document: {e}")
        return False

if __name__ == "__main__":
    create_test_document() 