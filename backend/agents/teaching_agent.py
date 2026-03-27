import os
import google.generativeai as genai
import json
import re
from pathlib import Path
from duckduckgo_search import DDGS
from .config import API_KEY, LLM_MODEL

# Load prompt
PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "teaching.txt"

def clean_narrative_text(text: str) -> str:
    """Removes markdown symbols like ** that are bad for TTS."""
    text = text.replace("**", "")  # Remove bold
    text = text.replace("*", "")   # Remove italics
    text = text.replace("`", "")   # Remove code
    text = re.sub(r'\[.*?\]', '', text) # Remove [References]
    return text.strip()

def get_image_url(query: str) -> str:
    """Fetches a real image URL using DuckDuckGo with Unsplash fallback."""
    # 1. Try DuckDuckGo
    try:
        with DDGS() as ddgs:
            # Simple, direct query. Limit results.
            results = list(ddgs.images(query, max_results=2, safesearch='on'))
            if results:
                for res in results:
                    url = res.get('image', '')
                    # Filter out typically bad/broken URLs
                    if url.startswith('http') and not "placeholder" in url:
                        return url
    except Exception as e:
        print(f"DuckDuckGo search failed for {query}: {e}")
    
    # 2. Fallback to Unsplash (Keyword based) - Much nicer/relevant than gray box
    # We clean the query to get a main keyword (e.g., "pizza slice" -> "pizza")
    clean_keyword = query.split(" ")[-1] if " " in query else query
    return f"https://source.unsplash.com/featured/?{clean_keyword}"

def get_teaching_content(topic: str = "Introduction to Fractions") -> str:
    """Generates teaching content using the teaching agent (Gemini)."""
    with open(PROMPT_PATH, "r") as f:
        system_prompt = f.read().replace("{{TOPIC}}", topic)

    try:
        if not API_KEY:
            return "Welcome! (Mock - No Key)"

        genai.configure(api_key=API_KEY)
        model = genai.GenerativeModel(LLM_MODEL)
        
        prompt = f"""
        {system_prompt}
        
        Generate the lesson plan JSON for the topic: {topic}.
        """
        
        response = model.generate_content(prompt)
        
        # Clean potential markdown
        text = response.text.strip()
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "")
        
        # Parse JSON to process image queries
        try:
            lesson_data = json.loads(text)
            for segment in lesson_data.get("timeline", []):
                # Clean Narration Text
                if "narration" in segment:
                    segment["narration"] = clean_narrative_text(segment["narration"])

                # Resolve Images
                vis = segment.get("visual", {})
                if vis.get("type") == "image_search_query":
                    query = vis.get("query")
                    real_url = get_image_url(query)
                    segment["visual"] = {
                        "type": "image_url",
                        "src": real_url,
                        "alt": query
                    }
            return json.dumps(lesson_data) 
        except json.JSONDecodeError:
            return text 

    except Exception as e:
        return f"Error generating teaching content: {str(e)}"
