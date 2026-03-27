import os
import google.generativeai as genai
from pathlib import Path
from .config import API_KEY, LLM_MODEL

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "interaction.txt"

def get_interaction_response(student_input: str) -> str:
    """Generates a response to student input using Gemini."""
    with open(PROMPT_PATH, "r") as f:
        system_prompt = f.read()

    try:
        if not API_KEY:
            return "That's an answer! (Mock)"

        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel(LLM_MODEL)
        
        chat = model.start_chat(history=[
            {"role": "user", "parts": [system_prompt]},
            {"role": "model", "parts": ["Understood."]}
        ])
        
        response = chat.send_message(f"The student said: '{student_input}'. Respond to them.")
        return response.text.strip()
    except Exception as e:
        return f"Error in interaction: {str(e)}"
