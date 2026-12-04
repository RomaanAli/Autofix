import requests
from django.conf import settings

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def ask_groq(prompt):
    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    data = {
        "model": settings.GROQ_MODEL,
        "messages": [
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 600,
    }
    response = requests.post(GROQ_URL, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]