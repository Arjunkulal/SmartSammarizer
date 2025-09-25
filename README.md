# SmartSummarizer 📄✨

**SmartSummarizer** is an intelligent web application that automatically summarizes text from uploaded documents (PDF, DOCX, TXT) using state-of-the-art AI models. Built with Flask and Hugging Face Transformers, it provides a clean web interface for document summarization.

## 🌟 Features

- **Multi-format Support**: Upload and process PDF, DOCX, and TXT files
- **AI-Powered Summarization**: Uses Facebook's BART model for high-quality summaries
- **Web Interface**: Clean, responsive web UI for easy file uploads
- **Text Preprocessing**: Intelligent text cleaning and preprocessing
- **Chunk Processing**: Handles large documents by splitting into manageable chunks
- **Statistics Display**: Shows compression ratio, processing details, and more
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **File Management**: Automatic cleanup of uploaded files
- **API Endpoint**: REST API for programmatic access (ready for Gmail integration)

## 🏗️ Project Structure

```
SmartSummarizer/
├── app.py              # Flask web application (main entry point)
├── summarizer.py       # NLP summarization logic with BART model
├── extractors.py       # Text extraction from PDF/DOCX/TXT files
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── templates/
│   └── index.html     # Web interface template
├── static/            # Static files (CSS/JS) - currently unused
└── uploads/           # Temporary storage for uploaded files
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- At least 4GB of RAM (for BART model)

### Installation

1. **Clone or download the project**
   ```bash
   cd SmartSummarizer
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   Navigate to: `http://127.0.0.1:5000`

### First Run

⚠️ **Important**: The first time you run the application, it will download the BART model (~1.6GB). This may take several minutes depending on your internet connection. The model will be cached locally for faster subsequent runs.

## 📋 Usage

### Web Interface

1. **Upload File**: Click "Choose File" and select a PDF, DOCX, or TXT file (max 15MB)
2. **Process**: Click "Summarize Document" and wait for processing
3. **View Results**: The summary will appear with statistics and original text preview

### Supported File Formats

- **PDF**: Extracts text from all pages using pdfplumber
- **DOCX**: Extracts text from paragraphs and tables using python-docx
- **TXT**: Direct text file reading with encoding detection

### API Usage (For Developers)

The application also provides a REST API endpoint for programmatic access:

```python
import requests

# Summarize text via API
response = requests.post('http://127.0.0.1:5000/api/summarize', 
                        json={
                            'text': 'Your long text here...',
                            'max_length': 200
                        })

result = response.json()
print(result['summary'])
```

## ⚙️ Configuration

### Environment Variables

You can customize the application by modifying these variables in `app.py`:

- `MAX_FILE_SIZE`: Maximum upload file size (default: 16MB)
- `UPLOAD_FOLDER`: Directory for temporary file storage
- `SECRET_KEY`: Flask secret key (change in production)

### Model Configuration

In `summarizer.py`, you can adjust:

- `model_name`: Hugging Face model to use (default: "facebook/bart-large-cnn")
- `max_input_length`: Maximum input text length (default: 1024 tokens)
- `max_summary_length`: Maximum summary length (default: 200 words)

## 🔧 Advanced Usage

### Custom Summarization Parameters

You can modify summarization behavior in the `TextSummarizer` class:

```python
# In summarizer.py, modify the summarize_chunk method
summary_ids = model.generate(
    inputs,
    max_length=150,      # Adjust summary length
    min_length=50,       # Minimum summary length
    length_penalty=2.0,  # Penalty for length
    num_beams=4,         # Beam search width
    early_stopping=True
)
```

### Adding New File Formats

To support additional file formats, modify `extractors.py`:

1. Add extraction function (e.g., `extract_text_from_rtf`)
2. Update `extract_text_from_file` function
3. Add file extension to `ALLOWED_EXTENSIONS` in `app.py`

## 🌐 Future Enhancements

### Gmail API Integration

The application is designed to be extended with Gmail API integration:

1. **OAuth Setup**: Implement Google OAuth for Gmail access
2. **Email Fetching**: Use Gmail API to fetch emails and attachments
3. **Batch Processing**: Process multiple emails automatically
4. **Email Filtering**: Add filters for specific senders or subjects

### Planned Features

- [ ] Gmail API integration for direct email processing
- [ ] User authentication and personal document history
- [ ] Multiple summarization models (T5, Pegasus, etc.)
- [ ] Summary length customization in web UI
- [ ] Batch file processing
- [ ] Export summaries to PDF/DOCX
- [ ] Integration with cloud storage (Google Drive, Dropbox)

## 🐛 Troubleshooting

### Common Issues

1. **Model Loading Fails**
   - Ensure you have sufficient RAM (4GB+)
   - Check internet connection for model download
   - Try restarting the application

2. **File Upload Errors**
   - Check file size (must be < 15MB)
   - Ensure file format is supported (PDF, DOCX, TXT)
   - Verify file is not corrupted

3. **Text Extraction Issues**
   - For PDFs: Some PDFs may be image-based (scanned documents)
   - For DOCX: Ensure the file is not password-protected
   - For TXT: Check file encoding (try UTF-8)

4. **Performance Issues**
   - Large files may take several minutes to process
   - Consider splitting very large documents
   - Ensure adequate system resources

### Error Messages

- **"Summarizer not initialized"**: The AI model failed to load. Check system resources and internet connection.
- **"File too large"**: Reduce file size or split the document.
- **"No text extracted"**: The file may be corrupted, password-protected, or image-based.

## 🤝 Contributing

We welcome contributions! Here are ways you can help:

1. **Bug Reports**: Report issues with detailed descriptions
2. **Feature Requests**: Suggest new features or improvements
3. **Code Contributions**: Submit pull requests with enhancements
4. **Documentation**: Improve documentation and examples

### Development Setup

```bash
# Install development dependencies
pip install pytest pytest-flask

# Run tests (when available)
pytest

# Code formatting (optional)
pip install black
black *.py
```

## 📄 License

This project is open source. Feel free to use, modify, and distribute as needed.

## 🙏 Acknowledgments

- **Hugging Face**: For the amazing Transformers library and BART model
- **Facebook AI**: For developing the BART model
- **Flask Team**: For the lightweight web framework
- **pdfplumber & python-docx**: For excellent document processing libraries

## 📞 Support

If you encounter issues or need help:

1. Check the troubleshooting section above
2. Review error messages in the web interface
3. Check the console output for detailed error logs
4. Ensure all dependencies are properly installed

---

**Happy Summarizing! 🎉**

Made with ❤️ for efficient document processing and AI-powered summarization.