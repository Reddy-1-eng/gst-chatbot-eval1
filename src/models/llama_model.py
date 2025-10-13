"""
Llama Model Integration for FAQ Chatbot using Ollama (local daemon)
"""

import ollama
from src.config.settings import MODEL_CONFIG
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class LlamaModel:
    """Llama model wrapper for FAQ chatbot"""
    
    def __init__(self, model_name: str | None = None):
        self.ollama_model = MODEL_CONFIG["ollama_model"]
        self.is_loaded = False
    
    def load_model(_self):
        """Verify Ollama daemon and model availability"""
        try:
            # Ping Ollama server
            _ = ollama.list()
            _self.is_loaded = True
            logger.info(f"Using Ollama model: {_self.ollama_model}")
            return True, None
        except Exception as e:
            logger.error(f"Ollama not available: {str(e)}")
            return None, None
    
    def generate_response(self, prompt: str, context: str = "") -> str:
        """Generate response using the Llama model"""
        if not self.is_loaded:
            self.load_model()
        
        if not self.is_loaded:
            return "Sorry, the local Ollama service is unavailable. Please start Ollama."
        
        try:
            # Prepare prompt; use simple instruction-following style
            full_prompt = f"{context}{prompt}" if context else prompt

            result = ollama.generate(
                model=self.ollama_model,
                prompt=full_prompt,
                options={
                    "temperature": MODEL_CONFIG.get("temperature", 0.4),
                    "num_predict": MODEL_CONFIG.get("max_tokens", 512)
                }
            )
            text = (result or {}).get("response", "").strip()

            if not text:
                response = "I'm sorry, I couldn't generate a proper response. Please try rephrasing your question."
            else:
                response = text
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return f"Sorry, I encountered an error: {str(e)}"
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            "ollama_model": self.ollama_model,
            "is_loaded": self.is_loaded
        }
