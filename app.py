"""
SmartSummarizer Flask Web Application
A web application for automatically summarizing text from uploaded files (PDF, DOCX, TXT).
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
from werkzeug.utils import secure_filename
import time
from datetime import datetime

# Import our custom modules
from extractors import extract_text_from_file, validate_file_format, get_file_info
from summarizer import create_summarizer

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'smartsummarizer_secret_key_2024'  # Change this in production

# Configuration
UPLOAD_FOLDER = 'uploads'
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global summarizer instance (initialized once to save time)
summarizer = None


def init_summarizer():
    """
    Initialize the summarizer model. This might take some time on first run.
    """
    global summarizer
    if summarizer is None:
        try:
            print("Initializing summarizer model...")
            summarizer = create_summarizer()
            print("Summarizer model loaded successfully!")
        except Exception as e:
            print(f"Error initializing summarizer: {str(e)}")
            summarizer = None


def allowed_file(filename):
    """
    Check if the uploaded file has an allowed extension.
    
    Args:
        filename (str): Name of the uploaded file
        
    Returns:
        bool: True if file extension is allowed
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def cleanup_old_files():
    """
    Clean up old uploaded files to save space.
    Removes files older than 1 hour.
    """
    try:
        current_time = time.time()
        for filename in os.listdir(UPLOAD_FOLDER):
            file_path = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getctime(file_path)
                # Remove files older than 1 hour (3600 seconds)
                if file_age > 3600:
                    os.remove(file_path)
                    print(f"Removed old file: {filename}")
    except Exception as e:
        print(f"Error during cleanup: {str(e)}")


@app.route('/')
def index():
    """
    Main page with file upload form.
    """
    # Clean up old files on each visit
    cleanup_old_files()
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Handle file upload and text summarization.
    """
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected. Please choose a file to upload.', 'error')
            return redirect(url_for('index'))
        
        file = request.files['file']
        
        # Check if file was actually selected
        if file.filename == '':
            flash('No file selected. Please choose a file to upload.', 'error')
            return redirect(url_for('index'))
        
        # Validate file format
        if not allowed_file(file.filename):
            flash('Invalid file format. Please upload PDF, DOCX, or TXT files only.', 'error')
            return redirect(url_for('index'))
        
        # Secure the filename
        filename = secure_filename(file.filename)
        
        # Add timestamp to avoid filename conflicts
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
        filename = timestamp + filename
        
        # Save the uploaded file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Get file information
        file_info = get_file_info(file_path)
        
        # Check file size (additional check)
        if file_info and file_info['size_mb'] > 15:
            os.remove(file_path)  # Clean up
            flash('File too large. Please upload files smaller than 15MB.', 'error')
            return redirect(url_for('index'))
        
        # Extract text from the uploaded file
        print(f"Extracting text from: {filename}")
        extracted_text = extract_text_from_file(file_path)
        
        if not extracted_text or len(extracted_text.strip()) < 10:
            os.remove(file_path)  # Clean up
            flash('Could not extract meaningful text from the file. Please check the file content.', 'error')
            return redirect(url_for('index'))
        
        # Initialize summarizer if not already done
        if summarizer is None:
            flash('Summarizer is initializing. Please wait a moment and try again.', 'warning')
            # Try to initialize in background
            try:
                init_summarizer()
            except:
                pass
            os.remove(file_path)  # Clean up
            return redirect(url_for('index'))
        
        # Summarize the text
        print("Generating summary...")
        summary_result = summarizer.summarize_text(extracted_text)
        
        # Clean up the uploaded file
        try:
            os.remove(file_path)
        except:
            pass  # If cleanup fails, it's not critical
        
        # Prepare result data
        result_data = {
            'filename': file.filename,
            'file_info': file_info,
            'original_text': extracted_text[:1000] + "..." if len(extracted_text) > 1000 else extracted_text,
            'original_length': summary_result['original_length'],
            'summary': summary_result['summary'],
            'summary_length': summary_result['summary_length'],
            'compression_ratio': summary_result.get('compression_ratio', 0),
            'chunks_processed': summary_result.get('chunks_processed', 1),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # Check if summarization was successful
        if summary_result.get('error'):
            flash('Error during summarization. Please try again.', 'error')
            return redirect(url_for('index'))
        
        flash('File processed successfully!', 'success')
        return render_template('index.html', result=result_data)
        
    except Exception as e:
        # Clean up file if it exists
        try:
            if 'file_path' in locals():
                os.remove(file_path)
        except:
            pass
        
        print(f"Error processing file: {str(e)}")
        flash(f'Error processing file: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/api/summarize', methods=['POST'])
def api_summarize():
    """
    API endpoint for text summarization (for future Gmail integration).
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'No text provided',
                'success': False
            }), 400
        
        text = data['text']
        max_length = data.get('max_length', 200)
        
        if summarizer is None:
            return jsonify({
                'error': 'Summarizer not initialized',
                'success': False
            }), 503
        
        # Summarize the text
        result = summarizer.summarize_text(text, max_summary_length=max_length)
        
        return jsonify({
            'success': True,
            'summary': result['summary'],
            'original_length': result['original_length'],
            'summary_length': result['summary_length'],
            'compression_ratio': result.get('compression_ratio', 0)
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'success': False
        }), 500


@app.route('/health')
def health_check():
    """
    Health check endpoint to verify if the application is running.
    """
    return jsonify({
        'status': 'healthy',
        'summarizer_ready': summarizer is not None,
        'timestamp': datetime.now().isoformat()
    })


@app.errorhandler(413)
def too_large(e):
    """
    Handle file too large error.
    """
    flash('File too large. Please upload files smaller than 15MB.', 'error')
    return redirect(url_for('index'))


@app.errorhandler(404)
def not_found(e):
    """
    Handle 404 errors.
    """
    return render_template('index.html', error="Page not found"), 404


@app.errorhandler(500)
def server_error(e):
    """
    Handle server errors.
    """
    flash('An internal server error occurred. Please try again.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    print("Starting SmartSummarizer application...")
    print("Initializing summarizer model (this may take a few minutes on first run)...")
    
    # Initialize the summarizer on startup
    init_summarizer()
    
    if summarizer is None:
        print("WARNING: Summarizer failed to initialize. The app will start but summarization won't work.")
        print("Please check that you have installed all required dependencies.")
    
    print("Starting Flask server...")
    print("Open your browser and navigate to: http://127.0.0.1:5000")
    
    # Run the Flask app
    app.run(debug=True, host='127.0.0.1', port=5000)