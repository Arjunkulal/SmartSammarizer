"""
Text extraction utilities for different file formats.
This module provides functions to extract text from PDF, DOCX, and TXT files.
"""

import pdfplumber
from docx import Document
import os


def extract_text_from_pdf(file_path):
    """
    Extract text from PDF file using pdfplumber.
    
    Args:
        file_path (str): Path to the PDF file
        
    Returns:
        str: Extracted text content
        
    Raises:
        Exception: If file cannot be read or processed
    """
    try:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:  # Check if text was extracted
                    text += page_text + "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the PDF")
            
        return text.strip()
    
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")


def extract_text_from_docx(file_path):
    """
    Extract text from DOCX file using python-docx.
    
    Args:
        file_path (str): Path to the DOCX file
        
    Returns:
        str: Extracted text content
        
    Raises:
        Exception: If file cannot be read or processed
    """
    try:
        doc = Document(file_path)
        text = ""
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"
        
        if not text.strip():
            raise Exception("No text could be extracted from the DOCX file")
            
        return text.strip()
    
    except Exception as e:
        raise Exception(f"Error extracting text from DOCX: {str(e)}")


def extract_text_from_txt(file_path):
    """
    Extract text from TXT file.
    
    Args:
        file_path (str): Path to the TXT file
        
    Returns:
        str: Extracted text content
        
    Raises:
        Exception: If file cannot be read
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
        
        if not text.strip():
            raise Exception("The text file appears to be empty")
            
        return text.strip()
    
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                text = file.read()
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading text file with alternative encoding: {str(e)}")
    
    except Exception as e:
        raise Exception(f"Error extracting text from TXT: {str(e)}")


def extract_text_from_file(file_path):
    """
    Extract text from file based on its extension.
    Supports PDF, DOCX, and TXT files.
    
    Args:
        file_path (str): Path to the file
        
    Returns:
        str: Extracted text content
        
    Raises:
        Exception: If file format is not supported or extraction fails
    """
    if not os.path.exists(file_path):
        raise Exception(f"File not found: {file_path}")
    
    # Get file extension
    _, file_extension = os.path.splitext(file_path.lower())
    
    # Extract text based on file type
    if file_extension == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension == '.docx':
        return extract_text_from_docx(file_path)
    elif file_extension == '.txt':
        return extract_text_from_txt(file_path)
    else:
        raise Exception(f"Unsupported file format: {file_extension}. Supported formats: PDF, DOCX, TXT")


def validate_file_format(filename):
    """
    Validate if the uploaded file format is supported.
    
    Args:
        filename (str): Name of the file
        
    Returns:
        bool: True if format is supported, False otherwise
    """
    if not filename:
        return False
    
    allowed_extensions = {'.pdf', '.docx', '.txt'}
    _, file_extension = os.path.splitext(filename.lower())
    
    return file_extension in allowed_extensions


def get_file_info(file_path):
    """
    Get basic information about the file.
    
    Args:
        file_path (str): Path to the file
        
    Returns:
        dict: File information including name, size, and type
    """
    if not os.path.exists(file_path):
        return None
    
    file_stats = os.stat(file_path)
    _, file_extension = os.path.splitext(file_path)
    
    return {
        'name': os.path.basename(file_path),
        'size': file_stats.st_size,
        'type': file_extension.lower(),
        'size_mb': round(file_stats.st_size / (1024 * 1024), 2)
    }