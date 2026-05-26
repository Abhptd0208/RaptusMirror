import json
import re
from ai.rag_pipeline import call_ollama


def analyze_personality(user_description: str) -> dict:
    """
    Takes free text from the user and extracts structured personality traits.
    Calls Ollama LLM with a strict JSON output prompt.
    """
    prompt = f"""You are a personality and reading preference analyzer.

Analyze this person's description and extract their reading personality.

User description: "{user_description}"

Return ONLY a JSON object, no extra text, no markdown, no backticks:
{{
  "traits": ["trait1", "trait2", "trait3"],
  "genres": ["genre1", "genre2"],
  "reading_style": "fast or slow or moderate",
  "preferred_time": "morning or afternoon or evening or night",
  "summary": "one sentence describing this reader"
}}"""

    raw = call_ollama(prompt)

    # Strip markdown backticks if LLM adds them anyway
    raw = re.sub(r"```json|```", "", raw).strip()

    # Extract JSON object from response
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Fallback if LLM response can't be parsed
    return {
        "traits": ["curious", "thoughtful"],
        "genres": ["general"],
        "reading_style": "moderate",
        "preferred_time": "evening",
        "summary": user_description[:100]
    }
