from __future__ import annotations

import requests

from .models import UserProfile


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "llama3.1"


def generate_guidance_with_ollama(
    profile: UserProfile,
    bmi: float,
    bmi_category: str,
    restricted_foods: list[str],
    recommended_foods: list[str],
    model: str = DEFAULT_MODEL,
    timeout_seconds: int = 20,
) -> tuple[str, bool]:
    prompt = f"""
You are a cautious diet recommendation assistant for an educational software project.
Create concise, practical diet guidance. Do not diagnose disease or claim to replace a doctor.

User:
- Name: {profile.name}
- Age: {profile.age}
- Gender: {profile.gender}
- BMI: {bmi} ({bmi_category})
- Conditions: {", ".join(profile.conditions) or "None"}
- Diet preference: {profile.preference}
- Goal: {profile.goal}
- Activity level: {profile.activity_level}
- Allergies: {profile.allergies or "None"}
- Disliked foods: {profile.disliked_foods or "None"}

Restricted foods: {", ".join(restricted_foods) or "None"}
Recommended foods: {", ".join(recommended_foods) or "Balanced whole foods"}

Write 5 to 7 sentences with condition-specific nutrition advice.
"""
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=timeout_seconds,
        )
        response.raise_for_status()
        text = response.json().get("response", "").strip()
        return text, bool(text)
    except requests.RequestException:
        return "", False

