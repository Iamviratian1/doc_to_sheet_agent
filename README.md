# doc_to_sheet_agent

A Python agent that extracts structured data from documents using a hybrid approach combining OCR, regex patterns, spaCy NER, and LLM parsing. Supports multiple file formats including .docx, .pdf, and images.

## 🚀 Quick Start

### **1. Install Dependencies**
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### **2. Run the Agent**
```bash
python main_agent.py
```

### **3. Test with Sample Document**
```bash
python test_document.py  # Creates sample.docx
python main_agent.py     # Process the sample document
```

## ✨ Features

### **Dual Extraction Modes**
- **Basic Mode**: LLM-only extraction for clean documents (faster)
- **Enhanced Mode**: Multi-stage pipeline (OCR + Regex + spaCy + LLM) for maximum accuracy

### **Multi-Format Support**
- **Documents**: .docx files with table and paragraph extraction
- **PDFs**: Text extraction from PDF documents
- **Images**: OCR processing for .png, .jpg, .jpeg, .tiff, .bmp files
- **Scanned Documents**: OCR with image preprocessing

### **Intelligent Extraction Pipeline**
- **OCR (Tesseract)**: Text extraction from images and scanned documents
- **Regex Patterns**: Structured extraction of emails, phones, dates, URLs, currency
- **spaCy NER**: Named entity recognition for people, organizations, locations
- **LLM Integration**: Intelligent parsing and structuring with Ollama/phi3

### **Robust Processing**
- **Error Handling**: Comprehensive error handling with graceful fallbacks
- **Data Validation**: Input validation and data cleaning before output
- **Retry Logic**: Automatic retry mechanism for LLM calls
- **Performance Optimized**: Caching, pre-compiled patterns, efficient I/O

## 📁 Project Structure
```
components/
  extractor.py           # Basic LLM-based extraction
  enhanced_extractor.py  # Multi-stage extraction pipeline
  parser.py             # Document parsing with table support
  validator.py          # Multi-strategy JSON parsing
  writer.py             # Robust CSV writing with validation

data/
  output/               # Timestamped CSV output files
  parsed/               # (Reserved for future use)
  raw_docs/             # (Reserved for future use)

prompts/
  generic_extraction.txt    # Basic extraction prompt
  enhanced_extraction.txt   # Enhanced multi-stage prompt

llm_wrapper.py          # Optimized LLM wrapper with retry logic
main_agent.py           # Enhanced CLI with mode selection
setup_enhanced.py       # Automated dependency setup
requirements.txt        # All dependencies with descriptions
test_document.py        # Enhanced test document generator
```

## 🛠️ Setup

### **Quick Setup (Recommended)**
```bash
# Run the automated setup script
python setup_enhanced.py
```

### **Manual Setup**
1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install spaCy language model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

3. **Install Tesseract OCR:**
   - **Windows**: Download from [Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki)
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

4. **Install and run Ollama:**
   ```bash
   # Install Ollama from https://ollama.com/
   ollama pull phi3
   ollama serve
   ```

## 🎯 Usage

### **Basic Usage**
```bash
python main_agent.py
```

### **Step-by-Step Process**
1. **Choose file**: Enter path to document (.docx, .pdf, or image)
2. **Select mode**: 
   - Basic: Fast LLM-only extraction
   - Enhanced: Multi-stage pipeline for maximum accuracy
3. **Review results**: See extraction summary and parsed data
4. **Get output**: CSV file saved with timestamp

### **Real-World Example**
```
🚀 Document-to-Sheet Agent
========================================
📄 Enter the full path to the document file: invoice.pdf

🔧 Choose extraction mode:
1. Basic (LLM only) - Faster, good for clean documents
2. Enhanced (OCR + Regex + spaCy + LLM) - More accurate, handles various formats

Enter choice (1 or 2): 2

🤖 Processing: invoice.pdf
Mode: Enhanced

📄 Extracted 2,847 characters from document
🔍 Regex extracted: 15 entities
🧠 spaCy extracted: 23 entities

📊 Extraction Summary:
   Text length: 2847 characters
   Regex entities: 15
   spaCy entities: 23

✅ Parsed output: {
  'phone': '+1-555-123-4567',
  'percentage': '13%',
  'subtotal': '$1,250.00',
  'HST_amount': '$162.50',
  'total_amount_due': '$1,412.50',
  'payment_terms': 'Net 30',
  'name': 'John Smith',
  'address': '123 Main St, City, State 12345',
  'date_of_issue': '2024-01-15',
  'purchase_order': 'PO-2024-001'
}

📝 Output saved to: data/output/output_20250805_180630.csv
```

## 📊 Supported File Formats

| Format | Basic Mode | Enhanced Mode | Features |
|--------|------------|---------------|----------|
| .docx  | ✅         | ✅            | Text + Tables |
| .pdf   | ❌         | ✅            | Text extraction |
| .png   | ❌         | ✅            | OCR processing |
| .jpg   | ❌         | ✅            | OCR processing |
| .tiff  | ❌         | ✅            | OCR processing |

## 🎯 Use Cases

### **Perfect for Enhanced Mode:**
- **Invoices**: Extract amounts, dates, payment terms, contact info
- **Receipts**: Capture vendor, amounts, tax, payment methods
- **Business Cards**: Extract names, titles, contact information
- **Forms**: Process structured data from various form types
- **Reports**: Extract key metrics, dates, and organizational data
- **Contracts**: Identify parties, dates, amounts, and terms

### **Perfect for Basic Mode:**
- Clean .docx documents
- Simple text-based documents
- Quick processing needs
- Limited computational resources

## 🔍 Extraction Capabilities

### **Regex Patterns**
- **Emails**: `user@domain.com`
- **Phones**: `+1-555-123-4567`, `(555) 123-4567`
- **Dates**: `2024-01-15`, `01/15/2024`
- **URLs**: `https://example.com`
- **Currency**: `$1,234.56`
- **Percentages**: `15.5%`

### **spaCy Named Entities**
- **PERSON**: Names of people
- **ORG**: Organizations and companies
- **GPE**: Countries, cities, states
- **DATE**: Dates and time periods
- **MONEY**: Monetary values
- **CARDINAL**: Numbers and quantities

## 🚨 Error Handling

The agent handles various error scenarios:
- **Invalid file formats**: Clear error messages with supported formats
- **OCR failures**: Graceful fallback to text extraction
- **LLM connection issues**: Automatic retry with exponential backoff
- **JSON parsing failures**: Multiple fallback strategies
- **File permission errors**: Clear guidance for resolution

## 📈 Performance Tips

1. **Use Basic mode** for simple, clean documents
2. **Use Enhanced mode** for complex or scanned documents
3. **Preprocess images** for better OCR results
4. **Ensure good lighting** for scanned documents
5. **Use high-resolution images** for better OCR accuracy

## 🔧 Configuration

### **Extraction Settings**
- **Character limits**: Configure in `components/enhanced_extractor.py`
- **Regex patterns**: Customize patterns in `EnhancedExtractor` class
- **LLM retry logic**: Adjust in `llm_wrapper.py`
- **Output format**: Modify in `components/writer.py`

### **Prompt Templates**
- **Basic**: Edit `prompts/generic_extraction.txt`
- **Enhanced**: Edit `prompts/enhanced_extraction.txt`

## 🧪 Testing

### **Generate Test Document**
```bash
python test_document.py
```

### **Test Different Formats**
- Try with .docx files
- Test with PDF documents
- Experiment with image files
- Test both Basic and Enhanced modes

## 🔧 Requirements
- Python 3.8+
- Ollama (with `phi3` model)
- Tesseract OCR (for image processing)
- See `requirements.txt` for Python packages

## 📄 License
MIT License

