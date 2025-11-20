import os
import logging
from dotenv import load_dotenv
from ollama import Client
import requests # Used for initial host connectivity check
import sys

# Ensure the project directory is in the path to find logging_config
# Note: In a stable environment, you may not need this line if your directory structure is simple.
# sys.path.append(os.path.dirname(os.path.abspath(__file__))) 

# Import the logger setup function (assuming logging_config.py is in place)
# We need to try and import the necessary logger file.
try:
    from logging_config import setup_logger
except ImportError:
    # Fallback/Debug: Define a dummy logger if the file isn't found, preventing a crash
    logging.basicConfig(level=logging.INFO)
    def setup_logger():
        return logging.getLogger("FallbackAI")
    print("Warning: logging_config.py not found. Using basic logging.")


# Initialize logger instance
logger = setup_logger() 

# Load environment variables
load_dotenv()

# --- Configuration Loaded from .env ---
OLLAMA_HOST = os.getenv("OLLAMA_HOST")
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b-cloud")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "You are an expert, multilingual AI assistant for a Telegram channel. Your responses should be concise, helpful, and friendly. Respond in the same language as the user.") 

# --- Ollama Client Initialization ---
ollama_client = None
try:
    if OLLAMA_HOST and OLLAMA_API_KEY:
        logger.info(f"Attempting to connect to Ollama Host: {OLLAMA_HOST}")
        
        # Check basic host connectivity before initializing client
        try:
            # We check the base host URL. If this fails, the API call will definitely fail.
            requests.get(OLLAMA_HOST, timeout=10) 
        except requests.exceptions.Timeout:
            logger.error(f"Failed to connect to Ollama Host at {OLLAMA_HOST}: Request timed out.")
            raise ConnectionError("Ollama Host connection test failed: Timeout.")
        except requests.exceptions.RequestException as conn_err:
            logger.error(f"Failed to connect to Ollama Host at {OLLAMA_HOST}: General connection error: {conn_err}")
            raise ConnectionError("Ollama Host connection test failed.")

        # Initialize the client pointing to the remote Ollama Cloud host
        # The API key is passed in the Authorization header for cloud authentication
        ollama_client = Client(
            host=OLLAMA_HOST,
            headers={'Authorization': f'Bearer {OLLAMA_API_KEY}'}
        )
        logger.info(f"Ollama Cloud Client initialized successfully for model: {OLLAMA_MODEL}")
    else:
        logger.error("OLLAMA_HOST or OLLAMA_API_KEY is missing in .env. AI generation is disabled.")
        
except Exception as e:
    logger.error(f"Critical Error during Ollama Cloud Client setup: {e}")
    ollama_client = None

# --- Placeholder for Language Detection (Not used for reply generation, but kept) ---
try:
    from langdetect import detect
    def detect_language(message):
        """Detects language: English, Hindi, or Kannada."""
        try:
            return detect(message)
        except:
            return "en"
except ImportError:
    # Fallback if langdetect is not installed
    def detect_language(message):
        return "en"


def generate_ai_reply(user_message: str) -> str:
    """
    Generate reply using the configured Ollama Cloud model.
    This function contains NO static reply logic.
    """
    
    if not ollama_client:
        logger.error("Attempted to call generate_ai_reply but ollama_client is None.")
        return "Error: The AI service is not initialized. Please check your .env file and logs."
    
    # 1. Prepare the chat payload
    messages = [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {'role': 'user', 'content': user_message},
    ]

    try:
        logger.info(f"Sending message to Ollama model {OLLAMA_MODEL}")
        # 2. Call the Ollama Cloud Chat API endpoint
        response = ollama_client.chat(
            model=OLLAMA_MODEL,
            messages=messages,
            stream=False # Request a single, non-streaming response
        )
        
        # 3. Extract and return the generated content
        ai_response = response.get('message', {}).get('content', 
            "The model returned an empty response.")
        
        return ai_response
        
    except Exception as e:
        # This will catch errors during the actual API call (e.g., Auth failure, 404, etc.)
        logger.error(f"Ollama API call failed: {e}")
        # Return a user-friendly error message
        return "I am sorry, I encountered an issue while retrieving the AI response. Please check the server logs for API errors."