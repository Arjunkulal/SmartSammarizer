"""
Text summarization module using Hugging Face Transformers.
This module provides text preprocessing and summarization functionality using BART model.
"""

import re
from transformers import BartForConditionalGeneration, BartTokenizer
import torch


class TextSummarizer:
    """
    A class to handle text summarization using BART model from Hugging Face.
    """
    
    def __init__(self, model_name="facebook/bart-large-cnn"):
        """
        Initialize the summarizer with BART model.
        
        Args:
            model_name (str): Hugging Face model name for summarization
        """
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.max_input_length = 1024  # BART's maximum input length
        self.load_model()
    
    def load_model(self):
        """
        Load the BART model and tokenizer.
        This might take some time on first run as it downloads the model.
        """
        try:
            print(f"Loading model: {self.model_name}")
            self.tokenizer = BartTokenizer.from_pretrained(self.model_name)
            self.model = BartForConditionalGeneration.from_pretrained(self.model_name)
            
            # Set model to evaluation mode
            self.model.eval()
            print("Model loaded successfully!")
            
        except Exception as e:
            raise Exception(f"Error loading model: {str(e)}")
    
    def preprocess_text(self, text):
        """
        Clean and preprocess the input text.
        
        Args:
            text (str): Raw input text
            
        Returns:
            str: Cleaned and preprocessed text
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Remove extra whitespace and newlines
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'\"]+', ' ', text)
        
        # Remove multiple consecutive punctuation marks
        text = re.sub(r'([.!?]){2,}', r'\1', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def chunk_text(self, text, max_chunk_length=900):
        """
        Split long text into smaller chunks for processing.
        
        Args:
            text (str): Input text to chunk
            max_chunk_length (int): Maximum length of each chunk
            
        Returns:
            list: List of text chunks
        """
        # Split by sentences first
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            # If adding this sentence would exceed the limit, start a new chunk
            if len(current_chunk) + len(sentence) + 1 > max_chunk_length:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk += " " + sentence if current_chunk else sentence
        
        # Add the last chunk if it exists
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def summarize_chunk(self, text_chunk, max_length=150, min_length=50):
        """
        Summarize a single text chunk.
        
        Args:
            text_chunk (str): Text chunk to summarize
            max_length (int): Maximum length of summary
            min_length (int): Minimum length of summary
            
        Returns:
            str: Summary of the text chunk
        """
        try:
            # Tokenize the input text
            inputs = self.tokenizer.encode(
                text_chunk, 
                return_tensors="pt", 
                max_length=self.max_input_length, 
                truncation=True
            )
            
            # Generate summary
            with torch.no_grad():
                summary_ids = self.model.generate(
                    inputs,
                    max_length=max_length,
                    min_length=min_length,
                    length_penalty=2.0,
                    num_beams=4,
                    early_stopping=True
                )
            
            # Decode the summary
            summary = self.tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            return summary
            
        except Exception as e:
            raise Exception(f"Error during summarization: {str(e)}")
    
    def summarize_text(self, text, max_summary_length=200, min_summary_length=50):
        """
        Summarize the input text. Handles long texts by chunking.
        
        Args:
            text (str): Input text to summarize
            max_summary_length (int): Maximum length of final summary
            min_summary_length (int): Minimum length of final summary
            
        Returns:
            dict: Dictionary containing original text info and summary
        """
        if not text:
            return {
                'original_length': 0,
                'summary': "No text provided for summarization.",
                'summary_length': 0,
                'compression_ratio': 0
            }
        
        try:
            # Preprocess the text
            cleaned_text = self.preprocess_text(text)
            original_length = len(cleaned_text)
            
            if original_length < 100:
                return {
                    'original_length': original_length,
                    'summary': "Text is too short to summarize effectively.",
                    'summary_length': 0,
                    'compression_ratio': 0
                }
            
            # Check if text is short enough to process directly
            if len(cleaned_text) <= 900:
                summary = self.summarize_chunk(
                    cleaned_text, 
                    max_length=max_summary_length, 
                    min_length=min_summary_length
                )
            else:
                # For longer texts, chunk and summarize each chunk
                chunks = self.chunk_text(cleaned_text)
                chunk_summaries = []
                
                for chunk in chunks:
                    chunk_summary = self.summarize_chunk(
                        chunk, 
                        max_length=150,  # Smaller summaries for chunks
                        min_length=30
                    )
                    chunk_summaries.append(chunk_summary)
                
                # Combine chunk summaries
                combined_summary = " ".join(chunk_summaries)
                
                # If the combined summary is still too long, summarize it again
                if len(combined_summary) > max_summary_length * 4:
                    summary = self.summarize_chunk(
                        combined_summary,
                        max_length=max_summary_length,
                        min_length=min_summary_length
                    )
                else:
                    summary = combined_summary
            
            summary_length = len(summary)
            compression_ratio = (original_length - summary_length) / original_length * 100
            
            return {
                'original_length': original_length,
                'summary': summary,
                'summary_length': summary_length,
                'compression_ratio': round(compression_ratio, 2),
                'chunks_processed': len(self.chunk_text(cleaned_text)) if len(cleaned_text) > 900 else 1
            }
            
        except Exception as e:
            return {
                'original_length': len(text),
                'summary': f"Error during summarization: {str(e)}",
                'summary_length': 0,
                'compression_ratio': 0,
                'error': True
            }


def create_summarizer():
    """
    Factory function to create a TextSummarizer instance.
    
    Returns:
        TextSummarizer: Initialized summarizer instance
    """
    try:
        return TextSummarizer()
    except Exception as e:
        raise Exception(f"Failed to create summarizer: {str(e)}")


def quick_summarize(text, max_length=200):
    """
    Quick summarization function for simple use cases.
    
    Args:
        text (str): Text to summarize
        max_length (int): Maximum summary length
        
    Returns:
        str: Summary text
    """
    summarizer = create_summarizer()
    result = summarizer.summarize_text(text, max_summary_length=max_length)
    return result['summary']