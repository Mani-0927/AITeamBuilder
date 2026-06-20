import os
import json
import logging
from app.config import settings

logger = logging.getLogger("hackmatch.agents")
logging.basicConfig(level=logging.INFO)

# Attempt to configure Gemini API
gemini_enabled = False
try:
    if settings.GEMINI_API_KEY:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        gemini_enabled = True
        logger.info("Gemini API configured successfully.")
    else:
        logger.warning("GEMINI_API_KEY not found in configuration. Agents will use local rule-based fallback engines.")
except Exception as e:
    logger.error(f"Error configuring Gemini API: {e}. Falling back to rule-based analysis.")

def call_gemini(prompt: str, system_instruction: str = None, json_mode: bool = False) -> str:
    """
    Core function to call Gemini. Falls back to returning None if disabled or failed,
    allowing caller to invoke local deterministic fallback logic.
    """
    if not gemini_enabled:
        return None
    
    try:
        import google.generativeai as genai
        # Using gemini-1.5-flash which is standard and fast
        generation_config = {}
        if json_mode:
            generation_config["response_mime_type"] = "application/json"
            
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config=generation_config,
            system_instruction=system_instruction
        )
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        logger.error(f"Gemini API call failed: {e}. Utilizing fallback engine.")
        return None
