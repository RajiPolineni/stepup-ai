import os
import google.generativeai as genai
import json
import re
from pathlib import Path
from typing import Dict, Any
from .config import API_KEY, LLM_MODEL

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "assessment.txt"

def clean_json_response(text: str) -> str:
    """Extracts JSON from markdown code blocks if present."""
    match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        return match.group(1)
    return text

def evaluate_answer(question: str, student_answer: str) -> Dict[str, Any]:
    """Evaluates a student's answer using Gemini."""
    with open(PROMPT_PATH, "r") as f:
        system_prompt = f.read()

    try:
        if not API_KEY:
            return {"score": 1, "feedback": "Great job! (Mock)", "is_correct": True}

        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel(LLM_MODEL)
        
        prompt = f"""
        {system_prompt}
        
        Question: {question}
        Student Answer: {student_answer}
        
        Evaluate this and return JSON.
        """
        
        response = model.generate_content(prompt)
        text = clean_json_response(response.text)
        return json.loads(text)
    except Exception as e:
        return {"score": 0, "feedback": f"Error: {str(e)}", "is_correct": False}

def generate_question() -> str:
    """Generates a simple assessment question using Gemini."""
    try:
        if not API_KEY:
            return "What is 1/2 of 10?"

        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel(LLM_MODEL)
        
        response = model.generate_content("You are a Grade 5 Teacher. Generate ONE simple question about fractions. Output only the question text.")
        return response.text.strip()
    except:
        return "What is 1/4 of 8?"
