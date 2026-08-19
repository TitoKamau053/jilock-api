# src/services/ai_service.py
from google import genai
from google.genai import types
import json
import urllib.request
from config.settings import settings

client = genai.Client(api_key=settings.GEMINI_API_KEY)

def verify_proof_via_ai(image_url: str, objective_title: str, category: str) -> dict:
    try:
        req = urllib.request.Request(
            image_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req) as response:
            image_bytes = response.read()
    except Exception as e:
        return {"is_verified": False, "reasoning": f"Failed to download image proof: {str(e)}"}

    system_instruction = """
    You are an automated verification engine for JiLock. Match the visual evidence against the user's objective.
    Return clean JSON with two fields: 'is_verified' (bool) and 'reasoning' (str).
    """

    prompt = f"Objective: {objective_title}\nCategory: {category}"
    image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")

    try:
        response = client.models.generate_content(
            model='gemini-3.6-flash',  # <-- UPDATED TO 3.6
            contents=[system_instruction, prompt, image_part],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )
        return json.loads(response.text)
    except Exception as e:
        return {"is_verified": False, "reasoning": f"AI verification parsing failed: {str(e)}"}