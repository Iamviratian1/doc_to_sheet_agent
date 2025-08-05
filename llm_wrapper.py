"""
llm_wrapper.py
Provides a wrapper for running prompts with the Ollama LLM (phi3 model).
"""
import time
from typing import Optional, Any

# Third-party imports with error handling
try:
    from langchain_community.llms import Ollama
except ImportError as e:
    print(f"⚠️ Missing required dependency: {e}")
    print("Please run: pip install langchain-community")

# Constants
DEFAULT_MODEL = "phi3"
DEFAULT_MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30
RETRY_DELAY = 2

# Global LLM instance for reuse
_llm_instance = None

def get_llm_instance() -> Optional[Any]:
    """
    Get or create the LLM instance with error handling.
    
    Returns:
        Optional[Ollama]: LLM instance or None if failed
    """
    global _llm_instance
    
    if _llm_instance is None:
        try:
            _llm_instance = Ollama(model=DEFAULT_MODEL)
            # Test the connection
            _llm_instance.invoke("test")
        except Exception as e:
            print(f"⚠️ Failed to initialize LLM: {e}")
            print("⚠️ Make sure Ollama is running and the phi3 model is available.")
            return None
    
    return _llm_instance

def run_phi3_prompt(prompt_str: str, max_retries: int = DEFAULT_MAX_RETRIES, 
                   timeout: int = DEFAULT_TIMEOUT) -> Optional[str]:
    """
    Runs the given prompt string using the phi3 LLM model with retry logic.
    
    Args:
        prompt_str (str): The prompt to send to the LLM.
        max_retries (int): Maximum number of retry attempts.
        timeout (int): Timeout in seconds for each attempt.
    
    Returns:
        Optional[str]: The LLM's response, or None if all attempts fail.
    """
    if not prompt_str or not prompt_str.strip():
        print("⚠️ Empty prompt provided.")
        return None
    
    llm = get_llm_instance()
    if llm is None:
        return None
    
    for attempt in range(max_retries):
        try:
            print(f"🤖 Running LLM (attempt {attempt + 1}/{max_retries})...")
            
            # Run the prompt
            response = llm.invoke(prompt_str)
            
            if response and response.strip():
                return response.strip()
            else:
                print(f"⚠️ Empty response from LLM (attempt {attempt + 1})")
                
        except Exception as e:
            print(f"⚠️ LLM error (attempt {attempt + 1}): {e}")
            
            if attempt < max_retries - 1:
                print(f"🤖 Retrying in {RETRY_DELAY} seconds...")
                time.sleep(RETRY_DELAY)
            else:
                print("⚠️ All LLM attempts failed.")
    
    return None